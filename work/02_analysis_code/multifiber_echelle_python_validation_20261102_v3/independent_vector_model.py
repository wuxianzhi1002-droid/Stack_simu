"""Independent vector-optics component model for the STACK_simu Echelle task.

This version intentionally stops at checked grating/prism ray directions.
It does not claim complete prescription tracing, core PSFs, or LSF qualification.
"""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import numpy as np

TASK_ID = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT_ID = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
ROOT = Path(__file__).resolve().parents[3]
CODE_DIR = Path(__file__).resolve().parent
OUT_DIR = ROOT / "work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v3"
INPUTS = {
    "v6_grating": ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v6/p0_native_grating_trace.json",
    "v9_prism": ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v9/p0_native_report.json",
    "v20_native": ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20/native_p1_seed_report.json",
    "v20_surfaces": ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20/surface_table.json",
    "v71_continuation": ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71/continuation.json",
}

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def unit(v):
    v = np.asarray(v, dtype=np.float64)
    n = np.linalg.norm(v)
    if not np.isfinite(n) or n == 0:
        raise ValueError("invalid zero/non-finite direction")
    return v / n

def angle_error(a, b) -> float:
    a, b = unit(a), unit(b)
    return float(math.atan2(np.linalg.norm(np.cross(a, b)), np.dot(a, b)))

def reflective_grating(direction_global, rotation_local_to_global, order: int,
                       wavelength_um: float, density_lines_per_um: float,
                       gradient_axis_local: int = 1):
    """Ideal plane reflective grating; local axes use surface-table convention.

    The grating changes only the tangential direction along `gradient_axis_local`.
    Efficiency, blaze, groove profile and polarization are not represented.
    """
    R = np.asarray(rotation_local_to_global, dtype=np.float64)
    dloc = unit(R.T @ unit(direction_global))
    t = dloc[:2].copy()
    t[gradient_axis_local] += order * wavelength_um * density_lines_per_um
    q = float(t @ t)
    if q >= 1.0:
        raise ValueError("non-propagating diffraction order")
    zsign = -math.copysign(1.0, dloc[2])
    return unit(R @ np.array([t[0], t[1], zsign * math.sqrt(1.0 - q)]))

def sellmeier1(material: dict, wavelength_um: float) -> float:
    lo, hi = material["valid_wavelength_um"]
    if not lo <= wavelength_um <= hi:
        raise ValueError("wavelength outside catalog validity; extrapolation forbidden")
    if int(material["formula"]) != 2:
        raise ValueError("only the validated Zemax Sellmeier-1 form is supported")
    c = material["coefficients"]
    x = wavelength_um * wavelength_um
    return math.sqrt(1.0 + sum(c[i] * x / (x - c[i + 1]) for i in (0, 2, 4)))

def refract(direction, normal, n_incident: float, n_transmitted: float):
    """Snell vector refraction matching the convention in frozen native helper."""
    d, n = unit(direction), unit(normal)
    if float(d @ n) < 0:
        n = -n
    tangent = (n_incident / n_transmitted) * (d - float(d @ n) * n)
    radicand = 1.0 - float(tangent @ tangent)
    if radicand < -1e-13:
        raise ValueError("total internal reflection")
    return unit(tangent + math.sqrt(max(0.0, radicand)) * n)

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def run():
    for p in INPUTS.values():
        if not p.is_file():
            raise FileNotFoundError(p)
    v6 = load_json(INPUTS["v6_grating"])
    v9 = load_json(INPUTS["v9_prism"])
    v20 = load_json(INPUTS["v20_native"])
    surfaces = load_json(INPUTS["v20_surfaces"])
    v71 = load_json(INPUTS["v71_continuation"])
    if v6["task_id"] != TASK_ID or v6["report_id"] != REPORT_ID:
        raise ValueError("v6 input task identity mismatch")
    if v9["task_id"] != TASK_ID or v9["report_id"] != REPORT_ID:
        raise ValueError("v9 input task identity mismatch")
    if v20["task_id"] != TASK_ID or v20["report_id"] != REPORT_ID:
        raise ValueError("v20 input task identity mismatch")

    # Independent re-computation against all six native grating cases.
    grating_rows = []
    for case in v6["cases"]:
        pred = reflective_grating(
            case["input_direction_global"], np.eye(3), case["order"],
            case["wavelength_um"], case["grating_density_lines_per_um"],
        )
        err = angle_error(pred, case["physical_output_direction_global"])
        grating_rows.append({"order": case["order"], "alpha_deg": case["alpha_deg"],
            "wavelength_um": case["wavelength_um"], "predicted_direction": pred.tolist(),
            "native_direction": case["physical_output_direction_global"],
            "angular_error_rad": err, "native_tolerance_rad": case["target_tolerance_rad"],
            "pass": err <= case["target_tolerance_rad"]})

    # Re-compute refractive index and entrance/exit refraction for the v9 prism.
    prism_rows = []
    prism_model = v9["prism"]["material"]
    surfaces_by_id = {int(s["surface"]): s for s in v9["prism"]["cases"][0]["surfaces"]}
    entry = surfaces_by_id[1]
    exit_surface = surfaces_by_id[3]
    n_entry = np.asarray(entry["rotation"], dtype=float)[:, 2]
    n_exit = np.asarray(exit_surface["rotation"], dtype=float)[:, 2]
    for case in v9["prism"]["cases"]:
        nmat = sellmeier1(prism_model, case["wavelength_um"])
        d = refract(case["input_direction"], n_entry, 1.0, nmat)
        pred = refract(d, n_exit, nmat, 1.0)
        err = angle_error(pred, case["native_output_from_endpoints"])
        prism_rows.append({"wavelength_um": case["wavelength_um"], "catalog_index": case["index_catalog"],
            "python_index": nmat, "predicted_direction": pred.tolist(),
            "native_direction": case["native_output_from_endpoints"],
            "angular_error_rad": err, "native_vector_error_rad": case["angle_error_rad"],
            "pass": bool(case["pass"] and err <= 1e-7)})

    # One wavelength/order, five channel-centre chief rays through the native
    # Echelle law and three prism pairs. Upstream incidence rays and surfaces
    # are frozen from v20; this is a component cross-check, not independent
    # source-to-detector geometric qualification.
    table = {s["name"]: s for s in surfaces}
    grat = table["Echelle_79lpm"]
    Rg = np.asarray(grat["R"], dtype=float)
    prism_bodies = v20["geometry"]["prism_bodies"]
    nmat = sellmeier1(v20["geometry"]["material"], 0.400)
    selected = next(c for c in v20["cases"] if c["wavelength_um"] == 0.400 and c["order"] == 56)
    core_rows = []
    for fiber_idx in range(5):
        p_c = np.asarray(selected["rays"]["C_spectrometer_OAP"][fiber_idx][3:6], dtype=float)
        p_g = np.asarray(selected["rays"]["Echelle_79lpm"][fiber_idx][3:6], dtype=float)
        p1e = np.asarray(selected["rays"]["P1_entry"][fiber_idx][3:6], dtype=float)
        incoming = unit(p_g - p_c)
        pred_g = reflective_grating(incoming, Rg, 56, 0.400, 0.079)
        observed_after_g = unit(p1e - p_g)
        gr_err = angle_error(pred_g, observed_after_g)
        d = observed_after_g
        previous = p1e
        prism_rows_one = []
        for prism_idx, body in enumerate(prism_bodies):
            entry_name, exit_name = f"P{prism_idx + 1}_entry", f"P{prism_idx + 1}_exit"
            p_entry = np.asarray(selected["rays"][entry_name][fiber_idx][3:6], dtype=float)
            p_exit = np.asarray(selected["rays"][exit_name][fiber_idx][3:6], dtype=float)
            if prism_idx < 2:
                next_name = f"P{prism_idx + 2}_entry"
            else:
                next_name = "Camera_OAP"
            p_next = np.asarray(selected["rays"][next_name][fiber_idx][3:6], dtype=float)
            normal_entry, normal_exit = [np.asarray(q, dtype=float) for q in body["normals"]]
            d_in = unit(p_entry - previous)
            d_inside = refract(d_in, normal_entry, 1.0, nmat)
            internal_err = angle_error(d_inside, unit(p_exit - p_entry))
            d_out = refract(unit(p_exit - p_entry), normal_exit, nmat, 1.0)
            external_err = angle_error(d_out, unit(p_next - p_exit))
            prism_rows_one.append({"prism": prism_idx + 1,
                "entry_direction_error_rad": internal_err,
                "exit_direction_error_rad": external_err})
            d = d_out
            previous = p_next
        max_prism_err = max(max(q["entry_direction_error_rad"], q["exit_direction_error_rad"]) for q in prism_rows_one)
        core_rows.append({"fiber": fiber_idx + 1, "wavelength_nm": 400, "order": 56,
            "grating_direction_error_rad": gr_err, "prism_interface_errors": prism_rows_one,
            "max_prism_direction_error_rad": max_prism_err,
            "pass": gr_err <= 1e-7 and max_prism_err <= 1e-7})

    finite_core = v71.get("fields", [])
    f1 = [r for r in finite_core if r.get("fiber") == 1]
    weights = [float(r["area_weight"]) for r in f1]
    core_sampling = {"fiber": 1, "source_node_count_in_v71": len(f1),
        "area_weight_sum": float(sum(weights)), "area_nodes_finite_and_unit_weight":
            bool(len(f1) == 181 and all(math.isfinite(w) and w > 0 for w in weights)
                 and abs(sum(weights) - 1.0) < 1e-12),
        "propagation_status": "not run: available finite-source NPZ stores source and final detector rows but not per-surface rays needed for independent full re-trace"}

    result = {
        "task_id": TASK_ID, "report_id": REPORT_ID,
        "phase": "independent Python vector model v1; component-level validation",
        "validation_level": "L2 component equations against saved native ray directions only",
        "scope": {"wavelength_nm": 400, "order": 56,
            "fiber_channel_center_rays": 5, "full_core_propagation": False,
            "fullband_scan": False, "psf_or_lsf": False},
        "input_sha256": {k: sha256(p) for k, p in INPUTS.items()},
        "v6_grating_cases": grating_rows, "v6_grating_all_pass": all(r["pass"] for r in grating_rows),
        "v9_prism_cases": prism_rows, "v9_prism_all_pass": all(r["pass"] for r in prism_rows),
        "v20_400nm_order56_five_channel_component_batch": core_rows,
        "v20_five_channel_batch_all_pass": all(r["pass"] for r in core_rows),
        "v71_single_fiber_core_sampling_audit": core_sampling,
        "limitations": [
            "The Echelle incidence directions are taken from the stored native v20 ray bundle; upstream relay tracing is not independently reproduced.",
            "The grating is ideal direction-only: no groove profile, blaze efficiency, polarization, coating or multi-order power ledger.",
            "Prism refraction is checked as plane-interface direction changes; finite prism body intersection, aperture clipping and Fresnel power are not re-traced.",
            "No complete 400 um core propagation, wavefront/PSF, pixel integral, FWHM, full-band coverage or detector qualification is performed."
        ],
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "python_vector_validation.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    manifest = {"task_id": TASK_ID, "report_id": REPORT_ID,
        "files": {"python_vector_validation.json": sha256(out),
                  "independent_vector_model.py": sha256(CODE_DIR / "independent_vector_model.py"),
                  "config.json": sha256(CODE_DIR / "config.json"),
                  "REPRODUCTION.md": sha256(CODE_DIR / "REPRODUCTION.md")}}
    (OUT_DIR / "delivery_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return result

if __name__ == "__main__":
    r = run()
    print(json.dumps({"task_id": r["task_id"], "v6_grating_all_pass": r["v6_grating_all_pass"],
        "v9_prism_all_pass": r["v9_prism_all_pass"], "v20_five_channel_batch_all_pass": r["v20_five_channel_batch_all_pass"],
        "max_v6_error_rad": max(q["angular_error_rad"] for q in r["v6_grating_cases"]),
        "max_v9_error_rad": max(q["angular_error_rad"] for q in r["v9_prism_cases"]),
        "max_v20_grating_error_rad": max(q["grating_direction_error_rad"] for q in r["v20_400nm_order56_five_channel_component_batch"]),
        "max_v20_prism_error_rad": max(q["max_prism_direction_error_rad"] for q in r["v20_400nm_order56_five_channel_component_batch"]),
        "core_propagated": r["scope"]["full_core_propagation"]}, ensure_ascii=False))
