#!/usr/bin/env python3
"""Audit same-key p201/p601 nested pixel maps; diagnostic only, not LSF acceptance."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import numpy as np

ROOT = Path("work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7")
P201 = ROOT / "v57_numba_fullcore_p201_nr64_np128_v1_f5_365p5nm_m61"
P601 = ROOT / "v57_numba_fullcore_p601_v4_f5_365p5nm_m61"
OUT = ROOT / "v57_p201_p601_nested_roi_audit_v1"
COMMON_INPUT_KEYS = ("source_table", "wavefront_model", "zmx", "numba_kernel_runner")

def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()

def load_node(directory: Path, node: int):
    npz_path = directory / f"node_{node:02d}.npz"
    meta_path = directory / f"node_{node:02d}.json"
    if not npz_path.is_file() or not meta_path.is_file():
        raise FileNotFoundError(f"required completed node missing: {npz_path} or {meta_path}")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    actual_npz_sha = sha(npz_path)
    if meta.get("npz_sha256", "").upper() != actual_npz_sha:
        raise ValueError(f"NPZ hash mismatch: {npz_path}")
    arr = np.load(npz_path, allow_pickle=False)
    image = arr["pixel_map"]
    ix, iy = arr["pixel_x_index"], arr["pixel_y_index"]
    if image.ndim != 2 or image.shape != (len(iy), len(ix)):
        raise ValueError(f"pixel map/index shape mismatch: {npz_path}")
    if not np.isfinite(image).all() or (image < 0).any():
        raise ValueError(f"invalid intensity array: {npz_path}")
    return npz_path, meta_path, meta, image, ix, iy, actual_npz_sha

def main():
    p201 = load_node(P201, 1)
    p601 = load_node(P601, 1)
    _, m201p, meta201, im201, x201, y201, sha201 = p201
    _, m601p, meta601, im601, x601, y601, sha601 = p601
    if meta201.get("node") != meta601.get("node") or meta201.get("source_xy_mm") != meta601.get("source_xy_mm"):
        raise ValueError("source node mismatch")
    if im201.shape != (201, 201) or im601.shape != (601, 601):
        raise ValueError("unexpected ROI dimensions")
    if not np.all(np.diff(x201) > 0) or not np.all(np.diff(y201) > 0):
        raise ValueError("pixel indices must be strictly increasing")
    xlookup = {int(v): i for i, v in enumerate(x601)}
    ylookup = {int(v): i for i, v in enumerate(y601)}
    if not set(map(int, x201)).issubset(xlookup) or not set(map(int, y201)).issubset(ylookup):
        raise ValueError("p201 pixels are not a subset of p601 pixels")
    sx = np.array([xlookup[int(v)] for v in x201], dtype=int)
    sy = np.array([ylookup[int(v)] for v in y201], dtype=int)
    sub = im601[np.ix_(sy, sx)]
    delta = np.abs(im201 - sub)
    scale = float(np.max(np.abs(im201)))
    total201 = float(np.sum(im201, dtype=np.float64))
    total601 = float(np.sum(im601, dtype=np.float64))
    shared = {k: meta201.get("input_sha256", {}).get(k) == meta601.get("input_sha256", {}).get(k)
              for k in COMMON_INPUT_KEYS}
    result = {
      "status": "SAME_KEY_NESTED_ROI_DIAGNOSTIC_ONLY_NOT_ACCEPTANCE",
      "identity": {"fiber": 5, "wavelength_nm": 365.5, "order": 61, "source_node": meta201.get("node"),
                   "source_xy_mm": meta201.get("source_xy_mm")},
      "inputs": {
        "p201_npz": {"path": str(p201[0]).replace('\\','/'), "sha256": sha201},
        "p201_metadata": {"path": str(m201p).replace('\\','/'), "sha256": sha(m201p)},
        "p601_npz": {"path": str(p601[0]).replace('\\','/'), "sha256": sha601},
        "p601_metadata": {"path": str(m601p).replace('\\','/'), "sha256": sha(m601p)},
        "shared_physical_input_hash_matches": shared,
        "p201_p601_orchestrator_hashes_equal": meta201.get("input_sha256", {}).get("fullcore_orchestrator") == meta601.get("input_sha256", {}).get("fullcore_orchestrator")
      },
      "comparison": {
        "p201_shape": list(im201.shape), "p601_shape": list(im601.shape),
        "p201_pixel_x_index_minmax": [int(x201.min()), int(x201.max())],
        "p201_pixel_y_index_minmax": [int(y201.min()), int(y201.max())],
        "common_pixel_count": int(im201.size),
        "max_abs_difference": float(delta.max()),
        "max_relative_difference_to_p201_peak": float(delta.max()/scale) if scale else None,
        "bitwise_equal": bool(np.array_equal(im201, sub)),
        "p201_map_sum": total201, "p601_map_sum": total601,
        "p201_sum_over_p601_full_map_sum": total201/total601 if total601 else None,
        "p601_common_subarray_sum": float(sub.sum(dtype=np.float64)),
        "common_subarray_sum_over_p601_full_map_sum": float(sub.sum(dtype=np.float64))/total601 if total601 else None,
        "p201_roi_edge_fraction": float(meta201["roi_edge_fraction"]),
        "p601_roi_edge_fraction": float(meta601["roi_edge_fraction"]),
        "p601_total_power_outside_p201_subarray_fraction": 1.0-total201/total601 if total601 else None
      },
      "scope_limit": "Single source node only. This verifies nested ROI pixel-map identity and truncation of p201 relative to p601; it does not establish full-core convergence, a frozen W90, or instrument FWHM. p601 remains a finite ROI with nonzero edge energy."
    }
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "result.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps({"output": str(out).replace('\\','/'), "output_sha256": sha(out),
                      "bitwise_equal": result["comparison"]["bitwise_equal"],
                      "p201_over_p601": result["comparison"]["p201_sum_over_p601_full_map_sum"],
                      "edge_fractions": [result["comparison"]["p201_roi_edge_fraction"], result["comparison"]["p601_roi_edge_fraction"]]}, indent=2))

if __name__ == "__main__":
    main()
