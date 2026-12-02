"""Audit saved 37- and 91-node full-core Zemax Huygens results.

This is a read-only analysis of frozen v63/v68 outputs. It does not connect to
OpticStudio, rerun optics, or modify either source result directory.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
OUT = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v70"
V63 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v63"
V68 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v68"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
PIXEL_UM = 9.0


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_manifest(folder: Path) -> dict:
    path = folder / "delivery_manifest.json"
    manifest = load_json(path)
    errors = []
    for item in manifest.get("files", []):
        target = (ROOT / item["path"].replace("\\", "/")).resolve()
        try:
            target.relative_to(ROOT.resolve())
        except ValueError:
            errors.append({"path": item["path"], "issue": "manifest path escapes repository root"})
            continue
        if not target.is_file():
            errors.append({"path": item["path"], "issue": "missing"})
            continue
        if target.stat().st_size != item.get("size_bytes"):
            errors.append({"path": item["path"], "issue": "size mismatch"})
        digest = sha(target)
        if digest != item.get("sha256"):
            errors.append({"path": item["path"], "issue": "SHA256 mismatch", "actual": digest})
    return {
        "manifest_path": rel(path),
        "manifest_sha256": sha(path),
        "listed_files": len(manifest.get("files", [])),
        "declared_missing_files": manifest.get("missing_files", []),
        "declared_hash_mismatches": manifest.get("hash_mismatches", []),
        "actual_errors": errors,
        "pass": not errors and not manifest.get("missing_files") and not manifest.get("hash_mismatches"),
    }


def verify_report(report: dict, nodes: int, version: str) -> None:
    if report.get("task_id") != TASK or report.get("report_id") != REPORT:
        raise ValueError(f"{version}: task/report identity mismatch")
    if report.get("errors"):
        raise ValueError(f"{version}: source report contains recorded errors")
    if len(report.get("fields", [])) != 5 * nodes:
        raise ValueError(f"{version}: expected {5 * nodes} field records")
    expected = report.get("source_sha256", {})
    for relpath, digest in expected.items():
        source = (ROOT / relpath.replace("\\", "/")).resolve()
        if not source.is_file() or sha(source) != digest:
            raise ValueError(f"{version}: source hash does not match {relpath}")


def load_pixel(folder: Path, fiber: int) -> dict:
    path = folder / f"pixel_integrated_fiber{fiber}_400nm_order56.npz"
    with np.load(path, allow_pickle=False) as z:
        arr = {k: np.asarray(z[k]) for k in z.files}
    required = {"pixel_power", "pixel_ix", "pixel_iy", "detector_pixel_center_x_um", "detector_pixel_center_y_um"}
    if set(arr) != required:
        raise ValueError(f"unexpected NPZ schema at {rel(path)}: {sorted(arr)}")
    p = np.asarray(arr["pixel_power"], dtype=np.float64)
    ix = np.asarray(arr["pixel_ix"], dtype=np.int64)
    iy = np.asarray(arr["pixel_iy"], dtype=np.int64)
    x = np.asarray(arr["detector_pixel_center_x_um"], dtype=np.float64)
    y = np.asarray(arr["detector_pixel_center_y_um"], dtype=np.float64)
    if p.shape != (iy.size, ix.size) or x.size != ix.size or y.size != iy.size:
        raise ValueError(f"pixel axes and data shape disagree at {rel(path)}")
    if not all(np.all(np.isfinite(q)) for q in (p, x, y)) or np.any(p < 0):
        raise ValueError(f"nonfinite or negative pixel data at {rel(path)}")
    if not np.all(np.diff(ix) == 1) or not np.all(np.diff(iy) == 1):
        raise ValueError(f"pixel lattice is not contiguous at {rel(path)}")
    expected_x = -36864.0 + (ix + 0.5) * PIXEL_UM
    expected_y = -36864.0 + (iy + 0.5) * PIXEL_UM
    if not np.allclose(x, expected_x, rtol=0, atol=1e-9) or not np.allclose(y, expected_y, rtol=0, atol=1e-9):
        raise ValueError(f"detector pixel centers do not match the fixed 8192x8192, 9 um lattice at {rel(path)}")
    return {"path": rel(path), "power": p, "ix": ix, "iy": iy, "x": x, "y": y}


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


def project_lsf(data: dict, vector_um_nm: np.ndarray, center_um: np.ndarray):
    px, py = data["x"], data["y"]
    power = data["power"]
    v = np.asarray(vector_um_nm, dtype=np.float64)
    vhat = v / np.linalg.norm(v)
    xx, yy = np.meshgrid(px, py)
    coord = (xx - center_um[0]) * vhat[0] + (yy - center_um[1]) * vhat[1]
    bins = np.floor((coord + PIXEL_UM / 2) / PIXEL_UM).astype(np.int64)
    ids = np.arange(int(bins.min()), int(bins.max()) + 1)
    profile = np.asarray([power[bins == b].sum() for b in ids], dtype=np.float64)
    return fwhm_from_profile(ids * PIXEL_UM, profile), ids, profile


def compare_maps(a: dict, b: dict, vector_um_nm: np.ndarray, center_um: np.ndarray) -> dict:
    xix = np.arange(min(a["ix"][0], b["ix"][0]), max(a["ix"][-1], b["ix"][-1]) + 1)
    yiy = np.arange(min(a["iy"][0], b["iy"][0]), max(a["iy"][-1], b["iy"][-1]) + 1)
    aa = np.zeros((yiy.size, xix.size), dtype=np.float64)
    bb = np.zeros_like(aa)
    ax = int(a["ix"][0] - xix[0]); ay = int(a["iy"][0] - yiy[0])
    bx = int(b["ix"][0] - xix[0]); by = int(b["iy"][0] - yiy[0])
    aa[ay:ay+a["power"].shape[0], ax:ax+a["power"].shape[1]] = a["power"]
    bb[by:by+b["power"].shape[0], bx:bx+b["power"].shape[1]] = b["power"]
    delta = bb - aa
    suma = float(aa.sum()); sumb = float(bb.sum())
    cx = -36864.0 + (xix + 0.5) * PIXEL_UM
    cy = -36864.0 + (yiy + 0.5) * PIXEL_UM
    xx, yy = np.meshgrid(cx, cy)
    cxa = float((aa * xx).sum() / suma); cya = float((aa * yy).sum() / suma)
    cxb = float((bb * xx).sum() / sumb); cyb = float((bb * yy).sum() / sumb)
    wa, _, _ = project_lsf(a, vector_um_nm, center_um)
    wb, _, _ = project_lsf(b, vector_um_nm, center_um)
    return {
        "v63_shape_yx": list(a["power"].shape), "v68_shape_yx": list(b["power"].shape),
        "common_detector_lattice_match": bool(np.array_equal(a["ix"], b["ix"]) and np.array_equal(a["iy"], b["iy"])),
        "v63_raw_power_sum": suma, "v68_raw_power_sum": sumb,
        "raw_power_change_percent": (sumb / suma - 1.0) * 100.0,
        "relative_L1_pixel_map_change": float(np.abs(delta).sum() / np.abs(aa).sum()),
        "relative_L2_pixel_map_change": float(np.linalg.norm(delta.ravel()) / np.linalg.norm(aa.ravel())),
        "max_abs_pixel_power_change": float(np.max(np.abs(delta))),
        "v63_centroid_x_um": cxa, "v63_centroid_y_um": cya,
        "v68_centroid_x_um": cxb, "v68_centroid_y_um": cyb,
        "centroid_shift_um": float(np.hypot(cxb-cxa, cyb-cya)),
        "v63_projected_fwhm_um": wa, "v68_projected_fwhm_um": wb,
        "fwhm_change_um": None if wa is None or wb is None else float(wb-wa),
        "fwhm_change_nm": None if wa is None or wb is None else float((wb-wa)/np.linalg.norm(vector_um_nm)),
        "relative_fwhm_change_percent": None if wa is None or wb is None else float((wb/wa-1.0)*100.0),
    }


def main() -> int:
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserving prior v69 audit; refusing overwrite: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    r60 = load_json(V63 / "full_core_huygens_400nm.json")
    r68 = load_json(V68 / "full_core_huygens_400nm.json")
    verify_report(r60, 37, "v63")
    verify_report(r68, 91, "v68")
    m60 = check_manifest(V63)
    m68 = check_manifest(V68)
    if not m60["pass"] or not m68["pass"]:
        raise RuntimeError("one or both source delivery manifests failed current SHA/size audit")

    settings60 = r60["settings"]
    settings68 = r68["settings"]
    common = ["wavelength_nm", "order", "fibers", "pupil_sample", "image_sample", "image_delta_um", "normalize", "use_centroid", "pixel_um", "subpixel_um"]
    changed = {k: {"v63": settings60.get(k), "v68": settings68.get(k)} for k in common if settings60.get(k) != settings68.get(k)}
    shared_keys = set(settings60) & set(settings68)
    unexpected_shared_differences = {k: {"v63": settings60[k], "v68": settings68[k]}
                                     for k in shared_keys
                                     if k != "source_nodes_per_fiber" and settings60[k] != settings68[k]}
    if unexpected_shared_differences:
        raise ValueError(f"unexpected shared settings differ: {unexpected_shared_differences}")
    if changed:
        raise ValueError(f"unexpected non-source settings changed: {changed}")
    if settings60.get("wavelength_nm") != 400 or settings68.get("wavelength_nm") != 400 or settings60.get("order") != 56 or settings68.get("order") != 56:
        raise ValueError("comparison is not at the expected 400 nm/order 56")

    groups = []
    node_summary = []
    field_data = {}
    for version, report, n in (("v63", r60, 37), ("v68", r68, 91)):
        by_fiber = {i: [q for q in report["fields"] if q["fiber"] == i] for i in range(1, 6)}
        for fiber, fields in by_fiber.items():
            if len(fields) != n or len({q["node"] for q in fields}) != n:
                raise ValueError(f"{version} fiber {fiber}: wrong node count or duplicate node")
            weight_sum = float(sum(q["area_weight"] for q in fields))
            if not np.isclose(weight_sum, 1.0, rtol=0, atol=1e-12):
                raise ValueError(f"{version} fiber {fiber}: area weights sum to {weight_sum}")
            for q in fields:
                grid = q["grid"]
                p = (ROOT / q["npz"].replace("\\", "/")).resolve()
                if not p.is_file():
                    raise FileNotFoundError(p)
                with np.load(p, allow_pickle=False) as z:
                    intensity = np.asarray(z["intensity_yx"], dtype=np.float64)
                    x = np.asarray(z["x_local_um"], dtype=np.float64)
                    y = np.asarray(z["y_local_um"], dtype=np.float64)
                if intensity.shape != tuple(grid["shape_yx"]) or x.size != intensity.shape[1] or y.size != intensity.shape[0]:
                    raise ValueError(f"{version} field shape mismatch: {q['npz']}")
                if not (np.all(np.isfinite(intensity)) and np.all(np.isfinite(x)) and np.all(np.isfinite(y))) or np.any(intensity < 0):
                    raise ValueError(f"{version} nonfinite/negative Huygens array: {q['npz']}")
                if not np.all(np.diff(x) > 0) or not np.all(np.diff(y) > 0):
                    raise ValueError(f"{version} local axes are not strictly increasing: {q['npz']}")
                center_delta = float(np.max(np.abs(np.asarray(q["huygens_text_center_mm"]) - np.asarray(q["chief_detector_local_mm"][:2])))*1000.0)
                if center_delta > 0.001:
                    raise ValueError(f"{version} chief/Text center mismatch > 0.001 um: {q['npz']}")
                field_data[(version, fiber, q["node"])] = q
            node_summary.append({"version": version, "fiber": fiber, "node_count": n, "area_weight_sum": weight_sum})

    s60 = {i: [q for q in r60["fields"] if q["fiber"] == i] for i in range(1, 6)}
    s68 = {i: [q for q in r68["fields"] if q["fiber"] == i] for i in range(1, 6)}
    center_fwhm60 = {q["fiber"]: q for q in r60["dispersion_and_preliminary_lsf"]["fibers"]}
    center_fwhm68 = {q["fiber"]: q for q in r68["dispersion_and_preliminary_lsf"]["fibers"]}
    comparisons = []
    for fiber in range(1, 6):
        a = load_pixel(V63, fiber); b = load_pixel(V68, fiber)
        d60 = center_fwhm60[fiber]
        vec = np.asarray(d60["dispersion_vector_um_per_nm"], dtype=np.float64)
        pm = np.asarray(d60["lambda_minus_detector_local_mm"], dtype=np.float64)
        pp = np.asarray(d60["lambda_plus_detector_local_mm"], dtype=np.float64)
        center = (pm + pp) * 500.0
        comparison = compare_maps(a, b, vec, center)
        comparison["fiber"] = fiber
        comparison["source_node_count_v63"] = len(s60[fiber])
        comparison["source_node_count_v68"] = len(s68[fiber])
        comparison["source_node_sets_nested"] = False
        comparison["stored_v63_fwhm_nm"] = d60.get("pixel_integrated_projected_lsf_fwhm_nm")
        comparison["stored_v68_fwhm_nm"] = center_fwhm68[fiber].get("fwhm_nm")
        comparison["stored_v68_dispersion_um_per_nm"] = center_fwhm68[fiber].get("dispersion_um_per_nm")
        comparison["v63_fwhm_recalculated_nm"] = None if comparison["v63_projected_fwhm_um"] is None else comparison["v63_projected_fwhm_um"] / float(d60["dispersion_magnitude_um_per_nm"])
        comparison["v68_fwhm_recalculated_nm"] = None if comparison["v68_projected_fwhm_um"] is None else comparison["v68_projected_fwhm_um"] / float(d60["dispersion_magnitude_um_per_nm"])
        comparisons.append(comparison)

    rows = comparisons
    csv_path = OUT / "fiber_37_vs_91_comparison.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader(); writer.writerows(rows)

    input_paths = [V63 / "full_core_huygens_400nm.json", V68 / "full_core_huygens_400nm.json", V63 / "delivery_manifest.json", V68 / "delivery_manifest.json"]
    input_sha = {rel(p): sha(p) for p in input_paths}
    report = {
        "task_id": TASK, "report_id": REPORT, "phase": "P2 read-only audit of 37-vs-91 source-node setting comparison",
        "status": "audit passed; finite source-quadrature setting sensitivity quantified with matched 256x256 pupil; strict source-integral convergence not established by this nonnested pair",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "400 nm, order 56, five full 400 um cores; compares saved v63 (37 nodes/fiber, 256x256 pupil) and v68 (91 nodes/fiber, 256x256 pupil) native Huygens plus fixed-pixel maps; no OpticStudio run",
        "input_sha256": input_sha,
        "settings_differences": changed,
        "unexpected_shared_settings_differences": unexpected_shared_differences,
        "intended_setting_change": {"source_nodes_per_fiber": {"v63": 37, "v68": 91}},
        "node_counts_and_weights": node_summary,
        "source_node_sets_nested": False,
        "manifest_audits": {"v63": m60, "v68": m68},
        "comparison_method": {
            "pixel_maps": "fixed detector integer pixel lattice; no normalization; compare per-pixel power arrays and raw integrated sums",
            "lsf": "reproject pixel-integrated maps along v63 saved fixed-order 0.005 nm central dispersion vector; 9 um bins; linear half-height crossing; matched optical settings",
            "limitations": ["37- and 91-node disk rules are not nested; differences combine node-count and node-relocation effects", "single wavelength/order only", "preliminary projected LSF, not fullband extracted instrument-width qualification", "image-window/interpolation/subpixel convergence remains a separate requirement"]
        },
        "fibers": comparisons,
        "interpretation": "Report setting-to-setting differences as finite source-integration sensitivity, not as a mathematically nested convergence proof or 200-600 nm qualification.",
        "source_sha256": {rel(CODE / "audit_source_quadrature_37_vs_91.py"): sha(CODE / "audit_source_quadrature_37_vs_91.py"), rel(CODE / "REPRODUCTION.md"): sha(CODE / "REPRODUCTION.md")},
        "outputs": [rel(csv_path)],
    }
    report_path = OUT / "source_quadrature_37_vs_91_audit.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    files = []
    for p in sorted(q for q in OUT.rglob("*") if q.is_file() and q.name != "delivery_manifest.json"):
        files.append({"path": rel(p), "size_bytes": p.stat().st_size, "sha256": sha(p)})
    manifest = {"task_id": TASK, "report_id": REPORT, "version": CODE.name, "files": files, "missing_files": [], "hash_mismatches": []}
    (OUT / "delivery_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "fibers": comparisons, "manifest_v63_pass": m60["pass"], "manifest_v68_pass": m68["pass"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
