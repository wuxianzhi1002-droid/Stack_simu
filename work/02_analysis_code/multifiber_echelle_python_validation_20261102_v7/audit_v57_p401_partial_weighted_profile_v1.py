#!/usr/bin/env python3
"""Audit a stable partial/full checkpoint for the v57 p401 anchor profile."""
import argparse
import hashlib
import json
import math
import time
from pathlib import Path
import numpy as np


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def crossings(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    peak = int(np.argmax(y))
    half = float(y[peak] / 2.0)
    left = next((i for i in range(peak - 1, -1, -1) if y[i] < half <= y[i + 1]), None)
    right = next((i for i in range(peak, len(y) - 1) if y[i] >= half > y[i + 1]), None)
    xl = None if left is None else float(x[left] + (half - y[left]) * (x[left + 1] - x[left]) / (y[left + 1] - y[left]))
    xr = None if right is None else float(x[right] + (half - y[right]) * (x[right + 1] - x[right]) / (y[right + 1] - y[right]))
    return {"peak_x_um": float(x[peak]), "half_max": half, "left_um": xl, "right_um": xr,
            "fwhm_um": None if xl is None or xr is None or xr <= xl else xr - xl,
            "invalid_reason": "missing_or_reversed_half_crossing" if xl is None or xr is None or xr <= xl else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    cp = args.checkpoint.resolve()
    before = cp.stat()
    cp_bytes = cp.read_bytes()
    cp_hash = hashlib.sha256(cp_bytes).hexdigest().upper()
    doc = json.loads(cp_bytes.decode("utf-8"))
    after = cp.stat()
    stable = (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns) and len(cp_bytes) == after.st_size
    if not stable:
        raise SystemExit("checkpoint changed during read; no result written")
    meta = doc["metadata"]
    nodes = doc["node_results"]
    completed = sorted(int(n) for n in doc["completed_nodes"])
    if completed != sorted(int(r["node"]) for r in nodes):
        raise SystemExit("checkpoint node list and node_results disagree")
    if len(completed) != len(set(completed)):
        raise SystemExit("duplicate core node in checkpoint")
    result_rows = []
    profile_x = None
    aggregate = None
    sum_weight = 0.0
    edge_weight = 0.0
    npz_hashes = {}
    for row in nodes:
        node = int(row["node"])
        npz = cp.parent / f"node_{node:02d}.npz"
        s0 = npz.stat()
        digest = sha256(npz)
        with np.load(npz, allow_pickle=False) as z:
            p = z["profile"].astype(np.float64, copy=False)
            x = z["profile_x_um"].astype(np.float64, copy=False)
            weight = float(z["area_weight"])
        s1 = npz.stat()
        if (s0.st_size, s0.st_mtime_ns) != (s1.st_size, s1.st_mtime_ns):
            raise SystemExit(f"node NPZ changed during read: {npz.name}")
        if not np.array_equal(p, np.asarray(row["profile"], dtype=np.float64)):
            raise SystemExit(f"NPZ/checkpoint profile mismatch: {npz.name}")
        if not math.isclose(weight, float(row["area_weight"]), rel_tol=0, abs_tol=1e-15):
            raise SystemExit(f"NPZ/checkpoint weight mismatch: {npz.name}")
        if profile_x is None:
            profile_x = x
            aggregate = np.zeros_like(p)
        elif not np.array_equal(profile_x, x) or aggregate.shape != p.shape:
            raise SystemExit(f"profile grid mismatch: {npz.name}")
        aggregate += weight * p
        sum_weight += weight
        edge_weight += weight * float(row["roi_edge_fraction"])
        fwhm = row["fwhm_projection_um"].get("fwhm_um")
        result_rows.append({"node": node, "area_weight": weight, "fwhm_projection_um": fwhm,
                            "roi_edge_fraction": float(row["roi_edge_fraction"]),
                            "opd_holdout_p95_nm": row.get("fit_diagnostics", {}).get("opd_holdout_p95_nm"),
                            "npz_sha256": digest})
        npz_hashes[npz.name] = digest
    if sum_weight <= 0:
        raise SystemExit("no positive source weights")
    aggregate /= sum_weight
    fwhm = crossings(profile_x, aggregate)
    scale = float(meta["dispersion_um_per_nm"])
    if fwhm["fwhm_um"] is not None:
        fwhm["fwhm_nm"] = fwhm["fwhm_um"] / scale
        fwhm["target_0p020nm_spatial_width_um"] = 0.020 * scale
    weights_all = float(sum(float(r["area_weight"]) for r in doc["node_results"]))
    output = {
        "identity": "v57 f5/365.5nm/m61 p401 area-weighted profile audit from stable checkpoint snapshot",
        "snapshot_stable_at_read": stable,
        "checkpoint": str(cp), "checkpoint_sha256": cp_hash,
        "checkpoint_size_bytes": len(cp_bytes), "checkpoint_mtime_ns": after.st_mtime_ns,
        "input_sha256": meta.get("input_sha256"), "runner_metadata": {k: meta.get(k) for k in
            ("fiber", "wavelength_nm", "order", "core_nodes_source", "core_nodes_total", "pixel_pitch_um", "pixel_area_um2", "requested_roi_pixel_shape", "fixed_roi_pixel_shape", "subpixel_gauss_order", "dispersion_um_per_nm", "fixed_operator", "pupil_model")},
        "completed_core_nodes": completed, "n_completed": len(completed), "total_core_nodes": int(meta["core_nodes_total"]),
        "completed_source_area_weight_sum": sum_weight, "uncomputed_source_area_weight_fraction": max(0.0, 1.0 - sum_weight),
        "area_weighted_roi_edge_fraction": edge_weight / sum_weight,
        "area_weighted_fwhm_projection": fwhm,
        "individual_node_fwhm_um": [r["fwhm_projection_um"] for r in result_rows],
        "individual_node_fwhm_min_um": min((r["fwhm_projection_um"] for r in result_rows if r["fwhm_projection_um"] is not None), default=None),
        "individual_node_fwhm_max_um": max((r["fwhm_projection_um"] for r in result_rows if r["fwhm_projection_um"] is not None), default=None),
        "individual_node_roi_edge_fraction_min_max": [min(r["roi_edge_fraction"] for r in result_rows), max(r["roi_edge_fraction"] for r in result_rows)],
        "nodes": result_rows, "npz_sha256": npz_hashes,
        "limitations": ["Partial core if n_completed < total_core_nodes; missing source weights are not imputed.",
            "Candidate square-ROI projection operator; not frozen full-detector extraction.",
            "Single wavelength/order/fiber; not full-band or adaptive convergence evidence.",
            "No bound for pupil quadrature, source quadrature, spatial sampling, or response outside the ROI.",
            "BODIES={} and no physical order efficiency/coating/polarization weighting."],
        "status": "DIAGNOSTIC_ONLY_NOT_ACCEPTANCE"
    }
    out = args.output.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    tmp.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out)
    print(json.dumps({"output": str(out), "sha256": sha256(out), "n_completed": len(completed),
        "total": int(meta["core_nodes_total"]), "fwhm_um": fwhm["fwhm_um"], "fwhm_nm": fwhm.get("fwhm_nm"),
        "edge_fraction": edge_weight / sum_weight, "source_weight": sum_weight}, ensure_ascii=False))


if __name__ == "__main__":
    main()
