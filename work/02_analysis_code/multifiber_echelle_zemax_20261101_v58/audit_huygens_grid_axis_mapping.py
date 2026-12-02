"""Audit OpticStudio Huygens grid axis order against its native text listing.

No Zemax calculation is performed. This analysis detects whether Grid.Values
axis 0/1 correspond to image X/Y and whether their signs match MinX/MinY.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
V57 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[Ee][-+]?\d+)?")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def nums_for_prefix(lines: list[str], prefix: str) -> list[float]:
    line = next((line for line in lines if line.strip().startswith(prefix)), None)
    if line is None:
        raise ValueError(f"missing text key: {prefix}")
    values = [float(q) for q in NUM.findall(line.split(":", 1)[-1])]
    if len(values) < 2:
        raise ValueError(f"could not parse two values for {prefix}: {line!r}")
    return values[:2]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = V57 / "field_shift_validation.json"
    if not report_path.is_file():
        raise FileNotFoundError(report_path)
    upstream = json.loads(report_path.read_text(encoding="utf-8"))
    if upstream.get("task_id") != TASK or upstream.get("report_id") != REPORT or upstream.get("errors"):
        raise ValueError("v57 report identity/error gate failed")
    result = {
        "task_id": TASK, "report_id": REPORT, "phase": "P2 Huygens grid-axis audit",
        "status": "running", "input_sha256": {str(report_path.relative_to(ROOT)): sha(report_path)},
        "fields": [], "errors": [],
        "source": "Ansys OpticStudio Huygens PSF help states Use Centroid off centers the image grid at the field chief ray and reports the Huygens PSF centroid offset: https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Huygens_PSF.html",
    }
    for item in upstream["fields"]:
        txt = ROOT / item["text_path"]
        npz = ROOT / item["npz_path"]
        for path in (txt, npz):
            if not path.is_file():
                raise FileNotFoundError(path)
            result["input_sha256"][str(path.relative_to(ROOT))] = sha(path)
        lines = txt.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        center_mm = nums_for_prefix(lines, "中心坐标")
        offset_mm = nums_for_prefix(lines, "中心偏移")
        centroid_mm = nums_for_prefix(lines, "中心点坐标")
        if not np.allclose(np.asarray(center_mm) + np.asarray(offset_mm), centroid_mm, rtol=0, atol=2e-7):
            raise ValueError(f"text center+offset does not match centroid for {item['label']}")
        center_from_ray = np.asarray(item["chief_ray_detector_local_mm"][:2], dtype=np.float64)
        center_delta_mm = (np.asarray(center_mm) - center_from_ray).tolist()
        q = np.load(npz)
        image = np.asarray(q["intensity"], dtype=np.float64)
        grid = item["grid"]
        ax0 = float(grid["min_x_native"]) + np.arange(image.shape[0]) * float(grid["dx_native"])
        ax1 = float(grid["min_y_native"]) + np.arange(image.shape[1]) * float(grid["dy_native"])
        mass0 = image.sum(axis=1)
        mass1 = image.sum(axis=0)
        c0 = float(np.dot(ax0, mass0) / image.sum())
        c1 = float(np.dot(ax1, mass1) / image.sum())
        text_offset_um = (np.asarray(offset_mm, dtype=np.float64) * 1000.0).tolist()
        result["fields"].append({
            "label": item["label"], "field_number": item["field_number"],
            "chief_detector_local_mm": center_from_ray.tolist(), "text_grid_center_mm": center_mm,
            "text_center_minus_ray_mm": center_delta_mm,
            "text_psf_centroid_offset_um": text_offset_um,
            "raw_array_moment_axis0_um": c0, "raw_array_moment_axis1_um": c1,
            "moment_mapping_candidate_axis0_is_x": [c0, c1],
            "moment_mapping_candidate_axis0_is_y": [c1, c0],
            "array_shape": list(image.shape), "grid_min_xy": [grid["min_x_native"], grid["min_y_native"]],
            "grid_delta_xy": [grid["dx_native"], grid["dy_native"]],
        })
    candidates = []
    for axis0_is_x in (True, False):
        for sign_x in (-1, 1):
            for sign_y in (-1, 1):
                errors = []
                for field in result["fields"]:
                    x0, x1 = field["raw_array_moment_axis0_um"], field["raw_array_moment_axis1_um"]
                    px, py = (x0, x1) if axis0_is_x else (x1, x0)
                    pred = np.asarray([sign_x * px, sign_y * py])
                    obs = np.asarray(field["text_psf_centroid_offset_um"])
                    errors.append(pred - obs)
                e = np.asarray(errors)
                candidates.append({
                    "axis0_is_x": axis0_is_x, "sign_x": sign_x, "sign_y": sign_y,
                    "rms_error_um": float(np.sqrt(np.mean(e * e))),
                    "max_abs_error_um": float(np.max(np.abs(e))),
                })
    candidates.sort(key=lambda q: q["rms_error_um"])
    result["mapping_candidates"] = candidates
    best = candidates[0]
    result["best_mapping"] = best
    result["chief_center_max_abs_delta_um"] = float(max(np.max(np.abs(np.asarray(q["text_center_minus_ray_mm"]))) for q in result["fields"]) * 1000.0)
    result["mapping_pass"] = bool(best["axis0_is_x"] is False and best["sign_x"] == 1 and best["sign_y"] == 1 and best["max_abs_error_um"] < 0.02 and result["chief_center_max_abs_delta_um"] < 0.001)
    result["status"] = "grid axis mapping verified from native text vs API arrays" if result["mapping_pass"] else "grid axis mapping not yet verified; do not integrate or shift PSFs"
    result["limits"] = [
        "Only six existing 400 nm/order 56 point-source outputs were audited; no Zemax launch or new optical calculation.",
        "This establishes the array-axis convention and chief-ray reference only, not absolute detector pixel integration or finite-core LSF qualification.",
        "The v57 moment metadata treated axis 0 as X; raw v57 arrays are preserved, and its derived centroid moment fields must not be used.",
    ]
    result["source_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in [CODE / "audit_huygens_grid_axis_mapping.py", CODE / "REPRODUCTION.md"] if p.is_file()}
    (OUT / "grid_axis_audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest_files = [report_path, *[ROOT / q for item in upstream["fields"] for q in (item["text_path"], item["npz_path"])], CODE / "audit_huygens_grid_axis_mapping.py", CODE / "REPRODUCTION.md", OUT / "grid_axis_audit.json"]
    manifest = {"task_id": TASK, "report_id": REPORT, "version": CODE.name, "files": [{"path": str(p.relative_to(ROOT)), "size_bytes": p.stat().st_size, "sha256": sha(p)} for p in manifest_files], "missing_files": [], "hash_mismatches": []}
    (OUT / "delivery_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "best_mapping": best, "chief_center_max_abs_delta_um": result["chief_center_max_abs_delta_um"], "field_count": len(result["fields"])}, ensure_ascii=False))
    return 0 if result["mapping_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
