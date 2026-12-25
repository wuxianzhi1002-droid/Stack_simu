"""Frozen inputs, band design, and radiometric Fisher calculations."""
from __future__ import annotations

import os
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"
sys.dont_write_bytecode = True

from audit_freeze import CODE, OUT, RESULTS, VERSIONS, read, write

sys.path[:0] = [str(CODE / VERSIONS[3]), str(CODE / VERSIONS[2]), str(CODE / VERSIONS[1])]

import numpy as np

from common_baseline_v4 import (
    ComplexCavityModel8P, Port1Radiometry, PARAM_COLS_8P, UNIT_TO_REPORT_8P, SCALE_8P,
    STRICT_LIMITS_8P, LOWER_8P, UPPER_8P, BOUNDARY_TOL_NM, Q_E,
    detector_circuit_params, get_v3_target_configs, load_frozen_bundle,
    responsivity_a_per_w, uv_si_qe,
)
from m1_8p_crlb_band_selection import build_per_channel_fisher, select_greedy_and_swap_8p
from m1_h1_eq99x_pareto import compute_complex_jacobians_8p

NEW = ("Vis400_8P_Dopt_K8", "Vis400_8P_Eopt_K8")
CONTROLS = ("Opt250_Dopt_K10", "FullUV_Eopt_K10")
REGIMES = {
    "equal_1s": ("equal_total_power", 1.0, 1.0),
    "equal_20s": ("equal_total_power", 20.0, 1.0),
    "eq99x_eta030_20s": ("filtered_eq99x", 20.0, 0.30),
}


def load_context():
    bundle = load_frozen_bundle()
    rad = Port1Radiometry("Diel_5050")
    np.testing.assert_array_equal(LOWER_8P[3:7], [20, 1, 30, 30])
    np.testing.assert_array_equal(UPPER_8P[3:7], [40, 20, 50, 50])
    np.testing.assert_array_equal(np.asarray(bundle["geometry"]["centers_nm"])[0], [0, 0])
    return bundle, rad


def fisher(rad, model, theta, jac_phys, regime, k):
    mode, wall, eta = REGIMES[regime]
    dt = wall / (4 * k)
    pa, pb, cross = rad.channel_powers_W(model.wave, budget_mode=mode, filter_bw_nm=0.05, eta_mono=eta)
    resp = responsivity_a_per_w(model.wave, uv_si_qe(model.wave))
    dc = resp * (pa * model.evaluate_dc(theta[:7]) + pb)
    ac = resp * np.abs(cross * model.evaluate_complex(theta, linewidth_fwhm_nm=0.05))
    circuit = detector_circuit_params("step", dt, 1.0, 24, float(1.15 * np.max(dc + ac)))
    if circuit["saturated"]:
        raise RuntimeError(circuit)
    var_e = np.maximum(dc, 0.0) * dt / Q_E + 10e-12 * dt / Q_E
    var_e += circuit["sigma_tia_e"]**2 + circuit["sigma_adc_quant_e"]**2
    var_r = (0.5 * var_e) / (np.abs(cross) * resp * dt / Q_E)**2
    var_obs = np.concatenate([var_r.T, var_r.T], axis=1)
    return build_per_channel_fisher(jac_phys, var_obs), var_obs, circuit


def metrics(config, family, w, geometry, theta, rad):
    model = ComplexCavityModel8P(w, geometry)
    jac = compute_complex_jacobians_8p(model, theta)
    j_scaled = jac["j_scaled"].reshape(-1, 8)
    sv = np.linalg.svd(j_scaled, compute_uv=False)
    out = []
    for tag, (_, wall, eta) in REGIMES.items():
        f_per, var_obs, circuit = fisher(rad, model, theta, jac["j_phys"], tag, len(w))
        f = f_per.sum(axis=0)
        cov = np.linalg.inv(f)
        sigma = np.sqrt(np.diag(cov))
        tol_f = STRICT_LIMITS_8P[:, None] * f * STRICT_LIMITS_8P[None, :]
        weighted = jac["j_scaled"] / np.sqrt(var_obs)[..., None]
        out.append({
            "config": config, "selection": family, "wavelengths_nm": w.tolist(), "K": len(w),
            "regime": tag, "t_total_s": wall, "eta": eta, "rf_ohm": circuit["rf_ohm"],
            "jacobian_step_halving": jac["max_rel_diff"], "scaled_condition": float(sv[0] / sv[-1]),
            "weighted_scaled_condition": float(np.linalg.cond(weighted.reshape(-1, 8))),
            "rank": int(np.linalg.matrix_rank(j_scaled)), "singular_values": sv.tolist(),
            "tol_fisher_min_eigenvalue": float(np.linalg.eigvalsh(tol_f)[0]),
            "tol_fisher_logdet": float(np.linalg.slogdet(tol_f)[1]),
            "sigma_1": dict(zip(PARAM_COLS_8P, sigma.tolist())),
            "covariance": cov.tolist(), "correlation": (cov / np.outer(sigma, sigma)).tolist(),
        })
    return out


def run_design():
    bundle, rad = load_context()
    geometry = bundle["geometry"]
    theta = np.r_[bundle["theta_opt"], 0.0]
    wave = np.arange(400.0, 601.0)
    model = ComplexCavityModel8P(wave, geometry)
    jac = compute_complex_jacobians_8p(model, theta)
    all_designs, selections, rows = {}, {}, []
    for tag in REGIMES:
        f_per, _, _ = fisher(rad, model, theta, jac["j_phys"], tag, 8)
        selections[tag] = {}
        for cfg, criterion in zip(NEW, ("d_opt", "e_opt")):
            idx = select_greedy_and_swap_8p(np.arange(len(wave)), f_per, 8, criterion)
            w = wave[idx]
            selections[tag][cfg] = w.tolist()
            rows.extend(metrics(cfg, tag, w, geometry, theta, rad))
    target_configs = get_v3_target_configs()
    for cfg in CONTROLS:
        w = np.asarray(target_configs[cfg], dtype=float)
        all_designs[cfg] = w.tolist()
        rows.extend(metrics(cfg, "frozen_k10", w, geometry, theta, rad))
    all_designs.update(selections["equal_20s"])
    result = {
        "parameter_order": list(PARAM_COLS_8P), "theta_opt_um_deg_nm": theta.tolist(),
        "scale": SCALE_8P.tolist(), "fisher_tolerances_report_units": STRICT_LIMITS_8P.tolist(),
        "step_scaled": 1e-4, "jacobian_step_halving": jac["max_rel_diff"],
        "wave_grid_nm": wave.tolist(), "downstream_selection": "equal_20s",
        "selection_by_budget_nm": selections, "downstream_wavelengths_nm": all_designs,
        "metrics": rows,
    }
    write(OUT / "m1_design.json", result)
    print(f"M1: step halving={jac['max_rel_diff']:.4g}  downstream={all_designs}", flush=True)


if __name__ == "__main__":
    run_design()

