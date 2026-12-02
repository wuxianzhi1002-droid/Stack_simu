"""Compare native Huygens grid coordinates with chief-ray positions by field.

This gated P2 diagnostic uses the frozen v56 candidate and fixed 400 nm/order 56.
It does not sum source nodes or qualify a finite-core, pixel-integrated LSF.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
MODELS = ROOT / "work/01_simulation_models" / CODE.name
V8 = CODE.with_name("multifiber_echelle_zemax_20261101_v8")
V55 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v55"
V56 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v56"
MODEL_IN = ROOT / "work/01_simulation_models/multifiber_echelle_zemax_20261101_v56/v55_source_pupil_huygens_pilot.zmx"
PILOT = V56 / "native_huygens_pilot.json"
GATE = V55 / "source_pupil_gate.json"
GEOMETRY = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/native_candidate_replay.json"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
WAVELENGTH_NM = 400
ORDER = 56
PUPIL_SAMPLE = 128
IMAGE_SAMPLE = 256
IMAGE_DELTA_UM = 1.0
FIELD_RADIUS_MM = 1.8
FIBER_CENTERS_MM = [-1.6, -0.8, 0.0, 0.8, 1.6]
TEST_FIELDS = [(0.0, y, f"fiber_center_{i+1}") for i, y in enumerate(FIBER_CENTERS_MM)] + [(0.2, 0.0, "fiber1_positive_x_edge")]
DETECTOR_FRAME_ORIGIN = None
DETECTOR_FRAME_ROTATION = None

sys.path.insert(0, str(V8))
import native_common as nc


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def grid_array(grid):
    values = grid.Values
    nx, ny = int(values.GetLength(0)), int(values.GetLength(1))
    arr = np.asarray([[float(values[i, j]) for j in range(ny)] for i in range(nx)], dtype=np.float64)
    x = float(grid.MinX) + np.arange(nx) * float(grid.Dx)
    y = float(grid.MinY) + np.arange(ny) * float(grid.Dy)
    finite = np.isfinite(arr)
    safe = np.where(finite, arr, 0.0)
    total = float(safe.sum())
    if total > 0:
        wx = safe.sum(axis=1)
        wy = safe.sum(axis=0)
        cx = float((x * wx).sum() / total)
        cy = float((y * wy).sum() / total)
    else:
        cx = cy = None
    meta = {
        "nx": nx, "ny": ny, "dx_native": float(grid.Dx), "dy_native": float(grid.Dy),
        "min_x_native": float(grid.MinX), "min_y_native": float(grid.MinY),
        "x_label": str(grid.XLabel), "y_label": str(grid.YLabel), "value_label": str(grid.ValueLabel),
        "values_axis_0_assumed_x_for_moment": True, "values_axis_1_assumed_y_for_moment": True,
        "grid_energy_centroid_native": [cx, cy], "raw_peak": float(np.max(safe)),
        "raw_sum": total, "finite_fraction": float(finite.mean()),
    }
    return arr, x, y, meta


def main() -> int:
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserving existing v57 outputs: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    report = {
        "task_id": TASK, "report_id": REPORT, "phase": "P2 native Huygens field-shift diagnostic",
        "started_utc": datetime.now(timezone.utc).isoformat(), "status": "preflight",
        "input_sha256": {}, "source_sha256": {}, "prelaunch_processes": [], "fields": [], "errors": [],
        "limits": [
            "Only 400 nm/order 56 and six object-height fields are tested.",
            "Huygens results are unnormalized raw native point responses; no finite-core noncoherent sum, detector-pixel area integration, spectral extraction or FWHM is reported.",
            "Grid axes are stored exactly as returned by OpticStudio. The physical absolute-position mapping remains diagnostic until validated for both axes and offsets.",
        ],
    }
    app = None
    try:
        for path in (MODEL_IN, PILOT, GATE, GEOMETRY):
            if not path.is_file():
                raise FileNotFoundError(path)
            report["input_sha256"][str(path.relative_to(ROOT))] = sha(path)
        pilot = json.loads(PILOT.read_text(encoding="utf-8"))
        gate = json.loads(GATE.read_text(encoding="utf-8"))
        geom = json.loads(GEOMETRY.read_text(encoding="utf-8"))
        if pilot.get("task_id") != TASK or pilot.get("report_id") != REPORT or pilot.get("errors"):
            raise ValueError("v56 pilot identity/error gate failed")
        if pilot.get("native_model", {}).get("sha256") != sha(MODEL_IN):
            raise ValueError("v56 model hash differs from pilot record")
        if gate.get("all_wavelength_fields_pass") is not True or gate.get("gate_model", {}).get("physical_geometry_unchanged") is not True:
            raise ValueError("v55 source-pupil gate unavailable")
        if geom.get("native_geometry_physics_gate_pass") is not True:
            raise ValueError("v53 native geometry physics gate unavailable")
        if nc.processes():
            report["prelaunch_processes"] = nc.processes()
            raise RuntimeError("OpticStudio process exists; refusing to launch")

        Z, app = nc.connect()
        system = app.PrimarySystem
        report["owned_processes_after_connect"] = nc.processes()
        system.LoadFile(str(MODEL_IN), False)
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength = WAVELENGTH_NM / 1000.0
        rows = geom["native_model"]["surface_table"]
        detector_surface = int(next(q["surface"] for q in rows if q["name"] == "Fixed_8192_detector"))
        grating_surface = int(next(q["surface"] for q in rows if q["name"] == "Echelle_79lpm"))
        system.LDE.GetSurfaceAt(grating_surface).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = ORDER
        fields = system.SystemData.Fields
        fields.SetFieldType(Z.SystemData.FieldType.ObjectHeight)
        fields.Normalization = Z.SystemData.FieldNormalizationType.Radial
        if int(fields.NumberOfFields) < 2:
            raise RuntimeError("expected v55 radial reference field at 1.8 mm")
        reference_field = fields.GetField(2)
        if abs(float(reference_field.X)) > 1e-10 or abs(float(reference_field.Y) - FIELD_RADIUS_MM) > 1e-10:
            raise RuntimeError("v55 radial field normalization reference changed")
        assigned = []
        for field_index, (x, y, label) in enumerate(TEST_FIELDS, start=1):
            if field_index == 1:
                f = fields.GetField(1)
                f.X, f.Y = x, y
            else:
                fields.AddField(float(x), float(y), 1.0)
                field_index = int(fields.NumberOfFields)
            assigned.append({"field_number": field_index, "x_mm": x, "y_mm": y, "label": label})
        system.UpdateStatus()
        det_rotation, det_origin = nc.frame(system, detector_surface)
        DETECTOR_FRAME_ORIGIN = det_origin
        DETECTOR_FRAME_ROTATION = det_rotation
        model_out = MODELS / "v55_huygens_field_shift_validation.zmx"
        system.SaveAs(str(model_out))
        report["native_model"] = {"path": str(model_out.relative_to(ROOT)), "sha256": sha(model_out)}
        report["fixed_configuration"] = {
            "wavelength_nm": WAVELENGTH_NM, "order": ORDER, "object_field_type": str(fields.GetFieldType()),
            "field_normalization": str(fields.Normalization), "reference_field_2_xy_mm": [float(reference_field.X), float(reference_field.Y)],
            "assigned_fields": assigned, "detector_surface": detector_surface,
            "detector_global_frame_origin_mm": det_origin.tolist(), "detector_global_frame_rotation": det_rotation.tolist(),
            "pupil_sample_size": PUPIL_SAMPLE, "image_sample_size": IMAGE_SAMPLE,
            "image_delta_setting_um": IMAGE_DELTA_UM, "normalize": False, "use_centroid": False,
        }
        origins = np.asarray([[q["x_mm"], q["y_mm"], 0.0] for q in assigned], dtype=np.float64)
        directions = np.tile(np.asarray([[0.0, 0.0, 1.0]]), (len(assigned), 1))
        native_rays = nc.batch(Z, system, origins, directions, detector_surface)
        ray_columns = ["ray_number", "error_code", "vignette_code", "global_x_mm", "global_y_mm", "global_z_mm", "l", "m", "n"]
        for item, ray in zip(assigned, native_rays):
            global_p = ray[3:6]
            local_p = det_rotation.T @ (global_p - det_origin)
            item["chief_ray_detector_row"] = ray.tolist()
            item["chief_ray_detector_local_mm"] = local_p.tolist()
            item["chief_ray_survived"] = bool(int(ray[1]) == 0 and int(ray[2]) == 0)

        for item in assigned:
            analysis = system.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.HuygensPsf)
            try:
                settings = Z.Analysis.Settings.Psf.IAS_HuygensPsf(analysis.GetSettings())
                settings.Field.SetFieldNumber(item["field_number"])
                settings.Wavelength.SetWavelengthNumber(1)
                settings.PupilSampleSize = getattr(Z.Analysis.SampleSizes, f"S_{PUPIL_SAMPLE}x{PUPIL_SAMPLE}")
                settings.ImageSampleSize = getattr(Z.Analysis.SampleSizes, f"S_{IMAGE_SAMPLE}x{IMAGE_SAMPLE}")
                settings.ImageDelta = IMAGE_DELTA_UM
                settings.Normalize = False
                settings.UseCentroid = False
                settings.UsePolarization = False
                stem = f"huygens_400nm_order56_{item['label']}_field{item['field_number']}"
                cfg, txt, npz = OUT / f"{stem}.CFG", OUT / f"{stem}.txt", OUT / f"{stem}.npz"
                settings.SaveTo(str(cfg))
                analysis.ApplyAndWaitForCompletion()
                results = analysis.GetResults()
                if int(results.NumberOfDataGrids) < 1:
                    raise RuntimeError(f"no Huygens data grid for {item['label']}")
                results.GetTextFile(str(txt))
                array, gx, gy, meta = grid_array(results.GetDataGrid(0))
                np.savez_compressed(npz, intensity=array, x_grid_native=gx, y_grid_native=gy)
                field_record = {
                    **item, "cfg_path": str(cfg.relative_to(ROOT)), "text_path": str(txt.relative_to(ROOT)),
                    "npz_path": str(npz.relative_to(ROOT)), "grid": meta,
                }
                report["fields"].append(field_record)
                dump(OUT / "continuation.json", {**report, "status": f"Huygens field {item['field_number']} completed"})
            finally:
                analysis.Close()

        report["grid_shift_test"] = {
            "unique_grid_minmax_sets": len({tuple((q["grid"]["min_x_native"], q["grid"]["min_y_native"], q["grid"]["dx_native"], q["grid"]["dy_native"])) for q in report["fields"]}),
            "chief_local_position_spread_x_mm": float(np.ptp([q["chief_ray_detector_local_mm"][0] for q in report["fields"]])),
            "chief_local_position_spread_y_mm": float(np.ptp([q["chief_ray_detector_local_mm"][1] for q in report["fields"]])),
            "all_chief_rays_reach_detector": all(q["chief_ray_survived"] for q in report["fields"]),
            "interpretation": "Empirical field-shift comparison only; do not noncoherently sum source PSFs until native grid axes and absolute detector transformation have been independently checked.",
        }
        report["status"] = "field-shift diagnostic complete; full-core PSF and LSF not yet qualified"
    except Exception:
        report["errors"].append(traceback.format_exc())
        report["status"] = "failed; preserve failure and repair in a new version"
    finally:
        if app is not None:
            app.CloseApplication()
            report["owned_application_closed"] = True
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report["source_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in [CODE / "validate_huygens_field_shifts.py", CODE / "REPRODUCTION.md"] if p.is_file()}
        dump(OUT / "field_shift_validation.json", report)
        dump(OUT / "continuation.json", report)
        files = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name not in {"delivery_manifest.json"})
        manifest = {
            "task_id": TASK, "report_id": REPORT, "version": CODE.name,
            "files": [{"path": str(p.relative_to(ROOT)), "size_bytes": p.stat().st_size, "sha256": sha(p)} for p in files],
            "missing_files": [], "hash_mismatches": [],
        }
        dump(OUT / "delivery_manifest.json", manifest)
    print(json.dumps({"status": report["status"], "errors": report["errors"], "field_count": len(report["fields"])}, ensure_ascii=False))
    return 0 if report["status"].startswith("field-shift diagnostic complete") else 1


if __name__ == "__main__":
    raise SystemExit(main())
