"""Native Huygens PSFs for the frozen 37-node full-core source sample at 400 nm.

The source nodes are the equal-area spatial sample from v43, reused only for
their verified XY offsets and area weights. All optical PSFs are recomputed in
the fixed native v57 prescription; no v43 optical ray bundles are reused.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import re
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
MODELS = ROOT / "work/01_simulation_models" / CODE.name
V8 = CODE.with_name("multifiber_echelle_zemax_20261101_v8")
V43 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43"
V53 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53"
V55 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v55"
V57 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57"
V59 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59"
MODEL_IN = ROOT / "work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx"
PUPIL_GATE = V55 / "source_pupil_gate.json"
FIELD_REPORT = V57 / "field_shift_validation.json"
GRID_AUDIT = V59 / "grid_axis_audit.json"
SOURCE_NPZ = V43 / "native_physical_bundle_400nm.npz"
GEOMETRY = V53 / "native_candidate_replay.json"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
WAVELENGTH_NM = 400
ORDER = 56
PUPIL_SAMPLE = 128
IMAGE_SAMPLE = 256
IMAGE_DELTA_UM = 0.5
CORE_RADIUS_MM = 0.2
FIBER_Y_MM = [-1.6, -0.8, 0.0, 0.8, 1.6]
DETECTOR_HALF_MM = 36.864
PIXEL_UM = 9.0
SUBPIXEL_UM = 0.5
DISPERSION_STEP_NM = 0.005
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[Ee][-+]?\d+)?")

sys.path.insert(0, str(V8))
import native_common as nc


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def read_text_auto(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"\xff\xfe"):
        return raw.decode("utf-16-le")
    if raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16-be")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("gb18030")


def text_values(path: Path, prefix: str) -> list[float]:
    line = next(q for q in read_text_auto(path).splitlines() if q.strip().startswith(prefix))
    vals = [float(v) for v in NUM.findall(line)]
    if len(vals) < 2:
        raise ValueError(f"failed parsing {prefix}: {line!r}")
    return vals[:2]


def source_nodes():
    with np.load(SOURCE_NPZ) as archive:
        source = np.asarray(archive["source"], dtype=np.float64)
        meta = np.asarray(archive["meta"], dtype=np.float64)
    result = []
    patterns = []
    for fiber_id, y_center in enumerate(FIBER_Y_MM, start=1):
        idx = np.where(np.rint(meta[:, 0]).astype(int) == fiber_id)[0]
        xy = source[idx, :2] - np.asarray([0.0, y_center])
        rounded = np.round(xy, 12)
        unique, inverse, counts = np.unique(rounded, axis=0, return_inverse=True, return_counts=True)
        weights = np.bincount(inverse, weights=meta[idx, 1])
        if len(unique) != 37 or not np.all(counts == 61):
            raise ValueError(f"fiber {fiber_id}: expected 37 core nodes x 61 pupil rays")
        if np.max(np.linalg.norm(unique, axis=1)) > CORE_RADIUS_MM + 1e-10:
            raise ValueError(f"fiber {fiber_id}: source node outside full 0.4 mm core")
        if not np.allclose(weights, np.full(37, 1 / 37), rtol=0, atol=1e-12):
            raise ValueError(f"fiber {fiber_id}: area weights are not equal 1/37")
        if abs(float(weights.sum()) - 1.0) > 1e-12:
            raise ValueError(f"fiber {fiber_id}: source area weights do not sum to one")
        patterns.append(unique)
        for k, (offset, weight) in enumerate(zip(unique, weights), start=1):
            result.append({"fiber": fiber_id, "node": k, "offset_x_mm": float(offset[0]),
                           "offset_y_mm": float(offset[1]), "field_x_mm": float(offset[0]),
                           "field_y_mm": float(offset[1] + y_center), "area_weight": float(weight)})
    if any(not np.array_equal(patterns[0], q) for q in patterns[1:]):
        raise ValueError("the five fibers do not share the same spatial core sample")
    return result, patterns[0]


def fwhm_from_profile(x: np.ndarray, y: np.ndarray):
    y = np.asarray(y, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    if len(y) < 3 or np.max(y) <= 0:
        return None
    peak = int(np.argmax(y))
    half = float(y[peak] / 2)
    left_idx = next((i for i in range(peak - 1, -1, -1) if y[i] < half <= y[i + 1]), None)
    right_idx = next((i for i in range(peak, len(y) - 1) if y[i] >= half > y[i + 1]), None)
    if left_idx is None or right_idx is None:
        return None
    xl = x[left_idx] + (half - y[left_idx]) * (x[left_idx + 1] - x[left_idx]) / (y[left_idx + 1] - y[left_idx])
    xr = x[right_idx] + (half - y[right_idx]) * (x[right_idx + 1] - x[right_idx]) / (y[right_idx + 1] - y[right_idx])
    return float(xr - xl)


def main() -> int:
    if OUT.exists() and any(p.name != "local_run.log" for p in OUT.iterdir()):
        raise FileExistsError(f"preserving prior v60 output; refusing overwrite: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    inputs = (MODEL_IN, PUPIL_GATE, FIELD_REPORT, GRID_AUDIT, SOURCE_NPZ, GEOMETRY)
    report = {
        "task_id": TASK, "report_id": REPORT, "phase": "P2 37-node full-core Huygens and 400 nm pilot LSF",
        "started_utc": datetime.now(timezone.utc).isoformat(), "status": "preflight",
        "input_sha256": {}, "source_sha256": {}, "fields": [], "errors": [],
        "settings": {"wavelength_nm": WAVELENGTH_NM, "order": ORDER, "source_nodes_per_fiber": 37,
                     "fibers": 5, "pupil_sample": PUPIL_SAMPLE, "image_sample": IMAGE_SAMPLE,
                     "image_delta_um": IMAGE_DELTA_UM, "normalize": False, "use_centroid": False,
                     "use_polarization": False, "pixel_um": PIXEL_UM, "subpixel_um": SUBPIXEL_UM,
                     "detector_fixed_edges_mm": [-DETECTOR_HALF_MM, DETECTOR_HALF_MM]},
        "scope_limits": [
            "One wavelength/order (400 nm, m=56) only; not fullband coverage or final FWHM qualification.",
            "37 equal-weight area nodes are a finite spatial sample; no 37-to-91 convergence comparison yet.",
            "Pixel-area integration uses 0.5 um midpoint subpixels after bilinear interpolation of the native Huygens grid; it requires a finer-grid convergence comparison.",
            "No real grating efficiency, coating, detector QE, noise or FRD model is included.",
        ],
    }
    app = None
    try:
        for p in inputs:
            if not p.is_file():
                raise FileNotFoundError(p)
            report["input_sha256"][str(p.relative_to(ROOT))] = sha(p)
        gate = json.loads(PUPIL_GATE.read_text(encoding="utf-8"))
        field_report = json.loads(FIELD_REPORT.read_text(encoding="utf-8"))
        grid_audit = json.loads(GRID_AUDIT.read_text(encoding="utf-8"))
        geometry = json.loads(GEOMETRY.read_text(encoding="utf-8"))
        if gate.get("task_id") != TASK or gate.get("report_id") != REPORT or gate.get("all_wavelength_fields_pass") is not True:
            raise ValueError("v55 source pupil gate failed identity or completion check")
        if field_report.get("task_id") != TASK or field_report.get("report_id") != REPORT or field_report.get("errors"):
            raise ValueError("v57 Huygens field shift gate failed")
        if grid_audit.get("mapping_pass") is not True:
            raise ValueError("v59 grid-axis mapping gate failed")
        if not (grid_audit["best_mapping"]["axis0_is_x"] is False and grid_audit["best_mapping"]["sign_x"] == 1 and grid_audit["best_mapping"]["sign_y"] == 1):
            raise ValueError("unexpected Huygens array axis mapping")
        if geometry.get("native_geometry_physics_gate_pass") is not True:
            raise ValueError("v53 native fixed-geometry physics gate failed")
        nodes, core_pattern = source_nodes()
        report["source_design"] = {
            "source_npz": str(SOURCE_NPZ.relative_to(ROOT)), "node_count_per_fiber": 37,
            "pupil_rays_per_area_node_in_source_archive": 61, "weights_per_area_node": "sum of 61 equal ray weights = 1/37",
            "max_core_radius_mm": float(np.max(np.linalg.norm(core_pattern, axis=1))),
            "core_sample_xy_offsets_mm": core_pattern.tolist(),
            "five_patterns_identical": True, "area_weight_sum_each_fiber": 1.0,
            "source_field_total": len(nodes),
        }
        report["prelaunch_processes"] = nc.processes()
        if report["prelaunch_processes"]:
            raise RuntimeError("OpticStudio process exists; refusing to launch")
        Z, app = nc.connect()
        system = app.PrimarySystem
        report["owned_processes_after_connect"] = nc.processes()
        system.LoadFile(str(MODEL_IN), False)
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength = WAVELENGTH_NM / 1000.0
        rows = geometry["native_model"]["surface_table"]
        detector = int(next(q["surface"] for q in rows if q["name"] == "Fixed_8192_detector"))
        grating = int(next(q["surface"] for q in rows if q["name"] == "Echelle_79lpm"))
        system.LDE.GetSurfaceAt(grating).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = ORDER
        fields = system.SystemData.Fields
        fields.SetFieldType(Z.SystemData.FieldType.ObjectHeight)
        fields.Normalization = Z.SystemData.FieldNormalizationType.Radial
        ref = fields.GetField(2)
        if abs(float(ref.X)) > 1e-10 or abs(float(ref.Y) - 1.8) > 1e-10:
            raise RuntimeError("source radial normalization reference field changed")
        for item in nodes:
            fields.AddField(float(item["field_x_mm"]), float(item["field_y_mm"]), 1.0)
            item["field_number"] = int(fields.NumberOfFields)
        system.UpdateStatus()
        det_rotation, det_origin = nc.frame(system, detector)
        if np.max(np.abs(det_rotation - np.eye(3))) > 1e-12 or np.linalg.norm(det_origin) > 1e-9:
            raise RuntimeError("fixed detector local frame no longer matches validated global-axis mapping")
        model_out = MODELS / "fixed_v57_37node_full_core_400nm_order56.zmx"
        system.SaveAs(str(model_out))
        report["native_model"] = {"path": str(model_out.relative_to(ROOT)), "sha256": sha(model_out)}
        origins = np.asarray([[q["field_x_mm"], q["field_y_mm"], 0.0] for q in nodes])
        directions = np.tile(np.asarray([[0.0, 0.0, 1.0]]), (len(nodes), 1))
        chief_rows = nc.batch(Z, system, origins, directions, detector)
        for item, ray in zip(nodes, chief_rows):
            item["chief_ray_row"] = ray.tolist()
            item["chief_ray_valid"] = bool(int(ray[1]) == 0 and int(ray[2]) == 0)
            item["chief_detector_local_mm"] = (det_rotation.T @ (ray[3:6] - det_origin)).tolist()
        if not all(q["chief_ray_valid"] for q in nodes):
            raise RuntimeError("one or more core source chief rays fail before Huygens")
        dump(OUT / "source_node_table.json", {"task_id": TASK, "report_id": REPORT, "nodes": nodes})

        for idx, item in enumerate(nodes, start=1):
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
                stem = f"huygens_400nm_order56_f{item['fiber']:02d}_n{item['node']:02d}"
                cfg, txt, npz = OUT / f"{stem}.CFG", OUT / f"{stem}.txt", OUT / f"{stem}.npz"
                settings.SaveTo(str(cfg))
                analysis.ApplyAndWaitForCompletion()
                result_set = analysis.GetResults()
                if int(result_set.NumberOfDataGrids) < 1:
                    raise RuntimeError(f"no Huygens grid for fiber {item['fiber']} node {item['node']}")
                result_set.GetTextFile(str(txt))
                grid = result_set.GetDataGrid(0)
                values = grid.Values
                intensity = np.asarray([[float(values[i, j]) for j in range(int(values.GetLength(1)))] for i in range(int(values.GetLength(0)))], dtype=np.float64)
                # v59 established Values axis 0 = image Y and axis 1 = image X.
                x_grid = float(grid.MinX) + np.arange(intensity.shape[1]) * float(grid.Dx)
                y_grid = float(grid.MinY) + np.arange(intensity.shape[0]) * float(grid.Dy)
                center_mm = text_values(txt, "中心坐标")
                offset_mm = text_values(txt, "中心偏移")
                ray_xy = np.asarray(item["chief_detector_local_mm"][:2])
                center_ray_delta_um = float(np.max(np.abs(np.asarray(center_mm) - ray_xy)) * 1000.0)
                if center_ray_delta_um > 0.001:
                    raise RuntimeError(f"Huygens center differs from chief ray by {center_ray_delta_um} um")
                np.savez_compressed(npz, intensity_yx=intensity, x_local_um=x_grid, y_local_um=y_grid)
                border = np.concatenate((intensity[0, :], intensity[-1, :], intensity[1:-1, 0], intensity[1:-1, -1]))
                case = {
                    "fiber": item["fiber"], "node": item["node"], "field_number": item["field_number"],
                    "area_weight": item["area_weight"], "source_xy_mm": [item["field_x_mm"], item["field_y_mm"]],
                    "chief_detector_local_mm": item["chief_detector_local_mm"], "huygens_text_center_mm": center_mm,
                    "huygens_text_centroid_offset_mm": offset_mm, "chief_center_delta_um": center_ray_delta_um,
                    "cfg": str(cfg.relative_to(ROOT)), "text": str(txt.relative_to(ROOT)), "npz": str(npz.relative_to(ROOT)),
                    "grid": {"array_axes": ["image_y", "image_x"], "shape_yx": list(intensity.shape),
                             "dx_um": float(grid.Dx), "dy_um": float(grid.Dy), "min_x_um": float(grid.MinX),
                             "min_y_um": float(grid.MinY), "grid_Nx": int(grid.Nx), "grid_Ny": int(grid.Ny),
                             "all_finite": bool(np.all(np.isfinite(intensity))), "raw_peak": float(intensity.max()),
                             "raw_sum": float(intensity.sum()), "border_sum_fraction": float(border.sum() / intensity.sum())},
                }
                report["fields"].append(case)
                dump(OUT / "continuation.json", {**report, "status": f"Huygens case {idx}/{len(nodes)} completed"})
                print(json.dumps({"case": idx, "total": len(nodes), "fiber": item["fiber"], "node": item["node"], "status": "ok"}, ensure_ascii=False), flush=True)
            finally:
                analysis.Close()

        if len(report["fields"]) != 185:
            raise RuntimeError(f"expected 185 completed Huygens fields, got {len(report['fields'])}")
        sub = int(round(PIXEL_UM / SUBPIXEL_UM))
        if abs(sub * SUBPIXEL_UM - PIXEL_UM) > 1e-12:
            raise ValueError("pixel pitch is not an integer multiple of subpixel step")
        pixel_results = {}
        all_centers = np.asarray([q["huygens_text_center_mm"] for q in report["fields"]]) * 1000.0
        # Dense local sparse ROI on the fixed sensor pixel lattice, not an 8192^2 full array.
        min_x = min(all_centers[:, 0] + min(q["grid"]["min_x_um"] for q in report["fields"]))
        max_x = max(all_centers[:, 0] + max(q["grid"]["min_x_um"] + (q["grid"]["grid_Nx"] - 1) * q["grid"]["dx_um"] for q in report["fields"]))
        min_y = min(all_centers[:, 1] + min(q["grid"]["min_y_um"] for q in report["fields"]))
        max_y = max(all_centers[:, 1] + max(q["grid"]["min_y_um"] + (q["grid"]["grid_Ny"] - 1) * q["grid"]["dy_um"] for q in report["fields"]))
        det_min_um = -DETECTOR_HALF_MM * 1000.0
        ix0 = max(0, int(np.floor((min_x - det_min_um) / PIXEL_UM)) - 1)
        ix1 = min(8191, int(np.ceil((max_x - det_min_um) / PIXEL_UM)) + 1)
        iy0 = max(0, int(np.floor((min_y - det_min_um) / PIXEL_UM)) - 1)
        iy1 = min(8191, int(np.ceil((max_y - det_min_um) / PIXEL_UM)) + 1)
        ix = np.arange(ix0, ix1 + 1)
        iy = np.arange(iy0, iy1 + 1)
        x_sub = det_min_um + ix[:, None] * PIXEL_UM + (np.arange(sub)[None, :] + 0.5) * SUBPIXEL_UM
        y_sub = det_min_um + iy[:, None] * PIXEL_UM + (np.arange(sub)[None, :] + 0.5) * SUBPIXEL_UM
        # Flatten the common subpixel lattice in row-major (image-y, image-x) order.
        X = np.tile(x_sub.ravel(), len(y_sub.ravel()))
        Y = np.repeat(y_sub.ravel(), len(x_sub.ravel()))
        pixel_ny, pixel_nx = len(iy), len(ix)
        for fiber in range(1, 6):
            response = np.zeros((pixel_ny * sub, pixel_nx * sub), dtype=np.float64)
            for case in (q for q in report["fields"] if q["fiber"] == fiber):
                with np.load(ROOT / case["npz"]) as archive:
                    intensity = np.asarray(archive["intensity_yx"], dtype=np.float64)
                    x_local = np.asarray(archive["x_local_um"], dtype=np.float64)
                    y_local = np.asarray(archive["y_local_um"], dtype=np.float64)
                cx, cy = np.asarray(case["huygens_text_center_mm"]) * 1000.0
                query = np.column_stack((Y - cy, X - cx))
                interp = RegularGridInterpolator((y_local, x_local), intensity, bounds_error=False, fill_value=0.0)
                response += case["area_weight"] * interp(query).reshape(response.shape)
            power = response.reshape(pixel_ny, sub, pixel_nx, sub).sum(axis=(1, 3)) * SUBPIXEL_UM * SUBPIXEL_UM
            pfile = OUT / f"pixel_integrated_fiber{fiber}_400nm_order56.npz"
            np.savez_compressed(pfile, pixel_power=power, pixel_ix=ix, pixel_iy=iy,
                                detector_pixel_center_x_um=det_min_um + (ix + 0.5) * PIXEL_UM,
                                detector_pixel_center_y_um=det_min_um + (iy + 0.5) * PIXEL_UM)
            pixel_results[fiber] = {"path": str(pfile.relative_to(ROOT)), "shape_yx": list(power.shape),
                                    "pixel_ix": [int(ix[0]), int(ix[-1])], "pixel_iy": [int(iy[0]), int(iy[-1])],
                                    "integrated_power_sum_raw": float(power.sum()),
                                    "source_psf_grid_border_sum_fraction_max": max(q["grid"]["border_sum_fraction"] for q in report["fields"] if q["fiber"] == fiber)}
        report["pixel_integration"] = {
            "method": "Bilinear interpolation of native Huygens intensity to the fixed detector lattice, then 18x18 midpoint samples per 9 um pixel (0.5 um subpixel spacing); raw, area-weighted, no post-clipping renormalization.",
            "fixed_detector_pixel_edge_origin_um": det_min_um, "pixel_pitch_um": PIXEL_UM,
            "subpixel_spacing_um": SUBPIXEL_UM, "subsamples_per_pixel_axis": sub,
            "results": pixel_results, "status": "preliminary; image-grid/interpolation/subpixel convergence not yet checked",
        }

        # Fixed-order local dispersion using the five fiber-center chief rays at lambda +/- h.
        center_origins = np.asarray([[0.0, y, 0.0] for y in FIBER_Y_MM])
        center_directions = np.tile(np.asarray([[0.0, 0.0, 1.0]]), (5, 1))
        dispersion = []
        for sign in (-1, 1):
            system.SystemData.Wavelengths.GetWavelength(1).Wavelength = (WAVELENGTH_NM + sign * DISPERSION_STEP_NM) / 1000.0
            system.LDE.GetSurfaceAt(grating).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = ORDER
            system.UpdateStatus()
            rays = nc.batch(Z, system, center_origins, center_directions, detector)
            dispersion.append(rays)
        for i, y in enumerate(FIBER_Y_MM):
            if int(dispersion[0][i, 1]) or int(dispersion[0][i, 2]) or int(dispersion[1][i, 1]) or int(dispersion[1][i, 2]):
                continue
            pminus = (det_rotation.T @ (dispersion[0][i, 3:6] - det_origin))[:2]
            pplus = (det_rotation.T @ (dispersion[1][i, 3:6] - det_origin))[:2]
            d_mm_nm = (pplus - pminus) / (2 * DISPERSION_STEP_NM)
            d_um_nm = d_mm_nm * 1000.0
            dhat = d_um_nm / np.linalg.norm(d_um_nm)
            with np.load(OUT / f"pixel_integrated_fiber{i+1}_400nm_order56.npz") as archive:
                power = np.asarray(archive["pixel_power"], dtype=np.float64)
                px = np.asarray(archive["detector_pixel_center_x_um"], dtype=np.float64)
                py = np.asarray(archive["detector_pixel_center_y_um"], dtype=np.float64)
            xx, yy = np.meshgrid(px, py)
            center = np.asarray([(pminus[0] + pplus[0]) * 500.0, (pminus[1] + pplus[1]) * 500.0])
            coord = (xx - center[0]) * dhat[0] + (yy - center[1]) * dhat[1]
            bins = np.floor((coord + PIXEL_UM / 2) / PIXEL_UM).astype(int)
            prof_bins = np.arange(int(bins.min()), int(bins.max()) + 1)
            profile = np.asarray([power[bins == b].sum() for b in prof_bins])
            fwhm_um = fwhm_from_profile(prof_bins * PIXEL_UM, profile)
            disp_mag = float(np.linalg.norm(d_um_nm))
            dispersion.append({"fiber": i + 1, "fiber_center_y_mm": y,
                               "lambda_minus_detector_local_mm": pminus.tolist(),
                               "lambda_plus_detector_local_mm": pplus.tolist(),
                               "dispersion_vector_um_per_nm": d_um_nm.tolist(),
                               "dispersion_magnitude_um_per_nm": disp_mag,
                               "pixel_integrated_projected_lsf_fwhm_um": fwhm_um,
                               "pixel_integrated_projected_lsf_fwhm_nm": None if fwhm_um is None else float(fwhm_um / disp_mag),
                               "lsf_profile_bins": prof_bins.tolist(), "lsf_profile_raw_power": profile.tolist()})
        report["dispersion_and_preliminary_lsf"] = {
            "difference_step_nm": DISPERSION_STEP_NM, "same_fixed_order": ORDER,
            "status": "single-step local derivative and one-wavelength projected LSF; step-size and numerical convergence not yet validated",
            "fibers": dispersion[2:],
        }
        report["status"] = "full 37-node Huygens core sample completed at 400 nm; preliminary pixel-integrated LSF saved; convergence pending"
    except Exception:
        report["errors"].append(traceback.format_exc())
        report["status"] = "failed; preserve diagnostics and continue in a new version"
    finally:
        if app is not None:
            app.CloseApplication()
            report["owned_application_closed"] = True
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report["source_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in (CODE / "run_full_core_huygens_400nm.py", CODE / "REPRODUCTION.md") if p.is_file()}
        dump(OUT / "full_core_huygens_400nm.json", report)
        dump(OUT / "continuation.json", report)
        manifest = []
        for p in sorted(q for q in OUT.rglob("*") if q.is_file() and q.name != "delivery_manifest.json"):
            manifest.append({"path": str(p.relative_to(ROOT)), "size_bytes": p.stat().st_size, "sha256": sha(p)})
        dump(OUT / "delivery_manifest.json", {"task_id": TASK, "report_id": REPORT, "version": CODE.name,
                                                "files": manifest, "missing_files": [], "hash_mismatches": []})
    print(json.dumps({"status": report["status"], "errors": len(report["errors"]), "huygens_cases": len(report["fields"])}, ensure_ascii=False))
    return 0 if report["status"].startswith("full 37-node Huygens core sample completed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
