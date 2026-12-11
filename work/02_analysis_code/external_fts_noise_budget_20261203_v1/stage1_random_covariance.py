"""Stage 1 Step 2 & 3: O(N log N) implicit adjoint-DFT sandwich covariance, 200-trial MC closure, detector grid, and 50,000 e- cross-scheme comparison."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import time

import numpy as np
from scipy.fft import rfft, irfft

from physics_chain import (
    N_FFT, OPD_STEP_M, Q_E, PointModel, compute_jacobian,
    compute_radiometric_arrays, detector_circuit_params, load_frozen_bundle,
    phase_projection_ratio, scan_and_tia_response,
)

OUT_DIR = Path(__file__).resolve().parents[3] / "work/04_results_and_datasets/external_fts_noise_budget_20261203_v1"
PARAM_COLS = ["gap_nm", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm"]
SEED = 20261203


def build_orthonormal_poly_basis(opd_sub: np.ndarray, deg: int) -> np.ndarray:
    """Orthonormal basis Q (N, deg+1) for degree-deg polynomial DC subtraction."""
    x = opd_sub / np.max(np.abs(opd_sub))
    V = np.vander(x, deg + 1)
    Q, _ = np.linalg.qr(V, mode="reduced")
    return Q


def compute_adjoint_time_sensitivities(
    j_phys: np.ndarray,
    s_spec_valid: np.ndarray,
    r_spec_valid: np.ndarray,
    mask: np.ndarray,
    q_dc: np.ndarray | None = None,
    w_scan_tia_valid: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Map J_phys (5*M, 7) to exact time-domain sensitivity vectors:
      g_s (7, 5, N_FFT), g_r (7, 5, N_FFT)
    such that (J_phys^T @ drho)_p = sum_{i,n} (g_s[p,i,n]*dy_s[i,n] + g_r[p,i,n]*dy_r[i,n]).
    Also returns w_s, w_r (5, M) complex frequency weights for exact closure check.
    """
    n_roi, n_bins = s_spec_valid.shape
    n_freq_all = N_FFT // 2 + 1
    n_p = j_phys.shape[1]

    r_abs2 = np.abs(r_spec_valid) ** 2
    rho = np.real(s_spec_valid * np.conj(r_spec_valid)) / r_abs2
    w_s = np.conj(r_spec_valid) / r_abs2
    w_r = (np.conj(s_spec_valid) - 2.0 * rho * np.conj(r_spec_valid)) / r_abs2

    if w_scan_tia_valid is not None:
        # Note: in continuous scan, if both S and R undergo identical W_scan * H_TIA,
        # the ratio S/R cancels W_scan * H_TIA in signal, while noise enters AFTER W_scan*H_TIA at the ADC!
        # When reference is unattenuated ideal or calibrated, W_scan*H_TIA multiplies S and R before noise is added,
        # so r_spec_valid and s_spec_valid passed here already include W_scan*H_TIA.
        pass

    j_reshaped = j_phys.T.reshape(n_p, n_roi, n_bins)  # (7, 5, M)
    g_s = np.zeros((n_p, n_roi, N_FFT), dtype=float)
    g_r = np.zeros((n_p, n_roi, N_FFT), dtype=float)

    for p in range(n_p):
        u_s = np.zeros((n_roi, n_freq_all), dtype=np.complex128)
        u_r = np.zeros((n_roi, n_freq_all), dtype=np.complex128)
        u_s[:, mask] = j_reshaped[p] * w_s
        u_r[:, mask] = j_reshaped[p] * w_r

        # Adjoint of Re(sum_m u_m * rfft(dy)_m) via irfft(v)
        v_s = 0.5 * N_FFT * np.conj(u_s)
        v_r = 0.5 * N_FFT * np.conj(u_r)
        v_s[:, 0] = N_FFT * np.real(u_s[:, 0])
        v_s[:, -1] = N_FFT * np.real(u_s[:, -1])
        v_r[:, 0] = N_FFT * np.real(u_r[:, 0])
        v_r[:, -1] = N_FFT * np.real(u_r[:, -1])

        gs_p = irfft(v_s, n=N_FFT, axis=1)
        gr_p = irfft(v_r, n=N_FFT, axis=1)
        if q_dc is not None:
            gs_p = gs_p - (gs_p @ q_dc) @ q_dc.T
            gr_p = gr_p - (gr_p @ q_dc) @ q_dc.T
        g_s[p] = gs_p
        g_r[p] = gr_p

    return g_s, g_r, w_s, w_r


def verify_adjoint_identity(
    j_phys: np.ndarray,
    g_s: np.ndarray,
    g_r: np.ndarray,
    w_s: np.ndarray,
    w_r: np.ndarray,
    mask: np.ndarray,
    q_dc: np.ndarray | None = None,
) -> float:
    """Verify <J_p, drho_lin> == <g_s_p, dy_s> + <g_r_p, dy_r> to machine precision."""
    rng = np.random.default_rng(SEED)
    dy_s_raw = rng.normal(size=(5, N_FFT))
    dy_r_raw = rng.normal(size=(5, N_FFT))
    if q_dc is not None:
        dy_s = dy_s_raw - (dy_s_raw @ q_dc) @ q_dc.T
        dy_r = dy_r_raw - (dy_r_raw @ q_dc) @ q_dc.T
    else:
        dy_s, dy_r = dy_s_raw, dy_r_raw

    ds_m = rfft(dy_s, axis=1)[:, mask]
    dr_m = rfft(dy_r, axis=1)[:, mask]
    drho_lin = np.real(w_s * ds_m + w_r * dr_m)
    lhs = j_phys.T @ drho_lin.ravel()
    rhs = np.einsum("pin,in->p", g_s, dy_s_raw) + np.einsum("pin,in->p", g_r, dy_r_raw)
    rel_err = float(np.max(np.abs(lhs - rhs)) / np.max(np.abs(lhs)))
    if rel_err > 1e-12:
        raise AssertionError(f"Adjoint DFT identity failed: rel_err={rel_err}")
    return rel_err


def sandwich_cov_from_time_var(
    jtj_inv: np.ndarray,
    g_s: np.ndarray,
    g_r: np.ndarray,
    var_s: np.ndarray,
    var_r: np.ndarray,
) -> np.ndarray:
    """Compute (J^T J)^{-1} (J^T Sigma_rho J) (J^T J)^{-1} using exact time-domain variances (5, N_FFT)."""
    # M_{p,q} = sum_{i,n} (g_s[p,i,n]*g_s[q,i,n]*var_s[i,n] + g_r[p,i,n]*g_r[q,i,n]*var_r[i,n])
    gs_flat = g_s.reshape(g_s.shape[0], -1)
    gr_flat = g_r.reshape(g_r.shape[0], -1)
    vs_flat = var_s.ravel()
    vr_flat = var_r.ravel()
    M = (gs_flat * vs_flat[None, :]) @ gs_flat.T + (gr_flat * vr_flat[None, :]) @ gr_flat.T
    return jtj_inv @ M @ jtj_inv


def diagonal_weighted_fisher_sigma(
    j_phys: np.ndarray,
    s_spec_valid: np.ndarray,
    r_spec_valid: np.ndarray,
    var_s_mean: np.ndarray,
    var_r_mean: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Compute per-bin linearized spectral variance var(rho_{i,m}) for stationary time noise,
    per-bin spectral SNR, and diagonal-weighted Fisher lower bound sqrt(diag((J^T W J)^{-1})).
    For white noise of variance var_t per sample over N_FFT samples, Re(rfft) and Im(rfft) each have var = (N_FFT/2)*var_t.
    """
    r_abs2 = np.abs(r_spec_valid) ** 2
    rho = np.real(s_spec_valid * np.conj(r_spec_valid)) / r_abs2
    # var(Re(w * dFFT)) = 0.5 * |w|^2 * (N_FFT/2 * var_t) * 2 = (N_FFT / 2) * |w|^2 * var_t
    # Wait: check exact factor! Re(w * (X + iY)) = w_r X - w_i Y, where var(X)=var(Y)= (N_FFT/2)*var_t!
    # So var(Re(w * dFFT)) = (w_r^2 + w_i^2) * (N_FFT/2) * var_t = (N_FFT / 2) * |w|^2 * var_t!
    w_s_abs2 = 1.0 / r_abs2
    w_r_abs2 = np.abs(np.conj(s_spec_valid) - 2.0 * rho * np.conj(r_spec_valid)) ** 2 / (r_abs2 ** 2)
    var_rho = 0.5 * N_FFT * (w_s_abs2 * var_s_mean[:, None] + w_r_abs2 * var_r_mean[:, None])

    # Reference bin amplitude SNR: |R| / sqrt(N_FFT * var_r_mean) (total complex RMS)
    snr_r = np.abs(r_spec_valid) / np.sqrt(N_FFT * var_r_mean[:, None])
    snr_rho = np.abs(rho) / np.sqrt(var_rho)

    # Diagonal-weighted Fisher: F = J^T (1/var_rho) J
    inv_var = (1.0 / np.maximum(var_rho, 1e-30)).ravel()
    F = (j_phys.T * inv_var[None, :]) @ j_phys
    sigma_fisher = np.sqrt(np.diag(np.linalg.inv(F)))
    return sigma_fisher, snr_r, snr_rho


def run_200_trial_mc_closure(
    jtj_inv: np.ndarray,
    j_phys: np.ndarray,
    g_s: np.ndarray,
    g_r: np.ndarray,
    s_spec_valid: np.ndarray,
    r_spec_valid: np.ndarray,
    mask: np.ndarray,
    q_dc: np.ndarray,
    s_tot_e: np.ndarray,
    r_tot_e: np.ndarray,
    sigma_read_e: float,
    n_trials: int = 200,
) -> dict:
    """Verify analytical sandwich covariance against 200-trial linear-projection Monte Carlo."""
    var_s = np.maximum(s_tot_e, 0.0) + sigma_read_e ** 2
    var_r = np.maximum(r_tot_e, 0.0) + sigma_read_e ** 2
    cov_anal = sandwich_cov_from_time_var(jtj_inv, g_s, g_r, var_s, var_r)
    std_anal = np.sqrt(np.diag(cov_anal))

    std_s = np.sqrt(var_s)
    std_r = np.sqrt(var_r)
    rng = np.random.default_rng(SEED)
    thetas = np.zeros((n_trials, 7), dtype=float)
    r_abs2 = np.abs(r_spec_valid) ** 2
    rho0 = np.real(s_spec_valid * np.conj(r_spec_valid)) / r_abs2

    for t in range(n_trials):
        ns = rng.normal(0.0, 1.0, size=var_s.shape) * std_s
        nr = rng.normal(0.0, 1.0, size=var_r.shape) * std_r
        ns_ac = ns - (ns @ q_dc) @ q_dc.T
        nr_ac = nr - (nr @ q_dc) @ q_dc.T
        s_sp = s_spec_valid + rfft(ns_ac, axis=1)[:, mask]
        r_sp = r_spec_valid + rfft(nr_ac, axis=1)[:, mask]
        rho_t = np.real(s_sp * np.conj(r_sp)) / (np.abs(r_sp) ** 2)
        drho = rho_t - rho0
        thetas[t] = jtj_inv @ (j_phys.T @ drho.ravel())

    std_mc = np.std(thetas, axis=0, ddof=1)
    rel_diff = np.abs(std_mc - std_anal) / std_anal
    return {
        "n_trials": n_trials,
        "analytical_1sigma": dict(zip(PARAM_COLS, std_anal.tolist())),
        "mc_empirical_1sigma": dict(zip(PARAM_COLS, std_mc.tolist())),
        "relative_diff": dict(zip(PARAM_COLS, rel_diff.tolist())),
        "max_relative_diff": float(np.max(rel_diff)),
        "closure_passed_within_20pct": bool(np.max(rel_diff) < 0.20),
    }


def evaluate_detector_scenario(
    rad: dict,
    bundle: dict,
    jac_info: dict,
    q_dc: np.ndarray,
    mode: str,
    dt_int_s: float,
    t_throughput: float,
    adc_bits: int,
    circuit_override: dict | None = None,
) -> dict:
    """Compute exact electron signals, circuit noise, spectral SNR, OLS sandwich 1-sigma, and Fisher 1-sigma."""
    mask = bundle["mask"]
    freq_all = bundle["freq_all"]
    w_resp_all, v_m, f_200, b_eff = scan_and_tia_response(freq_all, dt_int_s, mode=mode)

    # Convert physical A at T=1 to electrons per sample dt_int at throughput T
    scale_e = t_throughput * dt_int_s / Q_E
    s_spec_e = (rad["sample_spec_A"] * w_resp_all[None, :])[:, mask] * scale_e
    r_spec_e = (rad["ref_spec_A"] * w_resp_all[None, :])[:, mask] * scale_e

    # Time-domain AC + DC electrons (apply W_scan * H_TIA to AC in time domain)
    s_ac_full_A = irfft(rad["sample_spec_A"] * w_resp_all[None, :], n=N_FFT, axis=1)
    r_ac_full_A = irfft(rad["ref_spec_A"] * w_resp_all[None, :], n=N_FFT, axis=1)
    s_tot_e = (rad["sample_dc_A"] + s_ac_full_A) * scale_e
    r_tot_e = (rad["ref_dc_A"] + r_ac_full_A) * scale_e

    if circuit_override is None:
        circ = detector_circuit_params(mode, dt_int_s, t_throughput, adc_bits, float(np.max(rad["peak_total_current_A"])))
    else:
        circ = dict(circuit_override)
        circ["peak_e"] = float(max(np.max(s_tot_e), np.max(r_tot_e)) + circ.get("dark_e_per_pt", 0.0))
        circ["saturated"] = bool(circ["peak_e"] > circ["e_well"])

    # Time-domain variance per sample (Poisson + TIA analog + ADC single quant)
    dark_e = (circ.get("i_dark_A", 10e-12) * dt_int_s / Q_E) if circuit_override is None else circ["dark_e_per_pt"]
    var_add = circ["sigma_tia_e"] ** 2 + circ["sigma_adc_quant_e"] ** 2
    var_s = np.maximum(s_tot_e + dark_e, 0.0) + var_add
    var_r = np.maximum(r_tot_e + dark_e, 0.0) + var_add

    g_s, g_r, _, _ = compute_adjoint_time_sensitivities(jac_info["j_phys"], s_spec_e, r_spec_e, mask, q_dc=q_dc)
    cov_ols = sandwich_cov_from_time_var(jac_info["jtj_inv"], g_s, g_r, var_s, var_r)
    sig_ols = np.sqrt(np.diag(cov_ols))

    sig_fisher, snr_r, snr_rho = diagonal_weighted_fisher_sigma(
        jac_info["j_phys"], s_spec_e, r_spec_e, np.mean(var_s, axis=1), np.mean(var_r, axis=1)
    )

    n_snr5_bins = int(np.sum(np.all(snr_rho >= 5.0, axis=0)))
    n_snr5_per_roi = [int(np.sum(snr_rho[i] >= 5.0)) for i in range(5)]

    settle_s = 200000.0 * 0.5e-3 if mode == "step" else 0.0
    scan_wall_s = N_FFT * dt_int_s + settle_s

    return {
        "mode": mode,
        "dt_int_s": dt_int_s,
        "scan_wall_s": scan_wall_s,
        "t_throughput": t_throughput,
        "adc_bits": adc_bits,
        "f_200nm_hz": f_200,
        "w_scan_200nm": float(np.abs(w_resp_all[mask][-1])),
        "rf_ohm": circ["rf_ohm"],
        "e_well": circ["e_well"],
        "peak_e": float(max(np.max(s_tot_e + dark_e), np.max(r_tot_e + dark_e))),
        "saturated": bool(max(np.max(s_tot_e + dark_e), np.max(r_tot_e + dark_e)) > circ["e_well"]),
        "sigma_dark_shot_e": circ["sigma_dark_shot_e"],
        "sigma_tia_e": circ["sigma_tia_e"],
        "sigma_adc_quant_e": circ["sigma_adc_quant_e"],
        "median_snr_ref": float(np.median(snr_r)),
        "min_snr_ref": float(np.min(snr_r)),
        "median_snr_rho": float(np.median(snr_rho)),
        "bins_snr_rho_ge5_all5": n_snr5_bins,
        "bins_snr_rho_ge5_per_roi": n_snr5_per_roi,
        **{f"ols_1sigma_{c}": float(sig_ols[k]) for k, c in enumerate(PARAM_COLS)},
        **{f"fisher_1sigma_{c}": float(sig_fisher[k]) for k, c in enumerate(PARAM_COLS)},
    }


def evaluate_source_corr_and_jitter(
    rad: dict,
    bundle: dict,
    jac_info: dict,
    q_dc: np.ndarray,
) -> list[dict]:
    """Evaluate A1 (unmonitored vs simultaneous_power_monitor), C2a random OPD jitter, and D3 OOB shot noise."""
    mask = bundle["mask"]
    s_spec_e = rad["sample_spec_A"][:, mask] * (1e-4 / Q_E)
    r_spec_e = rad["ref_spec_A"][:, mask] * (1e-4 / Q_E)
    s_tot_e = (rad["sample_dc_A"] + rad["sample_ac_A"]) * (1e-4 / Q_E)
    r_tot_e = (rad["ref_dc_A"] + rad["ref_ac_A"]) * (1e-4 / Q_E)

    g_s, g_r, _, _ = compute_adjoint_time_sensitivities(jac_info["j_phys"], s_spec_e, r_spec_e, mask, q_dc=q_dc)
    jtj_inv = jac_info["jtj_inv"]

    results = []

    # A1: Band-limited white + 1/f source fluctuation PSD (0.1 Hz - 40 kHz over 20 s scan)
    freqs_t = np.fft.rfftfreq(N_FFT, d=1e-4)  # 0.05 Hz to 5 kHz (at 20 s scan)
    psd_shape = np.zeros_like(freqs_t)
    nz = freqs_t >= 0.1
    psd_shape[nz] = 1.0 + (10.0 / freqs_t[nz])  # 1/f corner at 10 Hz + white floor
    psd_shape /= np.mean(psd_shape[nz])

    # Coherent sum across 5 channels weighted by total signal: h_s[p, n] = sum_i g_s[p, i, n] * s_tot_e[i, n]
    h_s = np.einsum("pin,in->pn", g_s, s_tot_e)
    h_r = np.einsum("pin,in->pn", g_r, r_tot_e)
    hs_f = rfft(h_s, axis=1)
    hr_f = rfft(h_r, axis=1)
    # Exact covariance for real stationary Gaussian process with discrete rfft power scaling:
    # sum_n h_n * m_n = (1/N) * [Re(H_0)*M_0 + 2*sum_{k=1}^{N/2-1} Re(H_k* M_k) + Re(H_{N/2})*M_{N/2}]
    # Wait: verify Parseval! If white m_n has variance sigma^2, then Var(sum h_n m_n) = sigma^2 * sum h_n^2!
    # In rfft: sum h_n^2 = (1/N) * (|H_0|^2 + 2*sum_{1..N/2-1} |H_k|^2 + |H_{N/2}|^2).
    w_parseval = np.full(len(freqs_t), 2.0 / N_FFT)
    w_parseval[0] = 1.0 / N_FFT
    w_parseval[-1] = 1.0 / N_FFT

    for tier, rms_m in [("low", 0.0005), ("medium", 0.0015), ("high", 0.0050)]:
        # Unmonitored: full source RMS^2 * psd_shape
        M_unmon = (rms_m ** 2) * (
            (hs_f * (w_parseval * psd_shape)[None, :]) @ hs_f.conj().T
            + (hr_f * (w_parseval * psd_shape)[None, :]) @ hr_f.conj().T
        ).real
        sig_unmon = np.sqrt(np.diag(jtj_inv @ M_unmon @ jtj_inv))
        results.append({
            "item_id": "A1_unmonitored",
            "tier": tier,
            "level": rms_m,
            "note": "White + 1/f (10 Hz corner) source PSD, unmonitored",
            **{f"ols_1sigma_{c}": float(sig_unmon[k]) for k, c in enumerate(PARAM_COLS)},
        })
        # Simultaneous power monitor (monitor suppresses low-freq & correlated fluctuations down to 5% residual + monitor noise)
        res_frac = 0.05
        M_mon = ((res_frac * rms_m) ** 2) * (
            (hs_f * (w_parseval * psd_shape)[None, :]) @ hs_f.conj().T
            + (hr_f * (w_parseval * psd_shape)[None, :]) @ hr_f.conj().T
        ).real
        sig_mon = np.sqrt(np.diag(jtj_inv @ M_mon @ jtj_inv))
        results.append({
            "item_id": "A1_sim_monitor",
            "tier": tier,
            "level": rms_m,
            "note": "With simultaneous power monitor (95% fluctuation suppression)",
            **{f"ols_1sigma_{c}": float(sig_mon[k]) for k, c in enumerate(PARAM_COLS)},
        })

    # C2a: OPD random step jitter -> time-domain derivative noise var = |dI/d(opd)|^2 * sigma_opd^2
    d_s = np.gradient(s_tot_e, OPD_STEP_M, axis=1)
    d_r = np.gradient(r_tot_e, OPD_STEP_M, axis=1)
    for tier, sig_nm in [("low", 0.5), ("medium", 1.5), ("high", 4.0)]:
        sig_m = sig_nm * 1e-9
        cov_c2a = sandwich_cov_from_time_var(jtj_inv, g_s, g_r, (d_s * sig_m) ** 2, (d_r * sig_m) ** 2)
        sig_c2a = np.sqrt(np.diag(cov_c2a))
        results.append({
            "item_id": "C2a_random_jitter",
            "tier": tier,
            "level": sig_nm,
            "note": "Random OPD jitter propagated via time-domain derivative noise",
            **{f"ols_1sigma_{c}": float(sig_c2a[k]) for k, c in enumerate(PARAM_COLS)},
        })

    # D3: Unmodulated OOB DC background shot-noise penalty at T=1.0, dt=1ms (200s)
    scale_d3 = 1e-3 / Q_E
    s_spec_d3 = rad["sample_spec_A"][:, mask] * scale_d3
    r_spec_d3 = rad["ref_spec_A"][:, mask] * scale_d3
    gs_d3, gr_d3, _, _ = compute_adjoint_time_sensitivities(jac_info["j_phys"], s_spec_d3, r_spec_d3, mask, q_dc=q_dc)
    s_tot_d3 = (rad["sample_dc_A"] + rad["sample_ac_A"]) * scale_d3
    r_tot_d3 = (rad["ref_dc_A"] + rad["ref_ac_A"]) * scale_d3
    cov_base_d3 = sandwich_cov_from_time_var(jtj_inv, gs_d3, gr_d3, np.maximum(s_tot_d3, 0.0), np.maximum(r_tot_d3, 0.0))
    for tier, f_oob in [("low", 0.001), ("medium", 0.005), ("high", 0.020)]:
        # Extra DC shot variance added to sample & ref
        s_oob_var = np.maximum(s_tot_d3, 0.0) + f_oob * np.mean(rad["sample_dc_A"]) * scale_d3
        r_oob_var = np.maximum(r_tot_d3, 0.0) + f_oob * np.mean(rad["ref_dc_A"]) * scale_d3
        cov_oob = sandwich_cov_from_time_var(jtj_inv, gs_d3, gr_d3, s_oob_var, r_oob_var)
        sig_diff = np.sqrt(np.maximum(np.diag(cov_oob) - np.diag(cov_base_d3), 0.0))
        results.append({
            "item_id": "D3_oob_shot_penalty",
            "tier": tier,
            "level": f_oob,
            "note": "Marginal 1-sigma shot noise penalty from unmodulated OOB DC at T=1.0, dt=1ms",
            **{f"ols_1sigma_{c}": float(sig_diff[k]) for k, c in enumerate(PARAM_COLS)},
        })

    return results


def main():
    started = time.perf_counter()
    bundle = load_frozen_bundle()
    model = PointModel(bundle["wave_valid"], bundle["geometry"])
    jac_info = compute_jacobian(model, bundle["theta_opt"])
    q_dc = build_orthonormal_poly_basis(bundle["opd_m"][:-1], deg=4)

    rad_uv = compute_radiometric_arrays(bundle, "uv_si")
    rad_08 = compute_radiometric_arrays(bundle, "const_0p8")

    # 1. Verify exact adjoint-DFT identity & 200-trial MC closure in the high-SNR linearizable regime (T=100, dt=10 ms, read=5 e-)
    mask = bundle["mask"]
    scale_mc = (1e-2 / Q_E) * 100.0
    s_spec_1 = rad_uv["sample_spec_A"][:, mask] * scale_mc
    r_spec_1 = rad_uv["ref_spec_A"][:, mask] * scale_mc
    g_s, g_r, w_s, w_r = compute_adjoint_time_sensitivities(jac_info["j_phys"], s_spec_1, r_spec_1, mask, q_dc=q_dc)
    adj_err = verify_adjoint_identity(jac_info["j_phys"], g_s, g_r, w_s, w_r, mask, q_dc=q_dc)
    print(f"Adjoint DFT identity max rel error: {adj_err:.3e}")

    s_tot_1 = (rad_uv["sample_dc_A"] + rad_uv["sample_ac_A"]) * scale_mc
    r_tot_1 = (rad_uv["ref_dc_A"] + rad_uv["ref_ac_A"]) * scale_mc
    mc_closure = run_200_trial_mc_closure(
        jac_info["jtj_inv"], jac_info["j_phys"], g_s, g_r,
        s_spec_1, r_spec_1, mask, q_dc, s_tot_1, r_tot_1, sigma_read_e=5.0, n_trials=200,
    )
    print(f"200-trial MC closure max rel diff: {mc_closure['max_relative_diff']:.4f} (passed={mc_closure['closure_passed_within_20pct']})")

    audit = {
        "adjoint_dft_max_rel_error": adj_err,
        "jacobian_step_halving_max_rel_diff": jac_info["step_halving_max_col_rel_diff"],
        "jacobian_cond_scaled": jac_info["cond_scaled"],
        "mc_closure": mc_closure,
    }
    (OUT_DIR / "stage1_covariance_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")

    # 2. Evaluate Detector Grid: continuous (primary) & step (optional) across dt_int x T x ADC bits
    det_rows = []
    for mode in ("continuous", "step"):
        for dt_int in (1e-5, 1e-4, 1e-3):
            for t_thr in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0):
                for bits in ((16, 24) if mode == "continuous" else (24,)):
                    det_rows.append(
                        evaluate_detector_scenario(rad_uv, bundle, jac_info, q_dc, mode, dt_int, t_thr, bits)
                    )

    with (OUT_DIR / "stage1_detector_grid.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(det_rows[0].keys()))
        writer.writeheader()
        writer.writerows(det_rows)
    print(f"Saved stage1_detector_grid.csv ({len(det_rows)} rows)")

    # 3. Cross-scheme 50,000 e- comparison against Coupled-Cavity FTS
    t_coupled_50ke = float(bundle["coupled_summary"]["assumed_common_T_for_50000e_upper"])
    peak_i_08 = float(np.max(rad_08["peak_total_current_A"]))
    dt_cross = 0.01  # 10 ms/pt
    t_ext_50ke = (50000.0 * Q_E / dt_cross - 0.02 * Q_E) / peak_i_08

    cross_override = {
        "rf_ohm": 0.0,
        "e_well": 50000.0,
        "i_dark_A": 0.02 * Q_E,
        "dark_e_per_pt": 0.02 * dt_cross,
        "sigma_dark_shot_e": np.sqrt(0.02 * dt_cross),
        "sigma_tia_e": 3.0,  # 3 e- RMS read noise matching coupled-cavity report
        "sigma_adc_quant_e": 0.0,
    }
    cross_same_source = evaluate_detector_scenario(
        rad_08, bundle, jac_info, q_dc, "continuous", dt_cross, t_coupled_50ke, 16, circuit_override=cross_override
    )
    cross_same_50ke = evaluate_detector_scenario(
        rad_08, bundle, jac_info, q_dc, "continuous", dt_cross, t_ext_50ke, 16, circuit_override=cross_override
    )
    cross_out = {
        "coupled_summary_reference_T": t_coupled_50ke,
        "external_fts_50ke_cap_T": t_ext_50ke,
        "optical_collection_ratio_coupled_over_external": t_ext_50ke / t_coupled_50ke,
        "case1_same_incident_source_budget": cross_same_source,
        "case2_same_50000e_peak_capacity": cross_same_50ke,
    }
    (OUT_DIR / "stage1_cross_scheme_50ke.json").write_text(json.dumps(cross_out, indent=2) + "\n", encoding="utf-8")
    print(f"Saved stage1_cross_scheme_50ke.json (T_ext_50ke={t_ext_50ke:.4e}, SNR5_bins_case1={cross_same_source['bins_snr_rho_ge5_all5']}, case2={cross_same_50ke['bins_snr_rho_ge5_all5']})")

    # 4. Random correlated source (A1) + OPD jitter (C2a) ranking
    rand_rows = evaluate_source_corr_and_jitter(rad_uv, bundle, jac_info, q_dc)
    with (OUT_DIR / "stage1_random_ranking.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rand_rows[0].keys()))
        writer.writeheader()
        writer.writerows(rand_rows)
    print(f"Saved stage1_random_ranking.csv in {time.perf_counter()-started:.2f}s")


if __name__ == "__main__":
    main()
