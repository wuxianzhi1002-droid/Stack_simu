"""Full sampled-source finite-prism layout search; geometric prefilter only."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

import numpy as np
from scipy.optimize import differential_evolution

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
V43 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43"
V19 = CODE.with_name("multifiber_echelle_zemax_20261101_v19")
V18 = CODE.with_name("multifiber_echelle_zemax_20261101_v18")
sys.path.insert(0, str(V18))
import layout_geometry as lg  # noqa: E402
sys.path.insert(0, str(V19))
from optimize_conical_layout import DUMP_UPSTREAM, configure as configure_conical  # noqa: E402
from optimize_layout import serial  # noqa: E402

TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
INPUT_FILES = [V43 / f"native_physical_bundle_{nm}nm.npz" for nm in (200, 400, 600)]
SEED = 20261102


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_full_sampled_source(audit_report: dict) -> dict:
    chunks = []
    upstream_counts = []
    for path, nm in zip(INPUT_FILES, (200, 400, 600)):
        z = np.load(path)
        source = z["source"]
        meta0 = z["meta"]
        grating = z["Echelle_79lpm"]
        p1_entry = z["P1_entry"]
        valid = np.ones(len(source), dtype=bool)
        upstream = [source]
        for name in ("R1_relay_OAP", "R2_relay_OAP", "C_spectrometer_OAP", "Echelle_79lpm"):
            arr = z[name]
            valid &= (arr[:, 0] == 1) & (arr[:, 1] == 0) & (arr[:, 2] == 0)
            upstream.append(arr[:, 3:6])
        upstream_counts.append({"wavelength_nm": nm, "input_rays": int(len(source)), "reached_grating": int(valid.sum()), "fraction": float(valid.mean())})
        if not np.any(valid):
            raise ValueError(f"no valid sampled rays reach grating at {nm} nm")
        order = next(int(q["order"]) for q in audit_report["audits"] if q["wavelength_nm"] == nm)
        chunks.append({
            "source": source[valid],
            "meta": meta0[valid],
            "start": grating[valid, 3:6],
            # ReadNextResult stores the incident direction at a surface.
            # The diffracted direction is the actual free-space segment to P1.
            "direction": p1_entry[valid, 3:6] - grating[valid, 3:6],
            "upstream": np.stack(upstream, axis=1)[valid],
            "wave": np.full(int(valid.sum()), nm / 1000.0),
            "order": np.full(int(valid.sum()), order),
        })
    material = lg.DATA["report"]["geometry"]["material"]
    lg.DATA["start"] = np.concatenate([q["start"] for q in chunks])
    lg.DATA["dir"] = np.concatenate([q["direction"] for q in chunks])
    lg.DATA["dir"] /= np.linalg.norm(lg.DATA["dir"], axis=1)[:, None]
    lg.DATA["wave"] = np.concatenate([q["wave"] for q in chunks])
    lg.DATA["meta"] = np.column_stack([
        lg.DATA["wave"],
        np.concatenate([q["order"] for q in chunks]),
        np.concatenate([q["meta"][:, 0] for q in chunks]),
    ])
    lg.DATA["upstream"] = np.concatenate([q["upstream"] for q in chunks])
    lg.N = np.array([lg.index(material, float(w)) for w in lg.DATA["wave"]])
    lg.N0 = lg.index(material, .4)
    return {
        "n_rays": int(len(lg.DATA["start"])),
        "wavelengths_nm": [200, 400, 600],
        "core_nodes": 37,
        "pupil_nodes": 61,
        "fibers": 5,
        "upstream_validity_by_wavelength": upstream_counts,
        "grating_output_direction_source": "normalized native Echelle-to-P1-entry hit-position difference; native direction field at Echelle is incident",
    }


def main() -> int:
    if OUT.exists():
        raise FileExistsError(f"preserve existing output: {OUT}")
    report_path = V43 / "biconic_physics_and_dispersion.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report.get("task_id") != TASK or report.get("report_id") != REPORT:
        raise ValueError("task/report identity mismatch")
    if report.get("errors"):
        raise ValueError("v43 report contains execution errors")
    for path in INPUT_FILES:
        if not path.is_file():
            raise FileNotFoundError(path)
    if lg.DATA["report"].get("task_id") != TASK or lg.DATA["report"].get("report_id") != REPORT:
        raise ValueError("upstream layout data identity mismatch")

    conical = configure_conical()
    source_info = load_full_sampled_source(report)
    OUT.mkdir(parents=True)
    bounds = [(150, 700), (80, 350), (100, 500), (160, 650), (80, 600), (80, 600)]
    started = datetime.now(timezone.utc).isoformat()
    (OUT / "continuation.json").write_text(json.dumps({
        "task_id": TASK, "report_id": REPORT,
        "phase": "P1 full-sampled-source prism-clearance prefilter",
        "status": "running", "entry_sha256": sha(Path(__file__)),
        "started_utc": started, "seed": SEED,
        "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in [report_path, *INPUT_FILES]},
    }, indent=2), encoding="utf-8")

    def objective(x):
        q = lg.layout(x)
        collision_count = int(q["collisions"])
        invalid = int(q["bad"])
        neg = np.minimum(q["forward"] - 5.0, 0.0)
        body_size = sum(sum(p["L"]) + p["edge"] for p in q["bodies"])
        return 1e5 * collision_count + 1e6 * invalid + 1e3 * float(np.sum(neg * neg)) + .001 * float(np.sum(x)) + .0001 * body_size

    # Fail before a long search if the coordinate-transformed full-source
    # sample cannot be evaluated by the frozen geometry function.
    objective(np.array([300.0, 160.0, 160.0, 300.0, 250.0, 250.0]))

    def callback(xk, convergence):
        (OUT / "checkpoint.json").write_text(json.dumps({
            "task_id": TASK, "report_id": REPORT,
            "phase": "P1 full-sampled-source prism-clearance prefilter",
            "status": "running", "entry_sha256": sha(Path(__file__)),
            "iteration_best_x_mm": np.asarray(xk).tolist(),
            "iteration_best_objective": float(objective(xk)),
            "convergence": float(convergence),
            "updated_utc": datetime.now(timezone.utc).isoformat(),
        }, indent=2), encoding="utf-8")

    result = differential_evolution(
        objective,
        bounds,
        seed=SEED,
        popsize=5,
        maxiter=60,
        polish=False,
        workers=1,
        tol=1e-7,
        updating="immediate",
        callback=callback,
    )
    checkpoint = {
        "task_id": TASK, "report_id": REPORT,
        "phase": "P1 full-sampled-source prism-clearance prefilter",
        "status": "optimizer completed; sealing candidate",
        "x_mm": result.x.tolist(), "objective": float(result.fun),
        "optimizer_success": bool(result.success), "nfev": int(result.nfev),
        "finished_search_utc": datetime.now(timezone.utc).isoformat(),
    }
    (OUT / "checkpoint.json").write_text(json.dumps(checkpoint, indent=2), encoding="utf-8")
    q = lg.layout(result.x)
    upstream = lg.DATA["T"]
    data_hashes = {str(p.relative_to(ROOT)): sha(p) for p in [report_path, *INPUT_FILES]}
    dependency_paths = [V18 / "layout_geometry.py", V18 / "optimize_layout.py", V19 / "optimize_conical_layout.py"]
    report_out = {
        "task_id": TASK,
        "report_id": REPORT,
        "phase": "P1 full-sampled-source prism-clearance prefilter",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "started_utc": started,
        "entry_sha256": sha(Path(__file__)),
        "reproduction_sha256": sha(CODE / "REPRODUCTION.md"),
        "input_sha256": data_hashes,
        "dependency_sha256": {str(p.relative_to(ROOT)): sha(p) for p in dependency_paths},
        "sample_design": source_info,
        "x_order": ["grating_to_prism1_gap_mm", "p1_internal_mm", "p2_internal_mm", "p3_internal_mm", "prism1_to_prism2_gap_mm", "prism2_to_prism3_gap_mm"],
        "x_mm": result.x.tolist(),
        "objective": float(result.fun),
        "optimizer_success": bool(result.success),
        "optimizer_message": str(result.message),
        "nfev": int(result.nfev),
        "layout": serial(q),
        "fixed_upstream_surfaces": DUMP_UPSTREAM(),
        "conical": conical,
        "limits": [
            "37 core-area nodes x 61 pupil-direction nodes at 200/400/600 nm; not continuous-source certification.",
            "Geometric prism-body collision/forward screen only; no native Zemax replay or PSF/FWHM qualification.",
            "Camera mirror/detector path is not reoptimized by this search.",
            "No prism size is reduced; current physical prism bodies are retained by the v19 layout function.",
        ],
        "qualification": {
            "all_sampled_rays_clear_of_prism_bodies": bool(q["collisions"] == 0 and q["bad"] == 0 and np.min(q["forward"]) > 0),
            "body_collision_count": int(q["collisions"]),
            "collision_summary": q["collision_summary"],
            "tir_or_invalid_count": int(q["bad"]),
            "minimum_forward_mm": float(np.min(q["forward"])),
        },
    }
    (OUT / "full_source_prism_search.json").write_text(json.dumps(report_out, indent=2), encoding="utf-8")
    (OUT / "checkpoint.json").write_text(json.dumps(report_out, indent=2), encoding="utf-8")
    (OUT / "continuation.json").write_text(json.dumps({
        "task_id": TASK,
        "report_id": REPORT,
        "phase": report_out["phase"],
        "status": "completed geometric prefilter",
        "next": "native Zemax replay of the exact candidate, including first-obstruction and fixed-detector crossing checks; only then continue to PSF",
        "result": str((OUT / "full_source_prism_search.json").relative_to(ROOT)),
    }, indent=2), encoding="utf-8")
    print(json.dumps({k: report_out[k] for k in ("phase", "sample_design", "x_mm", "objective", "optimizer_success", "nfev", "qualification")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
