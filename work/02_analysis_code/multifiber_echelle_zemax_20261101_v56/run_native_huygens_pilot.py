"""Run a gated native OpticStudio Huygens pilot on the frozen v53 candidate.

This is an interface/coordinate pilot only, not a finite-core LSF or FWHM gate.
The source-pupil gate from v55 must pass before OpticStudio is opened.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
MODELS = ROOT / "work/01_simulation_models" / CODE.name
V8 = CODE.with_name("multifiber_echelle_zemax_20261101_v8")
V53 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53"
V55 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v55"
MODEL_IN = ROOT / "work/01_simulation_models/multifiber_echelle_zemax_20261101_v55/v53_source_pupil_gate.zmx"
GATE = V55 / "source_pupil_gate.json"
GEOMETRY = V53 / "native_candidate_replay.json"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
WAVELENGTH_NM = 400
ORDER = 56
FIELD_XY_MM = (0.0, 0.0)
PUPIL_SAMPLES = (64, 128)
IMAGE_SAMPLE = 256
IMAGE_DELTA_UM = 1.0

if not V8.is_dir():
    raise FileNotFoundError(V8)
import sys
sys.path.insert(0, str(V8))
import native_common as nc


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def read_grid(grid):
    values = grid.Values
    nx, ny = int(values.GetLength(0)), int(values.GetLength(1))
    array = np.asarray([[float(values[i, j]) for j in range(ny)] for i in range(nx)], dtype=np.float64)
    gx = float(grid.MinX) + np.arange(nx, dtype=np.float64) * float(grid.Dx)
    gy = float(grid.MinY) + np.arange(ny, dtype=np.float64) * float(grid.Dy)
    return array, {
        "Nx": int(grid.Nx), "Ny": int(grid.Ny), "Dx": float(grid.Dx), "Dy": float(grid.Dy),
        "MinX": float(grid.MinX), "MinY": float(grid.MinY), "XLabel": str(grid.XLabel),
        "YLabel": str(grid.YLabel), "ValueLabel": str(grid.ValueLabel),
        "array_shape_values_axes": ["grid.Values axis 0", "grid.Values axis 1"],
        "x_axis_from_MinX_Dx": gx.tolist(), "y_axis_from_MinY_Dy": gy.tolist(),
        "all_finite": bool(np.all(np.isfinite(array))), "raw_peak": float(np.max(array)),
        "raw_sum": float(np.sum(array)),
    }, array


def main() -> int:
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserving existing v56 outputs: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    result = {
        "task_id": TASK, "report_id": REPORT, "phase": "P2 native Huygens pilot",
        "started_utc": datetime.now(timezone.utc).isoformat(), "status": "preflight",
        "source_sha256": {str(CODE / p): sha(CODE / p) for p in ["run_native_huygens_pilot.py", "REPRODUCTION.md"] if (CODE / p).is_file()},
        "input_sha256": {}, "prelaunch_processes": [], "cases": [], "errors": [],
        "scope_limits": [
            "Single field at central fiber/core center, 400 nm, fixed order 56 only.",
            "A single point-source Huygens PSF is not the full 400 um core response, pixel-integrated LSF, or FWHM qualification.",
            "Huygens grid coordinates are preserved raw; no source-node PSF shifting or noncoherent source summation is performed in this pilot.",
        ],
    }
    app = None
    try:
        for path in (MODEL_IN, GATE, GEOMETRY):
            if not path.is_file():
                raise FileNotFoundError(path)
            result["input_sha256"][str(path.relative_to(ROOT))] = sha(path)
        gate = json.loads(GATE.read_text(encoding="utf-8"))
        geom = json.loads(GEOMETRY.read_text(encoding="utf-8"))
        if gate.get("task_id") != TASK or gate.get("report_id") != REPORT:
            raise ValueError("v55 task/report identity mismatch")
        if gate.get("all_wavelength_fields_pass") is not True:
            raise ValueError("v55 source-pupil gate has not passed")
        if gate.get("gate_model", {}).get("sha256") != sha(MODEL_IN):
            raise ValueError("v55 native model hash does not match gate record")
        if gate.get("gate_model", {}).get("physical_geometry_unchanged") is not True:
            raise ValueError("v55 physical geometry comparison did not pass")
        if geom.get("task_id") != TASK or geom.get("report_id") != REPORT:
            raise ValueError("v53 task/report identity mismatch")
        if geom.get("native_geometry_physics_gate_pass") is not True:
            raise ValueError("v53 native geometry physics gate is not eligible")
        if nc.processes():
            result["prelaunch_processes"] = nc.processes()
            raise RuntimeError("OpticStudio process exists; refusing to launch")

        Z, app = nc.connect()
        system = app.PrimarySystem
        result["owned_processes_after_connect"] = nc.processes()
        system.LoadFile(str(MODEL_IN), False)
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength = WAVELENGTH_NM / 1000.0
        surface_rows = geom["native_model"]["surface_table"]
        detector_surface = int(next(row["surface"] for row in surface_rows if row["name"] == "Fixed_8192_detector"))
        grating_surface = int(next(row["surface"] for row in surface_rows if row["name"] == "Echelle_79lpm"))
        system.LDE.GetSurfaceAt(grating_surface).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = ORDER
        system.UpdateStatus()

        chief = nc.batch(
            Z, system, np.asarray([[FIELD_XY_MM[0], FIELD_XY_MM[1], 0.0]]),
            np.asarray([[0.0, 0.0, 1.0]]), detector_surface,
        )[0]
        result["native_chief_ray"] = {
            "detector_surface": detector_surface,
            "row_columns": ["status", "vignette", "error", "global_x_mm", "global_y_mm", "global_z_mm", "l", "m", "n"],
            "row": chief.tolist(), "survived": bool(int(chief[1]) == 0 and int(chief[2]) == 0),
        }

        model_out = MODELS / "v55_source_pupil_huygens_pilot.zmx"
        system.SaveAs(str(model_out))
        result["native_model"] = {"path": str(model_out.relative_to(ROOT)), "sha256": sha(model_out)}
        result["analysis"] = {
            "wavelength_nm": WAVELENGTH_NM, "order": ORDER,
            "field_number": 1, "field_xy_object_height_mm": list(FIELD_XY_MM),
            "pupil_sample_sizes": list(PUPIL_SAMPLES), "image_sample_size": IMAGE_SAMPLE,
            "image_delta_setting_um": IMAGE_DELTA_UM,
            "normalize": False, "use_centroid": False, "use_polarization": False,
            "absolute_detector_origin_global_mm": chief[3:6].tolist(),
        }
        for pupil_sample in PUPIL_SAMPLES:
            analysis = system.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.HuygensPsf)
            try:
                settings = Z.Analysis.Settings.Psf.IAS_HuygensPsf(analysis.GetSettings())
                settings.Field.SetFieldNumber(1)
                settings.Wavelength.SetWavelengthNumber(1)
                settings.PupilSampleSize = getattr(Z.Analysis.SampleSizes, f"S_{pupil_sample}x{pupil_sample}")
                settings.ImageSampleSize = getattr(Z.Analysis.SampleSizes, f"S_{IMAGE_SAMPLE}x{IMAGE_SAMPLE}")
                settings.ImageDelta = IMAGE_DELTA_UM
                settings.Normalize = False
                settings.UseCentroid = False
                settings.UsePolarization = False
                cfg = OUT / f"huygens_{WAVELENGTH_NM}nm_order{ORDER}_pupil{pupil_sample}.CFG"
                txt = OUT / f"huygens_{WAVELENGTH_NM}nm_order{ORDER}_pupil{pupil_sample}.txt"
                npz = OUT / f"huygens_{WAVELENGTH_NM}nm_order{ORDER}_pupil{pupil_sample}.npz"
                settings.SaveTo(str(cfg))
                analysis.ApplyAndWaitForCompletion()
                results = analysis.GetResults()
                if results.NumberOfDataGrids < 1:
                    raise RuntimeError(f"Huygens returned no data grid for pupil {pupil_sample}")
                results.GetTextFile(str(txt))
                grid = results.GetDataGrid(0)
                array, metadata, raw = read_grid(grid)
                np.savez_compressed(npz, intensity=raw, x_grid_units=metadata["x_axis_from_MinX_Dx"], y_grid_units=metadata["y_axis_from_MinY_Dy"])
                record = {
                    "pupil_sample_size": pupil_sample, "cfg_path": str(cfg.relative_to(ROOT)),
                    "text_path": str(txt.relative_to(ROOT)), "npz_path": str(npz.relative_to(ROOT)),
                    "grid": {k: v for k, v in metadata.items() if k not in ("x_axis_from_MinX_Dx", "y_axis_from_MinY_Dy")},
                    "raw_peak": metadata["raw_peak"], "raw_sum": metadata["raw_sum"],
                    "all_finite": metadata["all_finite"], "array_shape": list(raw.shape),
                }
                result["cases"].append(record)
                dump(OUT / "continuation.json", {**result, "status": f"pupil {pupil_sample} native Huygens completed; pilot only"})
            finally:
                analysis.Close()
        result["pupil_sampling_comparison"] = {
            "relative_peak_change_128_vs_64": float(abs(result["cases"][1]["raw_peak"] - result["cases"][0]["raw_peak"]) / max(abs(result["cases"][1]["raw_peak"]), 1e-300)),
            "relative_raw_sum_change_128_vs_64": float(abs(result["cases"][1]["raw_sum"] - result["cases"][0]["raw_sum"]) / max(abs(result["cases"][1]["raw_sum"]), 1e-300)),
            "interpretation": "coarse interface/sampling diagnostic only; no convergence qualification without tighter pupil, image, field and core-area studies",
        }
        result["status"] = "native Huygens pilot complete; absolute-grid convention and finite-core response still unqualified"
    except Exception:
        result["errors"].append(traceback.format_exc())
        result["status"] = "failed; preserve evidence and diagnose in a new version"
    finally:
        if app is not None:
            app.CloseApplication()
            result["owned_application_closed"] = True
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        result["source_sha256"] = {str(CODE / p): sha(CODE / p) for p in ["run_native_huygens_pilot.py", "REPRODUCTION.md"] if (CODE / p).is_file()}
        dump(OUT / "native_huygens_pilot.json", result)
        dump(OUT / "continuation.json", result)
    print(json.dumps({"status": result["status"], "errors": result["errors"], "cases": len(result["cases"])}, ensure_ascii=False))
    return 0 if result["status"].startswith("native Huygens pilot complete") else 1


if __name__ == "__main__":
    raise SystemExit(main())
