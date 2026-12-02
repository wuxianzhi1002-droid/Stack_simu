"""Read-only audit of OpticStudio Huygens grid axes against native text output."""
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
V58_FAILURE = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58/failed_preflight.json"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[Ee][-+]?\d+)?")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_text_auto(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    if raw.startswith(b"\xff\xfe"):
        return raw.decode("utf-16-le"), "utf-16-le-bom"
    if raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16-be"), "utf-16-be-bom"
    try:
        return raw.decode("utf-8-sig"), "utf-8-sig"
    except UnicodeDecodeError:
        return raw.decode("gb18030"), "gb18030"


def nums_for_prefix(lines: list[str], prefix: str) -> list[float]:
    line = next((line for line in lines if line.strip().startswith(prefix)), None)
    if line is None:
        raise ValueError(f"missing text key: {prefix}")
    values = [float(q) for q in NUM.findall(line)]
    if len(values) < 2:
        raise ValueError(f"could not parse two values for {prefix}: {line!r}")
    return values[:2]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = V57 / "field_shift_validation.json"
    if not report_path.is_file() or not V58_FAILURE.is_file():
        raise FileNotFoundError("v57 report or preserved v58 failure record missing")
    upstream = json.loads(report_path.read_text(encoding="utf-8"))
    old_failure = json.loads(V58_FAILURE.read_text(encoding="utf-8"))
    if upstream.get("task_id") != TASK or upstream.get("report_id") != REPORT or upstream.get("errors"):
        raise ValueError("v57 report identity/error gate failed")
    if old_failure.get("version") != "multifiber_echelle_zemax_20261101_v58":
        raise ValueError("v58 failure identity mismatch")
    result = {
        "task_id": TASK, "report_id": REPORT, "phase": "P2 Huygens grid-axis audit",
        "status": "running", "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in (report_path, V58_FAILURE)},
        "text_encodings": {}, "fields": [], "errors": [],
        "method_note": "Native text center coordinates and centroid offsets are compared against the centroid computed from API Grid.Values under all X/Y axis permutations and signs.",
        "documentation": "https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Huygens_PSF.html",
    }
    for item in upstream["fields"]:
        txt = ROOT / item["text_path"]
        npz = ROOT / item["npz_path"]
        for path in (txt, npz):
            if not path.is_file():
                raise FileNotFoundError(path)
            result["input_sha256"][str(path.relative_to(ROOT))] = sha(path)
        text, encoding = read_text_auto(txt)
        result["text_encodings"][str(txt.relative_to(ROOT))] = encoding
        lines = text.splitlines()
        center_mm = nums_for_prefix(lines, "中心坐标")
        offset_mm = nums_for_prefix(lines, "中心偏移")
        centroid_mm = nums_for_prefix(lines, "中心点坐标")
        if not np.allclose(np.asarray(center_mm) + np.asarray(offset_mm), centroid_mm, rtol=0, atol=2e-7):
            raise ValueError(f"text center+offset does not match centroid for {item['label']}")
        center_from_ray = np.asarray(item["chief_ray_detector_local_mm"][:2], dtype=np.float64)
        center_delta_mm = (np.asarray(center_mm) - center_from_ray).tolist()
        with np.load(npz) as archive:
            image = np.asarray(archive["intensity"], dtype=np.float64)
        grid = item["grid"]
        ax0 = float(grid["min_x_native"]) + np.arange(image.shape[0]) * float(grid["dx_native"])
        ax1 = float(grid["min_y_native"]) + np.arange(image.shape[1]) * float(grid["dy_native"])
        mass0 = image.sum(axis=1)
        mass1 = image.sum(axis=0)
        c0 = float(np.dot(ax0, mass0) / image.sum())
        c1 = float(np.dot(ax1, mass1) / image.sum())
        text_offset_um = (np.asarray(offset_mm, dtype=np.float64) * 1000.0).tolist()
        result["fields"].append({
            "label": item["label"], "field_number": item["field_number"], "text_encoding": encoding,
            "chief_detector_local_mm": center_from_ray.tolist(), "text_grid_center_mm": center_mm,
            "text_center_minus_ray_mm": center_delta_mm, "text_psf_centroid_offset_um": text_offset_um,
            "raw_array_moment_axis0_um": c0, "raw_array_moment_axis1_um": c1,
            "candidate_axis0_is_x": [c0, c1], "candidate_axis0_is_y": [c1, c0],
            "array_shape": list(image.shape), "grid_min_xy": [grid["min_x_native"], grid["min_y_native"]],
            "grid_delta_xy": [grid["dx_native"], grid["dy_native"]],
        })
    candidates = []
    for axis0_is_x in (True, False):
        for sign_x in (-1, 1):
            for sign_y in (-1, 1):
                errors = []
                for field in result["fields"]:
                    c0, c1 = field["raw_array_moment_axis0_um"], field["raw_array_moment_axis1_um"]
                    px, py = (c0, c1) if axis0_is_x else (c1, c0)
                    errors.append(np.asarray([sign_x * px, sign_y * py]) - np.asarray(field["text_psf_centroid_offset_um"]))
                e = np.asarray(errors)
                candidates.append({"axis0_is_x": axis0_is_x, "sign_x": sign_x, "sign_y": sign_y,
                                   "rms_error_um": float(np.sqrt(np.mean(e * e))),
                                   "max_abs_error_um": float(np.max(np.abs(e)))})
    candidates.sort(key=lambda q: q["rms_error_um"])
    best = candidates[0]
    center_max_um = float(max(np.max(np.abs(np.asarray(q["text_center_minus_ray_mm"]))) for q in result["fields"]) * 1000.0)
    result["mapping_candidates"] = candidates
    result["best_mapping"] = best
    result["chief_center_max_abs_delta_um"] = center_max_um
    result["mapping_pass"] = bool(not best["axis0_is_x"] and best["sign_x"] == 1 and best["sign_y"] == 1 and best["max_abs_error_um"] < 0.02 and center_max_um < 0.001)
    result["status"] = "grid axis mapping verified from native text vs API arrays" if result["mapping_pass"] else "grid axis mapping not yet verified; do not integrate or shift PSFs"
    result["limits"] = [
        "Only six existing 400 nm/order 56 point-source outputs were audited; no Zemax launch or new optical calculation.",
        "This establishes the array-axis convention and chief-ray reference only, not absolute detector pixel integration or finite-core LSF qualification.",
        "The v57 moment metadata treated axis 0 as X; raw v57 arrays are preserved, and its derived centroid moment fields must not be used.",
    ]
    result["source_sha256"] = {str(p.relative_to(ROOT)): sha(p) for p in (CODE / "audit_huygens_grid_axis_mapping.py", CODE / "REPRODUCTION.md") if p.is_file()}
    out_json = OUT / "grid_axis_audit.json"
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest_files = [report_path, V58_FAILURE, *[ROOT / q for item in upstream["fields"] for q in (item["text_path"], item["npz_path"])], CODE / "audit_huygens_grid_axis_mapping.py", CODE / "REPRODUCTION.md", out_json]
    manifest = {"task_id": TASK, "report_id": REPORT, "version": CODE.name,
                "files": [{"path": str(p.relative_to(ROOT)), "size_bytes": p.stat().st_size, "sha256": sha(p)} for p in manifest_files],
                "missing_files": [], "hash_mismatches": []}
    (OUT / "delivery_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "best_mapping": best, "chief_center_max_abs_delta_um": center_max_um, "field_count": len(result["fields"])}, ensure_ascii=False))
    return 0 if result["mapping_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
