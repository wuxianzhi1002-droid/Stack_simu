"""Module M1: Optimal discrete wavelength selection and Fisher/CRLB comparison vs full-band 53,334-bin FTS."""
from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from common_baseline import (
    CODE_DIR,
    OUT_DIR,
    PARAM_COLS,
    Q_E,
    SCALE,
    STAGE2_WORKPOINT_V3_CSV,
    STRICT_LIMITS,
    UNIT_TO_REPORT,
    ComplexCavityModel,
    Port1Radiometry,
    atomic_json,
    detector_circuit_params,
    load_frozen_bundle,
    responsivity_a_per_w,
    snapshot_frozen_inputs,
    uv_si_qe,
)
from physics_chain import PointModel, compute_jacobian, compute_radiometric_arrays  # noqa: E402
from stage1_random_covariance import build_orthonormal_poly_basis, evaluate_detector_scenario  # noqa: E402


def compute_complex_jacobians(model: ComplexCavityModel, theta_opt: np.ndarray, step: float = 1e-4) -> dict:
    """
    Compute 7-parameter central-difference Jacobian of (Re(r_c), Im(r_c)) at each wavelength k.
    Performs L2 step-halving self-check (max relative column norm difference < 1e-6).
    """
    x0 = np.asarray(theta_opt, dtype=float) / SCALE
    n_w = len(model.wave)
    n_p = len(x0)

    def eval_vec(x_scaled: np.ndarray) -> np.ndarray:
        rc = model.evaluate_complex(x_scaled * SCALE)  # (5, W)
        # shape -> (W, 10): [Re(r_0..4), Im(r_0..4)] at each wavelength
        return np.concatenate([rc.real.T, rc.imag.T], axis=1)

    def build_j(h: float) -> np.ndarray:
        j_all = np.empty((n_w, 10, n_p), dtype=float)
        for p in range(n_p):
            d = np.zeros(n_p)
            d[p] = h
            jp = eval_vec(x0 + d)
            jm = eval_vec(x0 - d)
            j_all[:, :, p] = (jp - jm) / (2.0 * h)
        return j_all

    j_scaled = build_j(step)
    j_half = build_j(0.5 * step)

    # Global column norm across all wavelengths
    flat_s = j_scaled.reshape(-1, n_p)
    flat_h = j_half.reshape(-1, n_p)
    col_norms = np.linalg.norm(flat_s, axis=0)
    col_diffs = np.linalg.norm(flat_s - flat_h, axis=0)
    max_rel_diff = float(np.max(col_diffs / col_norms))
    if max_rel_diff >= 1e-6:
        raise AssertionError(f"M1 Jacobian step-halving check failed: {max_rel_diff} >= 1e-6")

    # Convert to report units: [gap_nm, beta_x_deg, beta_y_deg, HSQ_nm, PSS_nm, SOC_nm, TiO2_nm]
    phys_per_scaled = SCALE * UNIT_TO_REPORT
    j_phys = j_scaled / phys_per_scaled[None, None, :]
    return {
        "j_scaled": j_scaled,
        "j_phys": j_phys,
        "phys_per_scaled": phys_per_scaled,
        "step_halving_max_col_rel_diff": max_rel_diff,
    }


def channel_noise_variances(
    rad: Port1Radiometry,
    model: ComplexCavityModel,
    theta_opt: np.ndarray,
    wave_grid: np.ndarray,
    *,
    t_total_s: float,
    k_channels: int,
    m_steps: int = 4,
    budget_mode: str = "equal_total_power",
    filter_bw_nm: float = 0.3,
) -> dict:
    """
    Compute exact per-channel, per-ROI variance of Re(r_hat) and Im(r_hat) under M-step PZT
    with step-mode UV-Si PD + TIA + 24-bit ADC noise.
    For ideal 4-step (phi_m = m*pi/2), Var(X_hat) = Var(Y_hat) = mean_m(sigma_e^2) / 2.
    """
    dt_step = t_total_s / (k_channels * m_steps)
    pa_w, pb_w, c_inst_w = rad.channel_powers_W(
        wave_grid, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm
    )
    qe = uv_si_qe(wave_grid)
    resp = responsivity_a_per_w(wave_grid, qe)  # A/W
    r_dc_samp = model.evaluate_dc(theta_opt)  # (5, W)
    rc_samp = model.evaluate_complex(theta_opt)  # (5, W)

    # Photocurrent DC (A) and cross amplitude (A)
    i_dc_A = resp[None, :] * (pa_w * r_dc_samp + pb_w)
    i_ac_A = resp[None, :] * np.abs(c_inst_w * rc_samp)
    i_peak_global = float(np.max(i_dc_A + i_ac_A) * 1.15)
    # Reference cross amplitude for unit-reflectance calibration
    z_ref_e = np.abs(c_inst_w) * resp[None, :] * (dt_step / Q_E)

    # Note: detector_circuit_params('step', ...) selects decade Rf meeting headroom and f_3db
    circuit = detector_circuit_params("step", dt_step, 1.0, 24, i_peak_global)
    if circuit["saturated"]:
        raise RuntimeError(f"Detector saturated in step mode: {circuit}")
    dark_e = 10e-12 * dt_step / Q_E
    read_var_e2 = circuit["sigma_tia_e"] ** 2 + circuit["sigma_adc_quant_e"] ** 2 + dark_e
    mean_shot_e = np.maximum(i_dc_A * (dt_step / Q_E), 0.0)
    # Per-step electron variance averaged over the M phase steps (linear in DC mean):
    var_step_e2 = mean_shot_e + read_var_e2
    # For M-step orthogonal phase-shifting demodulation: Var(Re(Z)) = Var(Im(Z)) = (2 / M) * var_step_e2
    var_re_im_r = (2.0 / m_steps) * var_step_e2 / np.maximum(z_ref_e ** 2, 1e-30)
    # Stack (W, 10) matching [Re(r_0..4), Im(r_0..4)]
    var_obs = np.concatenate([var_re_im_r.T, var_re_im_r.T], axis=1)
    snr_amp = np.abs(rc_samp.T) / np.sqrt(2.0 * var_re_im_r.T)
    return {
        "dt_step_s": dt_step,
        "circuit": circuit,
        "var_obs": var_obs,  # (W, 10)
        "snr_amp": snr_amp,  # (W, 5)
        "i_dc_uA_range": [float(i_dc_A.min() * 1e6), float(i_dc_A.max() * 1e6)],
    }


def build_per_channel_fisher(j_phys: np.ndarray, var_obs: np.ndarray) -> np.ndarray:
    """Return F_k = J_k^T Sigma_k^{-1} J_k of shape (W, 7, 7) in report units."""
    inv_var = 1.0 / var_obs  # (W, 10)
    # F[w, p, q] = sum_m J[w, m, p] * inv_var[w, m] * J[w, m, q]
    return np.einsum("wmp,wm,wmq->wpq", j_phys, inv_var, j_phys, optimize=True)


def evaluate_subset_metrics(
    indices: list[int],
    f_per_wl: np.ndarray,
    j_scaled: np.ndarray,
    wave_grid: np.ndarray,
) -> dict:
    """Compute scaled condition number and 7-param CRLB 1-sigma from subset Fisher."""
    f_tot = np.sum(f_per_wl[indices], axis=0)
    cov = np.linalg.inv(f_tot)
    crlb_1sigma = np.sqrt(np.diag(cov))

    # Scaled condition number of stacked Jacobian J_scaled[indices]
    j_sub = j_scaled[indices].reshape(-1, 7)
    svals = np.linalg.svd(j_sub, compute_uv=False)
    cond_scaled = float(svals[0] / svals[-1])

    # Tolerance-normalized Fisher eigenvalues
    f_tol = f_tot * (STRICT_LIMITS[:, None] * STRICT_LIMITS[None, :])
    eigs_tol = np.linalg.eigvalsh(f_tol)
    weighted_trace = float(np.sum((crlb_1sigma / STRICT_LIMITS) ** 2))
    return {
        "wavelengths_nm": [float(wave_grid[i]) for i in indices],
        "indices": [int(i) for i in indices],
        "cond_scaled": cond_scaled,
        "svals_scaled": svals.tolist(),
        "logdet_fisher_tol": float(np.linalg.slogdet(f_tol)[1]),
        "min_eig_fisher_tol": float(eigs_tol[0]),
        "weighted_trace_crlb_over_tol2": weighted_trace,
        "crlb_1sigma": dict(zip(PARAM_COLS, crlb_1sigma.tolist())),
    }


def select_greedy_and_swap(
    candidate_indices: np.ndarray,
    f_per_wl: np.ndarray,
    k_target: int,
    criterion: str,
) -> list[int]:
    """
    Greedy forward selection + 1-swap coordinate refinement on `candidate_indices`.
    criterion in {'d_opt', 'e_opt', 'a_opt'}.
    Uses tolerance-normalized Fisher F_tol = diag(tol) @ F @ diag(tol) so all 7 parameters
    are commensurately scaled by their strict engineering limits.
    """
    scale_mat = STRICT_LIMITS[:, None] * STRICT_LIMITS[None, :]
    f_tol_all = f_per_wl * scale_mat[None, :, :]
    reg = 1e-12 * np.eye(7)

    def score_matrix(f_mat: np.ndarray) -> float:
        m = f_mat + reg
        if criterion == "d_opt":
            return float(np.linalg.slogdet(m)[1])
        if criterion == "e_opt":
            return float(np.linalg.eigvalsh(m)[0])
        if criterion == "a_opt":
            return -float(np.trace(np.linalg.inv(m)))
        raise ValueError(criterion)

    chosen: list[int] = []
    remaining = set(int(i) for i in candidate_indices)
    f_curr = np.zeros((7, 7), dtype=float)

    for _ in range(k_target):
        best_idx = None
        best_val = -np.inf
        for idx in sorted(remaining):
            val = score_matrix(f_curr + f_tol_all[idx])
            if val > best_val:
                best_val = val
                best_idx = idx
        assert best_idx is not None
        chosen.append(best_idx)
        remaining.remove(best_idx)
        f_curr = f_curr + f_tol_all[best_idx]

    # 1-swap refinement until convergence (max 3 passes)
    for _ in range(3):
        improved = False
        cur_score = score_matrix(f_curr)
        for pos in range(k_target):
            old_idx = chosen[pos]
            f_without = f_curr - f_tol_all[old_idx]
            best_alt = old_idx
            best_alt_score = cur_score
            for cand in sorted(remaining):
                val = score_matrix(f_without + f_tol_all[cand])
                if val > best_alt_score + 1e-11:
                    best_alt_score = val
                    best_alt = cand
            if best_alt != old_idx:
                remaining.add(old_idx)
                remaining.remove(best_alt)
                chosen[pos] = best_alt
                f_curr = f_without + f_tol_all[best_alt]
                cur_score = best_alt_score
                improved = True
        if not improved:
            break

    return sorted(chosen)


def compute_fts_reference_1s_and_20s() -> dict:
    """Read frozen 20 s Port_1 FTS results and compute exact 1 s Stage 1 adjoint-DFT FTS counterpart."""
    df = pd.read_csv(STAGE2_WORKPOINT_V3_CSV)
    bundle = load_frozen_bundle()
    rad = compute_radiometric_arrays(bundle, qe_mode="uv_si")
    old_power = float(np.mean(rad["ref_dc_W_mean"]) * 1e6)
    pm = PointModel(bundle["wave_valid"], bundle["geometry"])
    jac = compute_jacobian(pm, bundle["theta_opt"])
    q_dc = build_orthonormal_poly_basis(bundle["opd_m"][:-1], deg=4)

    out = {}
    for tag in ("Diel_5050", "Metal_5050"):
        row_20s = df[(df["workpoint_tag"] == tag) & (df["na_sample"] == 0.0125) & (df["dt_int_s"] == 1e-4)].iloc[0]
        power_uW = float(row_20s["detector_dc_power_uW"])
        # 1 s continuous scan: dt_int_s = 1.0 / 200000 = 5e-6 s
        row_1s = evaluate_detector_scenario(rad, bundle, jac, q_dc, "continuous", 5e-6, power_uW / old_power, 24)
        out[tag] = {
            "20s": {
                "ols_1sigma": {c: float(row_20s[f"ols_1sigma_{c}"]) for c in PARAM_COLS},
                "fisher_1sigma": {c: float(row_20s[f"fisher_1sigma_{c}"]) for c in PARAM_COLS},
                "power_uW": power_uW,
                "wall_s": 20.0,
            },
            "1s": {
                "ols_1sigma": {c: float(row_1s[f"ols_1sigma_{c}"]) for c in PARAM_COLS},
                "fisher_1sigma": {c: float(row_1s[f"fisher_1sigma_{c}"]) for c in PARAM_COLS},
                "power_uW": power_uW,
                "wall_s": 1.0,
                "circuit_rf_ohm": float(row_1s["rf_ohm"]),
                "sigma_tia_e": float(row_1s["sigma_tia_e"]),
            },
        }
    return out


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frozen_snap = OUT_DIR / "frozen_input_hashes.json"
    snapshot_frozen_inputs(frozen_snap)

    bundle = load_frozen_bundle()
    theta_opt = bundle["theta_opt"]
    geometry = bundle["geometry"]

    wave_grid = np.arange(200.0, 600.1, 1.0)  # 401 candidate channels (1 nm step)
    model = ComplexCavityModel(wave_grid, geometry)
    jac_info = compute_complex_jacobians(model, theta_opt)
    print(f"M1 Jacobian step-halving max rel diff: {jac_info['step_halving_max_col_rel_diff']:.3e}")

    rad_diel = Port1Radiometry("Diel_5050")
    rad_metal = Port1Radiometry("Metal_5050")

    # Audit 206-207 nm behavior explicitly
    pa_raw, pb_raw, c_raw = rad_diel.channel_powers_W(wave_grid, budget_mode="filtered_eq99x", filter_bw_nm=0.3)
    j_norm_per_wl = np.linalg.norm(jac_info["j_scaled"], axis=(1, 2))
    idx_206_207 = np.flatnonzero((wave_grid >= 205.5) & (wave_grid <= 207.5))
    valley_audit = {
        "wavelengths_nm": wave_grid[idx_206_207].tolist(),
        "port1_diel5050_min_cross_uW_per_0p3nm": [float(np.min(np.abs(c_raw[:, i])) * 1e6) for i in idx_206_207],
        "jacobian_frobenius_norm": [float(j_norm_per_wl[i]) for i in idx_206_207],
        "global_min_cross_wl_nm": float(wave_grid[int(np.argmin(np.min(np.abs(c_raw), axis=0)))]),
        "note": "Under 0-deg parallel 3 mm RF window, Port_1 exhibits monotonic smooth UV throughput without the 206-207 nm wedge valley; candidates 206-207 nm remain nonsingular.",
    }

    fts_ref = compute_fts_reference_1s_and_20s()

    band_defs = {
        "FullUV_200_600": (200.0, 600.0, [6, 8, 10, 15, 20]),
        "NoDUV_250_600": (250.0, 600.0, [8, 10, 15]),
        "NUV_300_600": (300.0, 600.0, [8, 10, 15]),
    }

    rows_csv = []
    all_configs = {}

    for scenario_name, rad in (("Diel_5050", rad_diel), ("Metal_5050", rad_metal)):
        for budget_mode in ("equal_total_power", "filtered_eq99x"):
            for t_total in (20.0, 1.0):
                for band_name, (w_lo, w_hi, k_list) in band_defs.items():
                    cand_idx = np.flatnonzero((wave_grid >= w_lo) & (wave_grid <= w_hi))
                    for k_val in k_list:
                        noise = channel_noise_variances(
                            rad,
                            model,
                            theta_opt,
                            wave_grid,
                            t_total_s=t_total,
                            k_channels=k_val,
                            m_steps=4,
                            budget_mode=budget_mode,
                            filter_bw_nm=0.3,
                        )
                        f_per_wl = build_per_channel_fisher(jac_info["j_phys"], noise["var_obs"])
                        for crit in ("d_opt", "e_opt", "a_opt"):
                            # Run primary selection on Diel_5050 equal_total_power 20s, and evaluate exact wavelengths across all budget/time regimes
                            # Also record criterion-specific selections for Diel_5050 equal_total_power 20s
                            sel_idx = select_greedy_and_swap(cand_idx, f_per_wl, k_val, crit)
                            metrics = evaluate_subset_metrics(sel_idx, f_per_wl, jac_info["j_scaled"], wave_grid)
                            key = f"{scenario_name}|{budget_mode}|{t_total:g}s|{band_name}|K{k_val}|{crit}"
                            all_configs[key] = {
                                "scenario": scenario_name,
                                "budget_mode": budget_mode,
                                "t_total_s": t_total,
                                "band": band_name,
                                "K": k_val,
                                "criterion": crit,
                                "dt_step_s": noise["dt_step_s"],
                                "circuit_rf_ohm": noise["circuit"]["rf_ohm"],
                                "sigma_tia_e": noise["circuit"]["sigma_tia_e"],
                                **metrics,
                            }
                            rows_csv.append({
                                "scenario": scenario_name,
                                "budget_mode": budget_mode,
                                "t_total_s": t_total,
                                "band": band_name,
                                "K": k_val,
                                "criterion": crit,
                                "cond_scaled": metrics["cond_scaled"],
                                "min_eig_fisher_tol": metrics["min_eig_fisher_tol"],
                                "weighted_trace_tol2": metrics["weighted_trace_crlb_over_tol2"],
                                **{f"crlb_{c}": metrics["crlb_1sigma"][c] for c in PARAM_COLS},
                                "wavelengths_nm": ";".join(f"{w:g}" for w in metrics["wavelengths_nm"]),
                            })

    # Also test FullUV 200-600 excluding 205-208 nm explicitly for K=10 d_opt on Diel_5050 20s
    cand_no_206 = np.flatnonzero((wave_grid >= 200.0) & (wave_grid <= 600.0) & ~((wave_grid >= 205.5) & (wave_grid <= 207.5)))
    noise_ref = channel_noise_variances(rad_diel, model, theta_opt, wave_grid, t_total_s=20.0, k_channels=10, m_steps=4, budget_mode="equal_total_power")
    f_ref = build_per_channel_fisher(jac_info["j_phys"], noise_ref["var_obs"])
    sel_no_206 = select_greedy_and_swap(cand_no_206, f_ref, 10, "d_opt")
    excl_206_metrics = evaluate_subset_metrics(sel_no_206, f_ref, jac_info["j_scaled"], wave_grid)

    pd.DataFrame(rows_csv).to_csv(OUT_DIR / "m1_crlb_comparison.csv", index=False)
    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "candidate_grid": {"min_nm": 200.0, "max_nm": 600.0, "step_nm": 1.0, "count": len(wave_grid)},
        "jacobian_step_halving_max_col_rel_diff": jac_info["step_halving_max_col_rel_diff"],
        "valley_206_207_audit": valley_audit,
        "fulluv_k10_dopt_excluding_206_207": excl_206_metrics,
        "fts_reference_53334_bins": fts_ref,
        "configs": all_configs,
    }
    atomic_json(OUT_DIR / "m1_band_selection_results.json", summary)
    print(f"M1 completed in {summary['elapsed_s']:.2f} s; saved {len(rows_csv)} rows.")

    # Print key headline table for Diel_5050 equal_total_power 20s and 1s (d_opt vs a_opt)
    print("\n--- M1 Key CRLB Table (Diel_5050, equal_total_power, 20 s vs 1 s, d_opt) ---")
    print(f"FTS 53334 (20s Fisher): gap={fts_ref['Diel_5050']['20s']['fisher_1sigma']['gap_nm']:.5f} nm, "
          f"PSS={fts_ref['Diel_5050']['20s']['fisher_1sigma']['PSS_nm']:.5f} nm, "
          f"bx={fts_ref['Diel_5050']['20s']['fisher_1sigma']['beta_x_deg']:.2e} deg")
    print(f"FTS 53334 (1s  Fisher): gap={fts_ref['Diel_5050']['1s']['fisher_1sigma']['gap_nm']:.5f} nm, "
          f"PSS={fts_ref['Diel_5050']['1s']['fisher_1sigma']['PSS_nm']:.5f} nm, "
          f"bx={fts_ref['Diel_5050']['1s']['fisher_1sigma']['beta_x_deg']:.2e} deg")
    for t_s in (20.0, 1.0):
        for b_name, (_, _, kl) in band_defs.items():
            for kv in kl:
                for cr in ("d_opt", "e_opt", "a_opt"):
                    c = all_configs[f"Diel_5050|equal_total_power|{t_s:g}s|{b_name}|K{kv}|{cr}"]
                    if cr == "d_opt" or (kv in (10, 15) and t_s == 20.0):
                        print(f"{t_s:4.0f}s {b_name:14s} K={kv:2d} {cr:5s}: cond={c['cond_scaled']:6.2f}, "
                              f"gap={c['crlb_1sigma']['gap_nm']:.5f}, "
                              f"PSS={c['crlb_1sigma']['PSS_nm']:.5f}, "
                              f"HSQ={c['crlb_1sigma']['HSQ_nm']:.5f}, "
                              f"bx={c['crlb_1sigma']['beta_x_deg']:.2e}")


if __name__ == "__main__":
    main()
