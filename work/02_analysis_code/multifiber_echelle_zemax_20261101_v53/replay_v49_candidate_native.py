"""Replay the v49 fixed prism/camera candidate in native OpticStudio.

This is a geometry/physics gate only. It reuses the exact v49 candidate and
the v43 full-source rays, traces them through one fixed Zemax model, and audits
first obstruction, native surface status, Snell/reflection/grating laws and
forward segment geometry. It does not calculate Huygens PSFs, pixel-integrated
LSFs, fullband coverage, or FWHM qualification.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import math
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
MODELS = ROOT / "work/01_simulation_models" / CODE.name
V20 = CODE.with_name("multifiber_echelle_zemax_20261101_v20")
V43 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43"
V49 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v49"
V41 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
WAVELENGTHS_NM = (200, 400, 600)


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load frozen module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = load_module(V20 / "run_native_candidate.py", "frozen_v20_native_builder")
nc = base.nc
physics = load_module(
    CODE.with_name("multifiber_echelle_zemax_20261101_v43") / "audit_native_biconic.py",
    "frozen_v43_physics_audit",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def write_csv(path: Path, rows) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def surface_table(system, builder):
    _, geometry_rows = base.base.geometry_hash(system, builder)
    rows = []
    for item in geometry_rows:
        row = dict(item)
        row["surface"] = int(builder.named[row["name"]])
        surface = system.LDE.GetSurfaceAt(row["surface"])
        radius = float(surface.Radius)
        row["YRadius"] = radius if math.isfinite(radius) and abs(radius) > 1e-14 else None
        row["XRadius"] = row["YRadius"]
        row["YConic"] = float(surface.Conic)
        row["XConic"] = float(surface.Conic)
        rows.append(row)
    return rows, geometry_rows


def counts_by_cause(meta, first, causes, success_index):
    out = []
    for fiber in range(1, 6):
        mask = meta[:, 0].astype(int) == fiber
        labels, counts = np.unique(causes[mask], return_counts=True)
        out.append({
            "fiber": fiber,
            "rays": int(mask.sum()),
            "survive_to_detector": int(np.sum(mask & (first == success_index))),
            "weighted_detector_fraction": float(
                meta[mask & (first == success_index), 1].sum() / meta[mask, 1].sum()
            ),
            "first_loss_counts": {str(k): int(v) for k, v in zip(labels, counts)},
        })
    return out


def main() -> int:
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserve existing v50 evidence; refusing overwrite: {OUT}")
    candidate_path = V49 / "full_source_prism_search.json"
    upstream_report_path = V43 / "biconic_physics_and_dispersion.json"
    material_source_path = V41 / "native_biconic_replay.json"
    candidate_input_paths = [upstream_report_path] + [
        V43 / f"native_physical_bundle_{nm}nm.npz" for nm in WAVELENGTHS_NM
    ]
    input_paths = [candidate_path, material_source_path, *candidate_input_paths]
    for path in input_paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
    upstream_report = json.loads(upstream_report_path.read_text(encoding="utf-8"))
    material_source = json.loads(material_source_path.read_text(encoding="utf-8"))
    if candidate.get("task_id") != TASK or candidate.get("report_id") != REPORT:
        raise ValueError("v49 task/report identity mismatch")
    if upstream_report.get("task_id") != TASK or upstream_report.get("report_id") != REPORT:
        raise ValueError("v43 task/report identity mismatch")
    if not candidate.get("qualification", {}).get("all_sampled_rays_clear_of_prism_bodies"):
        raise ValueError("v49 is not an eligible prism-clear prefilter candidate")
    if candidate["sample_design"].get("core_nodes") != 37 or candidate["sample_design"].get("pupil_nodes") != 61:
        raise ValueError("unexpected v49 source sample")
    expected_input = candidate.get("input_sha256", {})
    for path in candidate_input_paths:
        key = str(path.relative_to(ROOT))
        if expected_input.get(key) != sha(path):
            raise ValueError(f"v49 input changed since optimization: {key}")
    material = material_source.get("geometry", {}).get("material")
    if not isinstance(material, dict) or material.get("name") != "SUPRASIL_1_2A":
        raise ValueError("frozen v41 prism material dictionary missing")
    if material.get("catalog_sha256") != upstream_report.get("material_catalog_sha256"):
        raise ValueError("v41 material catalog hash does not match v43 audit")
    if OUT.exists() and (OUT / "continuation.json").exists():
        raise FileExistsError("existing v50 continuation present; resume must be explicit")
    OUT.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)

    source_files = [Path(__file__), CODE / "REPRODUCTION.md"]
    dependency_files = [
        V20 / "run_native_candidate.py",
        CODE.with_name("multifiber_echelle_zemax_20261101_v13") / "run_native_p1.py",
        CODE.with_name("multifiber_echelle_zemax_20261101_v10") / "run_relay_p0.py",
        CODE.with_name("multifiber_echelle_zemax_20261101_v9") / "run_p0_native.py",
        CODE.with_name("multifiber_echelle_zemax_20261101_v8") / "native_common.py",
        CODE.with_name("multifiber_echelle_zemax_20261101_v43") / "audit_native_biconic.py",
    ]
    result = {
        "task_id": TASK,
        "report_id": REPORT,
        "phase": "P1 v49 candidate native replay and first-obstruction/physics gate",
        "status": "running",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "candidate_version": "v49",
        "candidate_sha256": sha(candidate_path),
        "candidate_optimizer_converged": bool(candidate.get("optimizer_success")),
        "candidate_used_only_as_geometric_seed": True,
        "source_nodes": {"core_area": 37, "pupil_direction": 61, "fibers": 5},
        "wavelengths_nm": list(WAVELENGTHS_NM),
        "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in input_paths},
        "source_sha256": {str(p.relative_to(ROOT)): sha(p) for p in source_files},
        "dependency_sha256": {str(p.relative_to(ROOT)): sha(p) for p in dependency_files},
        "native_model": {},
        "cases": [],
        "errors": [],
        "limits": [
            "Native sequential geometric replay only at 200/400/600 nm; not fullband.",
            "37 complete-core area nodes x 61 NA directions x 5 fibers; finite sampling, not continuous certification.",
            "No Huygens PSF, 9um pixel area-integrated LSF, FWHM, crosstalk or fullband qualification.",
            "The v49 differential-evolution candidate did not converge; this replay tests its saved geometry, not optimizer convergence.",
        ],
    }
    write_json(OUT / "continuation.json", result)
    app = None
    try:
        result["prelaunch_processes"] = nc.processes()
        if result["prelaunch_processes"]:
            raise RuntimeError("OpticStudio/Zemax-like process already exists; no new instance launched")

        Z, app = nc.connect()
        result["owned_processes_after_connect"] = nc.processes()
        system = app.PrimarySystem
        builder = base.build(Z, system, candidate)
        system.UpdateStatus()
        table, geometry_rows = surface_table(system, builder)
        geometry_hash = base.base.geometry_hash(system, builder)[0]
        result["native_model"]["fixed_geometry_sha256"] = geometry_hash
        result["native_model"]["surface_table"] = table
        result["native_model"]["poses"] = builder.records
        write_json(OUT / "surface_table.json", table)

        grating = system.LDE.GetSurfaceAt(builder.named["Echelle_79lpm"])
        model_path = MODELS / "native_v49_fixed_structure_replay.zmx"
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength = 0.4
        grating.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = 56
        system.UpdateStatus()
        system.SaveAs(str(model_path))
        model_sha = sha(model_path)
        system.LoadFile(str(model_path), False)
        reopened_hash = base.base.geometry_hash(system, builder)[0]
        grating = system.LDE.GetSurfaceAt(builder.named["Echelle_79lpm"])
        result["native_model"].update({
            "path": str(model_path.relative_to(ROOT)),
            "sha256": model_sha,
            "reopened_fixed_geometry_sha256": reopened_hash,
            "reopen_geometry_unchanged": reopened_hash == geometry_hash,
        })
        if reopened_hash != geometry_hash:
            raise RuntimeError("saved model did not reopen with unchanged fixed geometry")

        if nc.sha(Path(material["catalog_path"])) != material["catalog_sha256"]:
            raise ValueError("glass catalog hash changed")
        body_equations = [
            (int(body["prism"]), ConvexHull(np.asarray(body["vertices"], dtype=float)).equations)
            for body in candidate["layout"]["bodies"]
        ]
        result["native_model"]["body_hull_count"] = len(body_equations)

        orders = {}
        for audit_row in upstream_report["audits"]:
            orders[int(audit_row["wavelength_nm"])] = int(audit_row["order"])
        for nm in WAVELENGTHS_NM:
            path = V43 / f"native_physical_bundle_{nm}nm.npz"
            with np.load(path) as bundle:
                origins = np.asarray(bundle["source"], dtype=float)
                directions = np.asarray(bundle["direction"], dtype=float)
                meta = np.asarray(bundle["meta"], dtype=float)
                if origins.shape != (11285, 3) or directions.shape != origins.shape:
                    raise ValueError(f"unexpected ray bundle shape at {nm} nm")
                if not np.all(np.isfinite(origins)) or not np.all(np.isfinite(directions)):
                    raise ValueError(f"nonfinite input ray at {nm} nm")
                if np.max(np.abs(np.linalg.norm(directions, axis=1) - 1)) > 1e-10:
                    raise ValueError(f"input directions not unit vectors at {nm} nm")
                grating_order = orders[nm]
                system.SystemData.Wavelengths.GetWavelength(1).Wavelength = nm / 1000.0
                grating.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = grating_order
                system.UpdateStatus()
                raw = {
                    name: base.base.batch(Z, system, origins, directions, surface_index)
                    for name, surface_index in builder.named.items()
                }
                first, causes, laws = physics.audit(
                    table, body_equations, origins, raw, nm / 1000.0, grating_order, material
                )
                np.savez_compressed(
                    OUT / f"native_replay_{nm}nm.npz",
                    source=origins,
                    direction=directions,
                    meta=meta,
                    first_loss_index=first,
                    first_loss_cause=causes,
                    **{f"surface_{name}": array for name, array in raw.items()},
                )
                valid_laws = [row for row in laws if row["comparisons"]]
                case = {
                    "wavelength_nm": nm,
                    "fixed_order": grating_order,
                    "geometry_sha256": geometry_hash,
                    "ray_count": int(len(origins)),
                    "native_surface_status": {
                        name: {
                            "success_fraction": float(np.mean(arr[:, 0] == 1)),
                            "vignette_code_fraction": float(np.mean(arr[:, 1] != 0)),
                            "earliest_surface_code_counts": {
                                str(int(k)): int(v)
                                for k, v in zip(*np.unique(arr[:, 2].astype(int), return_counts=True))
                            },
                        }
                        for name, arr in raw.items()
                    },
                    "first_loss_by_fiber": counts_by_cause(meta, first, causes, len(table) + 1),
                    "body_collision_rays": int(np.sum(np.char.startswith(causes, "prism"))),
                    "invalid_or_nonforward_rays": int(np.sum(np.char.startswith(causes, "law_or_nonforward"))),
                    "min_law_angle_error_rad": float(min((row["max_angle_rad"] for row in valid_laws), default=0.0)),
                    "max_law_angle_error_rad": float(max((row["max_angle_rad"] for row in valid_laws), default=0.0)),
                    "min_forward_mm": float(min((row["min_forward_mm"] for row in valid_laws), default=float("nan"))),
                    "law_summaries": laws,
                }
                case["detector_valid_fraction"] = case["native_surface_status"]["Fixed_8192_detector"]["success_fraction"]

                ref_names = ("R1_relay_OAP", "R2_relay_OAP", "C_spectrometer_OAP", "Echelle_79lpm")
                reference_errors = {}
                for name in ref_names:
                    old = np.asarray(bundle[name], dtype=float)
                    new = raw[name]
                    mask = (old[:, 0] == 1) & (new[:, 0] == 1) & (old[:, 1] == 0) & (new[:, 1] == 0)
                    reference_errors[name] = {
                        "valid_comparisons": int(mask.sum()),
                        "max_position_delta_mm": float(np.max(np.linalg.norm(old[mask, 3:6] - new[mask, 3:6], axis=1))) if mask.any() else None,
                        "max_direction_delta": float(np.max(np.linalg.norm(old[mask, 6:9] - new[mask, 6:9], axis=1))) if mask.any() else None,
                    }
                case["upstream_native_replay_delta"] = reference_errors
                case["upstream_native_replay_match"] = all(
                    v["valid_comparisons"] > 0
                    and (v["max_position_delta_mm"] or 0) < 1e-6
                    and (v["max_direction_delta"] or 0) < 1e-8
                    for v in reference_errors.values()
                )
                result["cases"].append(case)
                write_json(OUT / "checkpoint.json", result)
                result["status"] = f"completed native geometric audit at {nm} nm; continuing"
                write_json(OUT / "continuation.json", result)

        result["all_fixed_geometry_hashes_equal"] = len({c["geometry_sha256"] for c in result["cases"]}) == 1
        result["all_upstream_geometry_replays_match"] = all(
            c["upstream_native_replay_match"]
            for c in result["cases"]
        )
        result["native_geometry_physics_gate_pass"] = (
            result["all_fixed_geometry_hashes_equal"]
            and result["all_upstream_geometry_replays_match"]
            and all(c["body_collision_rays"] == 0 and c["invalid_or_nonforward_rays"] == 0 for c in result["cases"])
            and all(c["max_law_angle_error_rad"] <= 1e-7 and c["min_forward_mm"] > 0 for c in result["cases"])
        )
        result["status"] = "completed native replay and physics audit"
        result["next"] = "If native sampled geometry passes, continue with native complete-core Huygens and 9um pixel-area LSF; otherwise optimize in a new isolated version."
    except Exception:
        result["errors"].append(traceback.format_exc())
        result["status"] = "failed; artifacts preserved"
    finally:
        if app is not None:
            app.CloseApplication()
            result["owned_application_closed"] = True
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        for key in ("source_sha256", "dependency_sha256"):
            result[key] = {str(p.relative_to(ROOT)): sha(p) for p in source_files if p.exists()} if key == "source_sha256" else {str(p.relative_to(ROOT)): sha(p) for p in dependency_files if p.exists()}
        write_json(OUT / "native_candidate_replay.json", result)
        write_json(OUT / "continuation.json", result)
        entries = []
        for directory in (CODE, OUT, MODELS):
            for path in sorted(directory.rglob("*")):
                if path.is_file() and path.name != "delivery_manifest.json":
                    entries.append({"path": str(path.relative_to(ROOT)), "size": path.stat().st_size, "sha256": sha(path)})
        write_json(OUT / "delivery_manifest.json", {
            "task_id": TASK, "report_id": REPORT, "version": "v50",
            "status": result["status"], "files": entries,
            "source_script_sha256": sha(Path(__file__)),
            "report_sha256": sha(OUT / "native_candidate_replay.json"),
        })
    print(json.dumps({
        "status": result["status"],
        "errors": len(result["errors"]),
        "native_geometry_physics_gate_pass": result.get("native_geometry_physics_gate_pass"),
        "cases": [
            {k: c.get(k) for k in ("wavelength_nm", "fixed_order", "body_collision_rays", "invalid_or_nonforward_rays", "max_law_angle_error_rad", "min_forward_mm", "detector_valid_fraction")}
            for c in result["cases"]
        ],
    }, ensure_ascii=False))
    return 0 if not result["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
