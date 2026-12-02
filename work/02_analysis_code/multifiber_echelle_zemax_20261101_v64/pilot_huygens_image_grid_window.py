"""Native Huygens image-grid/window pilot on each fiber's worst v63 border field."""
from __future__ import annotations

import hashlib
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
MODELS = ROOT / "work/01_simulation_models" / CODE.name
V8 = ROOT / "work/02_analysis_code/multifiber_echelle_zemax_20261101_v8"
V63 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v63"
V63_MODEL = ROOT / "work/01_simulation_models/multifiber_echelle_zemax_20261101_v63/fixed_v57_37node_full_core_400nm_order56.zmx"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
sys.path.insert(0, str(V8))
import native_common as nc


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main() -> int:
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserving prior v64 output: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    v63 = json.loads((V63 / "full_core_huygens_400nm.json").read_text(encoding="utf-8"))
    if v63.get("task_id") != TASK or v63.get("report_id") != REPORT or len(v63.get("fields", [])) != 185 or v63.get("errors"):
        raise RuntimeError("v63 is not a complete error-free same-task dataset")
    if sha(V63_MODEL) != v63["native_model"]["sha256"]:
        raise RuntimeError("v63 native model hash mismatch")
    selected = []
    for fiber in range(1, 6):
        rows = [q for q in v63["fields"] if q["fiber"] == fiber]
        selected.append(max(rows, key=lambda q: q["grid"]["border_sum_fraction"]))
    report = {
        "task_id": TASK, "report_id": REPORT,
        "phase": "P2 native Huygens image-grid and window pilot; one worst-edge core node per fiber",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "status": "preflight", "source_sha256": {}, "input_sha256": {},
        "settings": {"wavelength_nm": 400, "order": 56, "pupil_sample": 256,
                     "comparisons": [{"image_sample": 512, "image_delta_um": 0.25, "purpose": "same 128 um window, finer image sampling"},
                                     {"image_sample": 512, "image_delta_um": 0.5, "purpose": "same 0.5 um sampling, 256 um window"}],
                     "normalize": False, "use_centroid": False, "selected_fields": [
                         {k: q[k] for k in ("fiber", "node", "field_number", "source_xy_mm", "chief_detector_local_mm", "grid")}
                         for q in selected]},
        "scope_limits": ["Only one worst-edge source node per fiber; not a full-core convergence test.",
                         "This isolates native Huygens image sampling/window around five selected fields at 400 nm/order 56.",
                         "No post-run energy renormalization; no fullband or final resolution qualification."],
        "cases": [], "errors": [],
    }
    app = None
    try:
        report["input_sha256"][str(V63_MODEL.relative_to(ROOT))] = sha(V63_MODEL)
        report["input_sha256"][str((V63 / "full_core_huygens_400nm.json").relative_to(ROOT))] = sha(V63 / "full_core_huygens_400nm.json")
        report["prelaunch_processes"] = nc.processes()
        if report["prelaunch_processes"]:
            raise RuntimeError("OpticStudio process exists; refusing to launch")
        Z, app = nc.connect()
        system = app.PrimarySystem
        report["owned_processes_after_connect"] = nc.processes()
        system.LoadFile(str(V63_MODEL), False)
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength = 0.4
        for item in selected:
            for image_sample, image_delta in ((512, 0.25), (512, 0.5)):
                case_id = f"f{item['fiber']:02d}_n{item['node']:02d}_I{image_sample}_d{image_delta:g}"
                analysis = None
                entry = {"case_id": case_id, "fiber": item["fiber"], "node": item["node"],
                         "field_number": item["field_number"], "image_sample": image_sample,
                         "image_delta_um": image_delta, "status": "started"}
                try:
                    analysis = system.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.HuygensPsf)
                    settings = Z.Analysis.Settings.Psf.IAS_HuygensPsf(analysis.GetSettings())
                    settings.Field.SetFieldNumber(item["field_number"])
                    settings.Wavelength.SetWavelengthNumber(1)
                    settings.PupilSampleSize = Z.Analysis.SampleSizes.S_256x256
                    settings.ImageSampleSize = getattr(Z.Analysis.SampleSizes, f"S_{image_sample}x{image_sample}")
                    settings.ImageDelta = image_delta
                    settings.Normalize = False
                    settings.UseCentroid = False
                    settings.UsePolarization = False
                    cfg, txt, npz = (OUT / f"{case_id}.{ext}" for ext in ("CFG", "txt", "npz"))
                    settings.SaveTo(str(cfg))
                    analysis.ApplyAndWaitForCompletion()
                    result_set = analysis.GetResults()
                    if int(result_set.NumberOfDataGrids) < 1:
                        raise RuntimeError("Huygens returned no image grid")
                    result_set.GetTextFile(str(txt))
                    grid = result_set.GetDataGrid(0)
                    values = grid.Values
                    intensity = np.asarray([[float(values[i, j]) for j in range(int(values.GetLength(1)))]
                                             for i in range(int(values.GetLength(0)))], dtype=np.float64)
                    x = float(grid.MinX) + np.arange(intensity.shape[1]) * float(grid.Dx)
                    y = float(grid.MinY) + np.arange(intensity.shape[0]) * float(grid.Dy)
                    np.savez_compressed(npz, intensity_yx=intensity, x_local_um=x, y_local_um=y)
                    edge = np.concatenate((intensity[0], intensity[-1], intensity[1:-1, 0], intensity[1:-1, -1]))
                    entry.update({"status": "ok", "cfg": str(cfg.relative_to(ROOT)), "txt": str(txt.relative_to(ROOT)),
                                  "npz": str(npz.relative_to(ROOT)), "grid": {"shape_yx": list(intensity.shape),
                                  "axes": ["image_y", "image_x"], "min_x_um": float(grid.MinX), "min_y_um": float(grid.MinY),
                                  "dx_um": float(grid.Dx), "dy_um": float(grid.Dy), "finite": bool(np.all(np.isfinite(intensity))),
                                  "sum_raw": float(intensity.sum()), "integrated_sum_um2": float(intensity.sum()*grid.Dx*grid.Dy),
                                  "peak_raw": float(intensity.max()), "border_fraction": float(edge.sum()/intensity.sum())}})
                except Exception:
                    entry["status"] = "failed"
                    entry["traceback"] = traceback.format_exc()
                    report["errors"].append(entry["traceback"])
                finally:
                    if analysis is not None:
                        analysis.Close()
                report["cases"].append(entry)
                report["status"] = f"case {len(report['cases'])}/10 complete"
                dump(OUT / "continuation.json", report)
                print(json.dumps({"case": len(report["cases"]), "total": 10, "fiber": item["fiber"],
                                  "image_sample": image_sample, "image_delta_um": image_delta,
                                  "status": entry["status"]}, ensure_ascii=False), flush=True)
        model_copy = MODELS / "fixed_v57_huygens_image_grid_window_400nm_order56.zmx"
        system.SaveAs(str(model_copy))
        report["native_model"] = {"path": str(model_copy.relative_to(ROOT)), "sha256": sha(model_copy)}
        report["status"] = "pilot complete; 10 native Huygens cases recorded; full-core image sampling/window convergence remains open"
    except Exception:
        report["errors"].append(traceback.format_exc())
        report["status"] = "failed; preserve and repair in a new version"
    finally:
        if app is not None:
            app.CloseApplication()
            report["owned_application_closed"] = True
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report["source_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in (CODE / "pilot_huygens_image_grid_window.py", CODE / "REPRODUCTION.md")}
        dump(OUT / "image_grid_window_pilot.json", report)
        dump(OUT / "continuation.json", report)
        files = [{"path": str(p.relative_to(ROOT)).replace("\\", "/"), "size_bytes": p.stat().st_size, "sha256": sha(p)}
                 for p in sorted(q for q in OUT.rglob("*") if q.is_file() and q.name != "delivery_manifest.json")]
        dump(OUT / "delivery_manifest.json", {"task_id": TASK, "report_id": REPORT, "version": CODE.name,
                                               "files": files, "missing_files": [], "hash_mismatches": []})
    return 0 if report["status"].startswith("pilot complete") and not report["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
