"""Audit v60 delivery integrity and detector-pixel midpoint convergence.

This is read-only with respect to v60. It reuses the saved native Huygens
intensity arrays; it does not launch OpticStudio or alter any source model.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

ROOT = Path(__file__).resolve().parents[2]
CODE = Path(__file__).resolve().parent
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
V60 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
PIXEL_UM = 9.0
DETECTOR_HALF_MM = 36.864
SUBPIXEL_STEPS_UM = (0.5, 0.25)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def fwhm_from_profile(x: np.ndarray, y: np.ndarray):
    y = np.asarray(y, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    if len(y) < 3 or np.max(y) <= 0:
        return None
    peak = int(np.argmax(y))
    half = float(y[peak] / 2)
    left = next((i for i in range(peak - 1, -1, -1) if y[i] < half <= y[i + 1]), None)
    right = next((i for i in range(peak, len(y) - 1) if y[i] >= half > y[i + 1]), None)
    if left is None or right is None:
        return None
    xl = x[left] + (half-y[left])*(x[left+1]-x[left])/(y[left+1]-y[left])
    xr = x[right] + (half-y[right])*(x[right+1]-x[right])/(y[right+1]-y[right])
    return float(xr-xl)


def read_v60():
    report = json.loads((V60 / "full_core_huygens_400nm.json").read_text(encoding="utf-8"))
    old_manifest = json.loads((V60 / "delivery_manifest.json").read_text(encoding="utf-8"))
    manifest_map = {x["path"].replace("\\", "/"): x for x in old_manifest["files"]}
    checks = []
    for field in report["fields"]:
        p = ROOT / field["npz"]
        key = field["npz"].replace("\\", "/")
        expected = manifest_map.get(key, {}).get("sha256")
        actual = sha(p) if p.is_file() else None
        checks.append({"path": key, "exists": p.is_file(), "manifest_sha256": expected,
                       "actual_sha256": actual, "matches": bool(p.is_file() and expected == actual)})
    if len(report["fields"]) != 185 or len(checks) != 185 or not all(x["matches"] for x in checks):
        raise RuntimeError("v60 field count or raw Huygens NPZ integrity check failed")
    return report, old_manifest, checks


def detector_roi(fields, step_um):
    centers = np.asarray([q["huygens_text_center_mm"] for q in fields], dtype=np.float64) * 1000.0
    min_x = min(centers[:, 0] + min(q["grid"]["min_x_um"] for q in fields))
    max_x = max(centers[:, 0] + max(q["grid"]["min_x_um"] + (q["grid"]["grid_Nx"]-1)*q["grid"]["dx_um"] for q in fields))
    min_y = min(centers[:, 1] + min(q["grid"]["min_y_um"] for q in fields))
    max_y = max(centers[:, 1] + max(q["grid"]["min_y_um"] + (q["grid"]["grid_Ny"]-1)*q["grid"]["dy_um"] for q in fields))
    det_min = -DETECTOR_HALF_MM * 1000.0
    ix0 = max(0, int(np.floor((min_x-det_min)/PIXEL_UM))-1)
    ix1 = min(8191, int(np.ceil((max_x-det_min)/PIXEL_UM))+1)
    iy0 = max(0, int(np.floor((min_y-det_min)/PIXEL_UM))-1)
    iy1 = min(8191, int(np.ceil((max_y-det_min)/PIXEL_UM))+1)
    ix, iy = np.arange(ix0, ix1+1), np.arange(iy0, iy1+1)
    return centers, det_min, ix, iy


def integrate_one_fiber(fields, fiber, centers, det_min, ix, iy, step_um):
    n = int(round(PIXEL_UM / step_um))
    if abs(n*step_um-PIXEL_UM) > 1e-12:
        raise ValueError("pixel pitch must be divisible by subpixel spacing")
    x = det_min + ix[:, None]*PIXEL_UM + (np.arange(n)[None, :]+0.5)*step_um
    x = x.ravel()
    y = det_min + iy[:, None]*PIXEL_UM + (np.arange(n)[None, :]+0.5)*step_um
    y = y.ravel()
    accumulated = np.zeros((len(y), len(x)), dtype=np.float64)
    chunk_rows = 96
    for field_index, field in enumerate(q for q in fields if q["fiber"] == fiber):
        with np.load(ROOT / field["npz"]) as z:
            data = np.asarray(z["intensity_yx"], dtype=np.float64)
            x_local = np.asarray(z["x_local_um"], dtype=np.float64)
            y_local = np.asarray(z["y_local_um"], dtype=np.float64)
        interp = RegularGridInterpolator((y_local, x_local), data, bounds_error=False, fill_value=0.0)
        cx, cy = centers[[i for i, f in enumerate(fields) if f["fiber"] == fiber][field_index]]
        for start in range(0, len(y), chunk_rows):
            yy = y[start:start+chunk_rows]
            X, Y = np.meshgrid(x, yy)
            query = np.column_stack(((Y-cy).ravel(), (X-cx).ravel()))
            accumulated[start:start+len(yy)] += field["area_weight"] * interp(query).reshape(len(yy), len(x))
    pixel_power = accumulated.reshape(len(iy), n, len(ix), n).sum(axis=(1, 3)) * step_um**2
    return pixel_power


def main():
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserving prior v61 output: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    code_files = [CODE / "audit_pixel_integration_convergence.py", CODE / "REPRODUCTION.md"]
    report, old_manifest, checks = read_v60()
    fields = report["fields"]
    result = {
        "task_id": TASK, "report_id": REPORT, "version": CODE.name,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "read-only audit of v60 saved PSFs and midpoint quadrature convergence; no OpticStudio launch",
        "v60_npz_integrity": {"count": len(checks), "matches": sum(x["matches"] for x in checks), "checks": checks},
        "v60_manifest_log_note": None,
        "settings": {"subpixel_steps_um": SUBPIXEL_STEPS_UM, "pixel_pitch_um": PIXEL_UM,
                      "grid_axes": "image_y,image_x", "interpolator": "bilinear RegularGridInterpolator",
                      "raw_no_renormalization": True},
        "fibers": [], "errors": [],
    }
    log_rec = next((x for x in old_manifest["files"] if x["path"].replace("\\", "/").endswith("/local_run.log")), None)
    if log_rec:
        log_path = ROOT / log_rec["path"]
        result["v60_manifest_log_note"] = {
            "manifest_sha256": log_rec["sha256"], "actual_sha256": sha(log_path),
            "manifest_bytes": log_rec["size_bytes"], "actual_bytes": log_path.stat().st_size,
            "interpretation": "terminal Tee appended the final status after v60 generated its manifest; v60 preserved unchanged",
        }
    dispersion = {int(q["fiber"]): q for q in report["dispersion_and_preliminary_lsf"]["fibers"]}
    detector = None
    for step in SUBPIXEL_STEPS_UM:
        centers, det_min, ix, iy = detector_roi(fields, step)
        if detector is None:
            detector = (centers, det_min, ix, iy)
        elif not (np.array_equal(ix, detector[2]) and np.array_equal(iy, detector[3])):
            raise RuntimeError("detector pixel ROI changed with quadrature step")
        for fiber in range(1, 6):
            power = integrate_one_fiber(fields, fiber, centers, det_min, ix, iy, step)
            np.savez_compressed(OUT / f"pixel_integrated_fiber{fiber}_step{step:g}um.npz",
                                pixel_power=power, pixel_ix=ix, pixel_iy=iy,
                                detector_pixel_center_x_um=det_min+(ix+0.5)*PIXEL_UM,
                                detector_pixel_center_y_um=det_min+(iy+0.5)*PIXEL_UM)
            base = next(x for x in report["pixel_integration"]["results"].values() if x["path"].endswith(f"fiber{fiber}_400nm_order56.npz"))
            item = next((x for x in result["fibers"] if x["fiber"] == fiber), None)
            if item is None:
                item = {"fiber": fiber, "pixel_integrations": [], "fwhm": []}
                result["fibers"].append(item)
            d = dispersion[fiber]["dispersion_magnitude_um_per_nm"]
            item["pixel_integrations"].append({"step_um": step, "power_sum_raw": float(power.sum()),
                                               "shape_yx": list(power.shape), "npz": f"pixel_integrated_fiber{fiber}_step{step:g}um.npz"})
            xx, yy = np.meshgrid(det_min+(ix+0.5)*PIXEL_UM, det_min+(iy+0.5)*PIXEL_UM)
            vec = np.asarray(dispersion[fiber]["dispersion_vector_um_per_nm"], dtype=np.float64)
            dhat = vec / np.linalg.norm(vec)
            pminus = np.asarray(dispersion[fiber]["lambda_minus_detector_local_mm"], dtype=np.float64)[:2] * 1000
            pplus = np.asarray(dispersion[fiber]["lambda_plus_detector_local_mm"], dtype=np.float64)[:2] * 1000
            center = (pminus+pplus)*0.5
            coord = (xx-center[0])*dhat[0]+(yy-center[1])*dhat[1]
            bins = np.floor((coord+PIXEL_UM/2)/PIXEL_UM).astype(int)
            prof_bins = np.arange(int(bins.min()), int(bins.max())+1)
            profile = np.asarray([power[bins == b].sum() for b in prof_bins])
            width_um = fwhm_from_profile(prof_bins*PIXEL_UM, profile)
            item["fwhm"].append({"step_um": step, "fwhm_um": width_um,
                                 "fwhm_nm": None if width_um is None else float(width_um/d),
                                 "dispersion_um_per_nm": d})
    for item in result["fibers"]:
        a, b = item["fwhm"]
        pa, pb = item["pixel_integrations"]
        item["fwhm_delta_nm_abs"] = abs(a["fwhm_nm"]-b["fwhm_nm"])
        item["fwhm_delta_percent_of_fine"] = 100*item["fwhm_delta_nm_abs"]/abs(b["fwhm_nm"])
        item["power_delta_percent_of_fine"] = 100*abs(pa["power_sum_raw"]-pb["power_sum_raw"])/abs(pb["power_sum_raw"])
        item["midpoint_quadrature_gate_pass"] = bool(item["fwhm_delta_nm_abs"] <= 0.0005 and
                                                       item["fwhm_delta_percent_of_fine"] <= 3.0 and
                                                       item["power_delta_percent_of_fine"] <= 1.0)
    result["midpoint_quadrature_gate"] = {"all_fibers_pass": all(x["midpoint_quadrature_gate_pass"] for x in result["fibers"]),
                                          "limits": {"fwhm_abs_nm": 0.0005, "fwhm_relative_percent": 3.0, "power_relative_percent": 1.0},
                                          "qualification_boundary": "only midpoint integration of the same 0.5 um native Huygens grids; does not qualify Huygens pupil/image sampling, image window, source-node convergence, wavelength-step convergence or fullband"}
    result["source_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in code_files}
    result["finished_utc"] = datetime.now(timezone.utc).isoformat()
    dump(OUT / "pixel_integration_convergence.json", result)
    manifest = []
    for p in sorted(q for q in OUT.rglob("*") if q.is_file() and q.name != "delivery_manifest.json"):
        manifest.append({"path": str(p.relative_to(ROOT)).replace("\\", "/"), "size_bytes": p.stat().st_size, "sha256": sha(p)})
    dump(OUT / "delivery_manifest.json", {"task_id": TASK, "report_id": REPORT, "version": CODE.name,
                                           "files": manifest, "missing_files": [], "hash_mismatches": []})
    print(json.dumps({"status": "complete", "integrity": f"{len(checks)}/{len(checks)}", "quadrature_gate": result["midpoint_quadrature_gate"]["all_fibers_pass"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
