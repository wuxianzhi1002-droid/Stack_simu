"""Compare v64 image-grid/window pilot against the same v63 native fields."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
V63 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v63"
V64 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v64"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def dump(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def load_grid(path: Path):
    with np.load(path) as z:
        data = np.asarray(z["intensity_yx"], dtype=np.float64)
        x = np.asarray(z["x_local_um"], dtype=np.float64)
        y = np.asarray(z["y_local_um"], dtype=np.float64)
    return data, x, y


def main():
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserving existing v65 output: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    r63 = json.loads((V63 / "full_core_huygens_400nm.json").read_text(encoding="utf-8"))
    r64 = json.loads((V64 / "image_grid_window_pilot.json").read_text(encoding="utf-8"))
    if (r63.get("task_id"), r63.get("report_id"), len(r63.get("fields", [])), len(r64.get("cases", []))) != (TASK, REPORT, 185, 10):
        raise RuntimeError("input task identity or expected result counts do not match")
    m63 = json.loads((V63 / "delivery_manifest.json").read_text(encoding="utf-8"))
    m64 = json.loads((V64 / "delivery_manifest.json").read_text(encoding="utf-8"))
    checks = []
    for manifest in (m63, m64):
        for item in manifest["files"]:
            p = ROOT / item["path"]
            actual = sha(p) if p.is_file() else None
            checks.append({"path": item["path"], "exists": p.is_file(), "expected_sha256": item["sha256"],
                           "actual_sha256": actual, "matches": p.is_file() and actual == item["sha256"]})
    if not all(x["matches"] for x in checks):
        raise RuntimeError("input delivery manifest integrity failure")
    findings = []
    for case in r64["cases"]:
        fiber, node = int(case["fiber"]), int(case["node"])
        base = next(q for q in r63["fields"] if int(q["fiber"]) == fiber and int(q["node"]) == node)
        base_data, bx, by = load_grid(ROOT / base["npz"])
        fine = next(q for q in r64["cases"] if int(q["fiber"]) == fiber and int(q["node"]) == node and q["image_delta_um"] == 0.25)
        wide = next(q for q in r64["cases"] if int(q["fiber"]) == fiber and int(q["node"]) == node and q["image_delta_um"] == 0.5)
        fine_data, fx, fy = load_grid(ROOT / fine["npz"])
        wide_data, wx, wy = load_grid(ROOT / wide["npz"])
        # Same-window comparison: sample the 0.25 um grid at the exact v63 0.5 um coordinates.
        same = fine_data[::2, ::2]
        if same.shape != base_data.shape or not np.allclose(fx[::2], bx, rtol=0, atol=1e-12) or not np.allclose(fy[::2], by, rtol=0, atol=1e-12):
            raise RuntimeError(f"fiber {fiber}: image grids do not align for same-window sampling comparison")
        base_int = float(base_data.sum() * base["grid"]["dx_um"] * base["grid"]["dy_um"])
        fine_int = float(fine_data.sum() * fine["grid"]["dx_um"] * fine["grid"]["dy_um"])
        wide_int = float(wide_data.sum() * wide["grid"]["dx_um"] * wide["grid"]["dy_um"])
        # Same-pitch window comparison: the expanded grid must contain the v63 grid exactly in its center.
        x0 = int(round((bx[0]-wx[0]) / wide["grid"]["dx_um"]))
        y0 = int(round((by[0]-wy[0]) / wide["grid"]["dy_um"]))
        crop = wide_data[y0:y0+base_data.shape[0], x0:x0+base_data.shape[1]]
        if crop.shape != base_data.shape:
            raise RuntimeError(f"fiber {fiber}: expanded-window central crop does not match v63 grid")
        findings.append({
            "fiber": fiber, "selected_node": node, "v63_border_fraction": base["grid"]["border_sum_fraction"],
            "same_window_finer_sampling": {
                "v63_grid": [256, 256, 0.5], "v64_grid": [512, 512, 0.25],
                "integrated_intensity_v63": base_int, "integrated_intensity_v64": fine_int,
                "integrated_intensity_change_percent": 100*abs(base_int-fine_int)/abs(fine_int),
                "peak_v63": float(base_data.max()), "peak_v64": float(fine_data.max()),
                "peak_change_percent": 100*abs(base_data.max()-fine_data.max())/abs(fine_data.max()),
                "max_abs_common_grid_difference_over_fine_peak": float(np.max(np.abs(base_data-same))/max(fine_data.max(), 1e-300)),
                "fine_grid_border_fraction": fine["grid"]["border_fraction"],
            },
            "same_pitch_expanded_window": {
                "v63_grid": [256, 256, 0.5], "v64_grid": [512, 512, 0.5],
                "integrated_intensity_v63": base_int, "integrated_intensity_v64": wide_int,
                "captured_intensity_change_percent": 100*abs(base_int-wide_int)/abs(wide_int),
                "central_crop_max_abs_difference_over_wide_peak": float(np.max(np.abs(base_data-crop))/max(wide_data.max(), 1e-300)),
                "expanded_grid_border_fraction": wide["grid"]["border_fraction"],
            },
        })
    result = {
        "task_id": TASK, "report_id": REPORT, "version": CODE.name,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "source_manifest_checks": {"entries": len(checks), "matches": sum(q["matches"] for q in checks), "checks": checks},
        "method": "Read-only comparison of same five worst-edge source fields; no new optical run; raw Huygens intensity multiplied by grid area; no renormalization.",
        "fields": findings,
        "scope_limits": ["Five worst-edge fields only, not 185-field/full-core image-grid or window convergence.",
                         "Intensity-density interpolation/continuous detector pixel integration was not recalculated here.",
                         "No final LSF/FWHM or fullband qualification."],
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): sha(p) for p in (CODE/"audit_image_grid_window_pilot.py", CODE/"REPRODUCTION.md")},
    }
    dump(OUT / "image_grid_window_audit.json", result)
    files = [{"path": str(p.relative_to(ROOT)).replace("\\", "/"), "size_bytes": p.stat().st_size, "sha256": sha(p)}
             for p in sorted(q for q in OUT.rglob("*") if q.is_file() and q.name != "delivery_manifest.json")]
    dump(OUT / "delivery_manifest.json", {"task_id": TASK, "report_id": REPORT, "version": CODE.name,
                                           "files": files, "missing_files": [], "hash_mismatches": []})
    print(json.dumps({"status": "complete", "field_count": len(findings),
                      "max_same_window_integral_delta_pct": max(x["same_window_finer_sampling"]["integrated_intensity_change_percent"] for x in findings),
                      "max_window_expansion_captured_delta_pct": max(x["same_pitch_expanded_window"]["captured_intensity_change_percent"] for x in findings)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
