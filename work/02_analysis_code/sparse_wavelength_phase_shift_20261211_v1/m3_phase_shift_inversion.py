"""Module M3: M-step PZT phase-shifting forward, zero-noise blind closure, and S1-S4 nonlinear MC stress tests."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution, least_squares
from scipy.signal import find_peaks
from scipy.special import j1
from scipy.stats import qmc

from common_baseline import (
    LOWER,
    OUT_DIR,
    PARAM_COLS,
    Q_E,
    SCALE,
    UNIT_TO_REPORT,
    UPPER,
    ComplexCavityModel,
    Port1Radiometry,
    atomic_json,
    detector_circuit_params,
    load_frozen_bundle,
    responsivity_a_per_w,
    score_seven_params,
    uv_si_qe,
)
from monitor import MONITOR  # noqa: E402
from stage1_bias_sweep import air_refractive_index_uv  # noqa: E402
from stage2_noise_generator import LEVELS  # noqa: E402

MC_SEED_BASE = 20261211
DE_SEED = 20261011
DE_POP = 56
DE_GEN = 40
LOCAL_LIMIT = 12


def get_selected_configs() -> dict[str, list[float]]:
    m1_path = OUT_DIR / "m1_band_selection_results.json"
    if not m1_path.is_file():
        raise FileNotFoundError(f"Missing M1 output: {m1_path}")
    m1 = json.loads(m1_path.read_text(encoding="utf-8"))
    cfgs = m1["configs"]
    return {
        "FullUV_Eopt_K10": cfgs["Diel_5050|equal_total_power|20s|FullUV_200_600|K10|e_opt"]["wavelengths_nm"],
        "Opt250_Dopt_K10": cfgs["Diel_5050|equal_total_power|20s|NoDUV_250_600|K10|d_opt"]["wavelengths_nm"],
        "Opt250_Dopt_K15": cfgs["Diel_5050|equal_total_power|20s|NoDUV_250_600|K15|d_opt"]["wavelengths_nm"],
        "NUV300_Dopt_K10": cfgs["Diel_5050|equal_total_power|20s|NUV_300_600|K10|d_opt"]["wavelengths_nm"],
    }


def demodulate_mstep_gls(
    intensities_e: np.ndarray,
    opd_shifts_nm: np.ndarray,
    wavelengths_nm: np.ndarray,
    z_ref_e: np.ndarray,
) -> np.ndarray:
    """
    Generalized linear least squares demodulation for arbitrary M-step PZT OPD shifts.
    intensities_e: (5, K, M)
    opd_shifts_nm: (K, M) or (M,)
    Returns complex ratio r_hat of shape (5, K).
    """
    n_roi, n_k, n_m = intensities_e.shape
    opd_mat = np.broadcast_to(np.asarray(opd_shifts_nm, dtype=float), (n_k, n_m))
    r_hat = np.empty((n_roi, n_k), dtype=np.complex128)
    for k in range(n_k):
        phi = 2.0 * np.pi * opd_mat[k] / wavelengths_nm[k]
        design = np.column_stack([np.ones(n_m), np.cos(phi), np.sin(phi)])  # (M, 3)
        pinv = np.linalg.pinv(design)  # (3, M)
        # coeffs shape: (3, 5)
        coeffs = pinv @ intensities_e[:, k, :].T
        z_est = coeffs[1] + 1j * coeffs[2]
        r_hat[:, k] = z_est / z_ref_e[:, k]
    return r_hat


def simulate_pzt_acquisition(
    wave_nm: np.ndarray,
    theta_true: np.ndarray,
    geometry: dict,
    rad: Port1Radiometry,
    *,
    t_total_s: float,
    budget_mode: str = "equal_total_power",
    pzt_mode: str = "per_channel_4step",
    seed: int = 0,
    zero_noise: bool = False,
    enable_shot_read_noise: bool = True,
    pzt_scale_err: float = 0.0,
    pzt_jitter_nm: float = 0.0,
    lamp_fluct_rms: float = 0.0,
    use_monitor: bool = False,
    b1b_tier: int = 0,
    e2_tier: int = 0,
    b3_tier: int = 0,
    d1_tier: int = 0,
    b2_tier: int = 0,
    linewidth_fwhm_nm: float = 0.0,
) -> dict:
    """
    Simulate physical M-step PZT interferogram frames, optional hardware/model perturbations,
    detector Poisson + TIA + 24-bit ADC quantization, and GLS phase-shift demodulation.
    """
    rng = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, seed]))
    w = np.asarray(wave_nm, dtype=float)
    n_k = len(w)

    if pzt_mode == "per_channel_4step":
        n_m = 4
        opd_nom_nm = np.outer(w / 4.0, np.arange(n_m, dtype=float))  # (K, 4)
    elif pzt_mode == "common_8step":
        n_m = 8
        opd_nom_nm = np.broadcast_to(75.0 * np.arange(n_m, dtype=float), (n_k, n_m)).copy()
    else:
        raise ValueError(f"Unknown pzt_mode: {pzt_mode}")

    dt_step = t_total_s / (n_k * n_m) if pzt_mode == "per_channel_4step" else t_total_s / n_m
    pa_w, pb_w, c_inst_w = rad.channel_powers_W(w, budget_mode=budget_mode, filter_bw_nm=0.3)
    qe = uv_si_qe(w)
    resp = responsivity_a_per_w(w, qe)
    scale_e = dt_step / Q_E

    # Unit-reference cross coefficient (calibrated without sample truth)
    z_ref_e = c_inst_w * resp[None, :] * scale_e  # (5, K) complex

    # Physical sample perturbations (if active)
    cm = ComplexCavityModel(w, geometry)
    rel_k = abs_k = 0.0
    if not zero_noise and b1b_tier > 0:
        rk_val, ak_val = LEVELS["B1b"][b1b_tier]
        rel_k = float(rng.choice((-1.0, 1.0)) * rk_val)
        abs_k = float(ak_val)  # strictly positive +abs_dk with >=0 clamp inside model

    n_air_ratio = None
    if not zero_noise and b3_tier > 0:
        air0 = air_refractive_index_uv(w)
        ppm = float(rng.choice((-1.0, 1.0)) * LEVELS["B3"][b3_tier])
        n_air_ratio = (air0 + ppm * 1e-6) / air0

    centers_nm = None
    if not zero_noise and d1_tier > 0:
        sh_um, sc_val, rot_deg = LEVELS["D1"][d1_tier]
        sh = float(rng.choice((-1.0, 1.0)) * sh_um)
        sc = float(rng.choice((-1.0, 1.0)) * sc_val)
        ang = float(rng.choice((-1.0, 1.0)) * rot_deg)
        th = np.deg2rad(ang)
        rot = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        centers_nm = (1.0 + sc) * (cm.centers @ rot.T) + np.array([sh * 1000.0, -0.5 * sh * 1000.0])

    # Sample cavity drift & vibration (B2a/B2b)
    theta_eff = np.asarray(theta_true, dtype=float).copy()
    vib_sig_L = 0.0
    vib_sig_b = 0.0
    if not zero_noise and b2_tier > 0:
        dl, vl = LEVELS["B2a"][b2_tier]
        db, vb = LEVELS["B2b"][b2_tier]
        theta_eff[0] += float(rng.choice((-1.0, 1.0)) * 0.5 * dl) * 1e-3
        drift_b = float(rng.choice((-1.0, 1.0)) * 0.5 * db)
        theta_eff[1] += drift_b
        theta_eff[2] += drift_b
        vib_sig_L = float(vl)
        vib_sig_b = float(vb)

    rc_true = cm.evaluate_complex(
        theta_eff,
        n_air_ratio=n_air_ratio,
        rel_dk=rel_k,
        abs_dk=abs_k,
        centers_nm=centers_nm,
        linewidth_fwhm_nm=linewidth_fwhm_nm,
    )
    dc_true = cm.evaluate_dc(
        theta_eff,
        n_air_ratio=n_air_ratio,
        rel_dk=rel_k,
        abs_dk=abs_k,
        centers_nm=centers_nm,
    )

    if vib_sig_L > 0.0 or vib_sig_b > 0.0:
        sig_slope = np.tan(np.deg2rad(vib_sig_b))
        c_use = cm.centers if centers_nm is None else centers_nm
        local_sig = np.sqrt(vib_sig_L ** 2 + (c_use[:, 0] * sig_slope) ** 2 + (c_use[:, 1] * sig_slope) ** 2)
        rc_true = rc_true * np.exp(-0.5 * (cm.q[None, :] * local_sig[:, None]) ** 2)

    # Reference mirror smooth reflectivity residual E2 (positive amplitude loss per Stage 2)
    if not zero_noise and e2_tier > 0:
        eps_r = float(LEVELS["E2"][e2_tier])
        u = (w - 400.0) / 200.0
        loss = 1.0 - eps_r * (0.6 * (1.0 - u) + 0.4 * u * u)
        # Reference mirror reflectivity multiplies reference arm field; calibrated ratio divides by loss
        rc_obs_target = rc_true / loss[None, :]
        pb_eff = pb_w * (loss[None, :] ** 2)
    else:
        rc_obs_target = rc_true
        pb_eff = pb_w

    # True PZT OPD shifts (with scale & random jitter in S2/S4)
    if not zero_noise and (pzt_scale_err != 0.0 or pzt_jitter_nm != 0.0):
        scale_sign = float(rng.choice((-1.0, 1.0)))
        opd_true_nm = opd_nom_nm * (1.0 + scale_sign * pzt_scale_err) + rng.normal(0.0, pzt_jitter_nm, opd_nom_nm.shape)
        if pzt_mode == "common_8step":
            # Common physical PZT shares identical jitter per step m across all wavelengths
            jitter_m = rng.normal(0.0, pzt_jitter_nm, n_m)
            opd_true_nm = opd_nom_nm * (1.0 + scale_sign * pzt_scale_err) + jitter_m[None, :]
    else:
        opd_true_nm = opd_nom_nm

    phi_true = 2.0 * np.pi * opd_true_nm / w[:, None]  # (K, M)
    z_true_e = z_ref_e * rc_obs_target  # (5, K)
    dc_mean_e = (pa_w * dc_true + pb_eff) * resp[None, :] * scale_e  # (5, K)
    # 4-step intensity in electrons: (5, K, M)
    frames_e = dc_mean_e[:, :, None] + (z_true_e[:, :, None] * np.exp(-1j * phi_true[None, :, :])).real

    # Millisecond lamp fluctuation (gray + 25% chromatic)
    if not zero_noise and lamp_fluct_rms > 0.0:
        gray = rng.normal(0.0, lamp_fluct_rms, (n_k, n_m))
        color = rng.normal(0.0, MONITOR["color_rms_to_gray_rms"] * lamp_fluct_rms, (n_k, n_m))
        color_w = ((w - 400.0) / 200.0)[:, None]
        frames_e = frames_e * (1.0 + gray[None, :, :] + color[None, :, :] * color_w[None, :, :])

    # Detector chain (shot + TIA + 24-bit ADC)
    i_peak_A = float(np.max(frames_e) / scale_e * 1.15)
    circuit = detector_circuit_params("step", dt_step, 1.0, 24, i_peak_A)
    if circuit["saturated"]:
        raise RuntimeError(f"M3 detector saturated: {circuit}")
    dark_e = 10e-12 * scale_e
    lsb = circuit["e_well"] / (2 ** 24)
    sat_count = 0
    if not zero_noise and enable_shot_read_noise:
        mean_e = np.maximum(frames_e, 0.0) + dark_e
        analog = rng.poisson(mean_e) + rng.normal(0.0, circuit["sigma_tia_e"], frames_e.shape)
        sat_count = int(np.count_nonzero(analog >= circuit["e_well"]))
        frames_e = np.clip(np.rint(analog / lsb), 0, 2 ** 24 - 1) * lsb - dark_e

    # Optional simultaneous power monitor (16-bit, 0.25% tap, 0.2% gain error)
    if not zero_noise and use_monitor and lamp_fluct_rms > 0.0:
        # Broadband pickoff photocurrent from Port_1 illumination
        mon_power_A = 2.4e-6
        mon_circuit = detector_circuit_params(
            "step", dt_step, 1.0, MONITOR["adc_bits"], mon_power_A * 1.2, i_dark_A=MONITOR["dark_current_A"]
        )
        mon_dark_e = MONITOR["dark_current_A"] * scale_e
        mon_lsb = mon_circuit["e_well"] / (2 ** MONITOR["adc_bits"])
        # Monitor averages over source color spectrum (mean color ~ 0.08)
        mon_sig = 1.0 + gray + 0.08 * color
        mon_mean_e = np.maximum(mon_power_A * scale_e * mon_sig, 0.0) + mon_dark_e
        mon_analog = rng.poisson(mon_mean_e) + rng.normal(0.0, mon_circuit["sigma_tia_e"], mon_mean_e.shape)
        mon_codes = np.clip(np.rint(mon_analog / mon_lsb), 0, 2 ** MONITOR["adc_bits"] - 1)
        mon_meas = (mon_codes * mon_lsb - mon_dark_e) / (mon_power_A * scale_e)
        mon_est = 1.0 + (mon_meas - 1.0) * (1.0 + MONITOR["relative_calibration_gain_error"])
        frames_e = frames_e / mon_est[None, :, :]

    # Blind demodulation using NOMINAL phase matrix only (no truth!)
    r_hat = demodulate_mstep_gls(frames_e, opd_nom_nm, w, z_ref_e)

    # Blind noise variance estimate from measured DC mean (average across M frames) & unit ref
    dc_est_e = np.maximum(np.mean(frames_e, axis=-1), 0.0)
    var_step_e2 = dc_est_e + dark_e + circuit["sigma_tia_e"] ** 2 + (lsb ** 2) / 12.0
    if pzt_mode == "per_channel_4step":
        sigma_r = np.sqrt((2.0 / n_m) * var_step_e2) / np.maximum(np.abs(z_ref_e), 1e-30)
    else:
        # Exact GLS noise amplification factor per channel
        sigma_r = np.empty((5, n_k), dtype=float)
        for k in range(n_k):
            phi = 2.0 * np.pi * opd_nom_nm[k] / w[k]
            design = np.column_stack([np.ones(n_m), np.cos(phi), np.sin(phi)])
            cov_b = np.linalg.inv(design.T @ design)
            amp_factor = 0.5 * (cov_b[1, 1] + cov_b[2, 2])
            sigma_r[:, k] = np.sqrt(amp_factor * var_step_e2[:, k]) / np.maximum(np.abs(z_ref_e[:, k]), 1e-30)

    return {
        "wave_nm": w,
        "r_hat": r_hat,
        "sigma_r": sigma_r,
        "saturation_count": sat_count,
        "dt_step_s": dt_step,
        "opd_nom_nm": opd_nom_nm,
        "z_ref_e": z_ref_e,
        "rc_true_clean": cm.evaluate_complex(theta_true, linewidth_fwhm_nm=linewidth_fwhm_nm),
    }


def solve_blind_sparse(
    wave_nm: np.ndarray,
    r_hat: np.ndarray,
    sigma_r: np.ndarray,
    geometry: dict,
    *,
    gap_bounds_um: tuple[float, float] = (90.0, 110.0),
    linewidth_fwhm_nm: float = 0.0,
    film_prior_nm: np.ndarray | None = None,
    film_prior_sigma_nm: float = 0.5,
) -> dict:
    """
    Strictly blind DE + multi-start bounded least-squares inversion on discrete channels.
    Never reads theta_opt or theta_true.
    Returns both OLS and WLS (plus MAP if film_prior_nm is given).
    """
    t0 = time.perf_counter()
    lower = LOWER.copy()
    upper = UPPER.copy()
    lower[0], upper[0] = gap_bounds_um
    lo_s = lower / SCALE
    hi_s = upper / SCALE
    bounds = (lo_s, hi_s)

    model = ComplexCavityModel(wave_nm, geometry)
    inv_sig = 1.0 / np.maximum(sigma_r, 1e-12)
    # Normalize weights to median 1 for numerical stability in WLS
    w_norm = inv_sig / np.median(inv_sig)

    def resid_ols(x_s: np.ndarray) -> np.ndarray:
        diff = model.evaluate_complex(x_s * SCALE, linewidth_fwhm_nm=linewidth_fwhm_nm) - r_hat
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def resid_wls(x_s: np.ndarray) -> np.ndarray:
        diff = (model.evaluate_complex(x_s * SCALE, linewidth_fwhm_nm=linewidth_fwhm_nm) - r_hat) * w_norm
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def energy_wls(x_s: np.ndarray) -> float:
        r = resid_wls(x_s)
        return float(np.mean(r * r))

    # 1) Profile grid (<= 20 nm step across search window to never miss a fringe)
    # Vectorized over gaps per film tuple (beta=0 => disk avg=1, exact match to evaluate_complex)
    span_um = upper[0] - lower[0]
    n_cells = max(int(np.ceil(span_um / 0.02)), 500)
    step_um = span_um / n_cells
    gaps = lower[0] + (np.arange(n_cells) + 0.5) * step_um
    films = qmc.scale(qmc.LatinHypercube(d=4, seed=DE_SEED).random(3), lower[3:], upper[3:])

    rng_init = np.random.default_rng(DE_SEED)
    population = rng_init.uniform(lo_s, hi_s, (DE_POP, 7))
    profile_seeds = []
    dl_arr = np.asarray(linewidth_fwhm_nm, dtype=float)
    has_lw = bool(np.any(dl_arr > 0.0))
    for film in films:
        paths = model._film_paths(tuple(film))
        local_g = 1000.0 * gaps  # (G,)
        phase = np.exp(1j * local_g[:, None] * model.q[None, :])  # (G, W)
        rc_g = np.broadcast_to(paths[0][None, :], phase.shape).astype(np.complex128).copy()
        phase_j = phase.copy()
        if has_lw:
            opd_u = 2.0 * local_g[:, None] * np.sqrt(1.0 - model.transverse[None, :] ** 2)
            coh_sc = (np.pi ** 2 / (4.0 * np.log(2.0))) * ((dl_arr * opd_u / (model.wave[None, :] ** 2)) ** 2)
        for j in range(1, 13):
            term_g = paths[j][None, :] * phase_j
            if has_lw:
                term_g = term_g * np.exp(- (j ** 2) * coh_sc)
            rc_g += term_g
            phase_j *= phase
        # Broadcast across 5 identical ROIs at beta=0
        diff_g = (rc_g[:, None, :] - r_hat[None, :, :]) * w_norm[None, :, :]
        costs = np.mean(diff_g.real ** 2 + diff_g.imag ** 2, axis=(1, 2))
        minima = np.r_[find_peaks(-costs)[0], 0, n_cells - 1]
        order = minima[np.argsort(costs[minima], kind="stable")[:4]]
        for idx in order:
            profile_seeds.append(np.array([gaps[idx], 0.0, 0.0, *film]) / SCALE)
    population[: len(profile_seeds)] = profile_seeds

    # 2) Differential Evolution
    de_res = differential_evolution(
        energy_wls,
        list(zip(lo_s, hi_s)),
        init=population,
        seed=DE_SEED,
        maxiter=DE_GEN,
        tol=1e-8,
        atol=0,
        updating="deferred",
        polish=False,
    )

    # 3) Local search from top distinct-gap DE + profile candidates
    order_de = np.argsort(de_res.population_energies, kind="stable")[:8]
    candidates = [("de", x) for x in de_res.population[order_de]] + [("profile", x) for x in profile_seeds]
    init_rms = [float(np.sqrt(np.mean(resid_wls(x) ** 2))) for _, x in candidates]
    ordered = sorted(zip(candidates, init_rms), key=lambda row: row[1])
    best_de = next(r for r in ordered if r[0][0] == "de")
    best_prof = next(r for r in ordered if r[0][0] == "profile")
    selected = []
    used_bins = set()
    for (src, cand), _ in [best_de, best_prof, *ordered]:
        key = round(float(cand[0] * SCALE[0]), 2)
        if key in used_bins and not (len(selected) == 1 and src == "profile"):
            continue
        used_bins.add(key)
        selected.append((src, cand))
        if len(selected) == LOCAL_LIMIT:
            break

    wls_runs = []
    for src, x0 in selected:
        fit = least_squares(resid_wls, x0, bounds=bounds, max_nfev=200, ftol=1e-10, xtol=1e-10, gtol=1e-10)
        wls_runs.append({
            "source": src,
            "parameters": (fit.x * SCALE).tolist(),
            "rmse": float(np.sqrt(np.mean(fit.fun ** 2))),
            "success": bool(fit.success),
            "status": int(fit.status),
        })
    best_wls = min(wls_runs, key=lambda r: r["rmse"])

    # Also polish OLS from top candidates
    ols_runs = []
    for r in sorted(wls_runs, key=lambda row: row["rmse"])[:4]:
        fit_o = least_squares(
            resid_ols, np.asarray(r["parameters"]) / SCALE, bounds=bounds, max_nfev=200, ftol=1e-10, xtol=1e-10, gtol=1e-10
        )
        ols_runs.append({
            "parameters": (fit_o.x * SCALE).tolist(),
            "rmse": float(np.sqrt(np.mean(fit_o.fun ** 2))),
            "success": bool(fit_o.success),
            "status": int(fit_o.status),
        })
    best_ols = min(ols_runs, key=lambda r: r["rmse"])

    out = {
        "theta_wls": best_wls["parameters"],
        "wls_rmse": best_wls["rmse"],
        "wls_success": best_wls["success"],
        "theta_ols": best_ols["parameters"],
        "ols_rmse": best_ols["rmse"],
        "ols_success": best_ols["success"],
        "de_best": (de_res.x * SCALE).tolist(),
        "seconds": time.perf_counter() - t0,
    }

    if film_prior_nm is not None:
        prior = np.asarray(film_prior_nm, dtype=float)
        # Combine statistical shot/read sigma with realistic 1% unmodeled systematic uncertainty floor
        # so the 0.5 nm film prior has meaningful Bayesian regularization weight rather than being overwhelmed by 1e-6 statistical sigma.
        inv_sig_map = 1.0 / np.hypot(sigma_r, 0.01)

        def resid_map(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE
            diff = (model.evaluate_complex(p, linewidth_fwhm_nm=linewidth_fwhm_nm) - r_hat) * inv_sig_map
            prior_res = (p[3:] - prior) / film_prior_sigma_nm
            return np.concatenate([diff.real.ravel(), diff.imag.ravel(), prior_res])

        # Also initialize from prior-informed seed + WLS best
        x_prior_seed = np.asarray(best_wls["parameters"], dtype=float)
        x_prior_seed[3:] = np.clip(prior, lower[3:] + 0.01, upper[3:] - 0.01)
        map_runs = []
        for x_st in (np.asarray(best_wls["parameters"]) / SCALE, x_prior_seed / SCALE):
            fit_m = least_squares(resid_map, x_st, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10)
            map_runs.append({
                "parameters": (fit_m.x * SCALE).tolist(),
                "chi2": float(np.sum(fit_m.fun ** 2)),
                "success": bool(fit_m.success),
            })
        best_map = min(map_runs, key=lambda r: r["chi2"])
        out["theta_map"] = best_map["parameters"]
        out["map_success"] = best_map["success"]

    return out


def verify_zero_noise_closures(configs: dict[str, list[float]], geometry: dict, theta_opt: np.ndarray) -> dict:
    """L2 check: <1e-12 demodulation closure + <1e-3 nm blind global inversion on +-10um and +-50um."""
    rad = Port1Radiometry("Diel_5050")
    results = {}
    for cfg_name, wls in configs.items():
        w = np.asarray(wls, dtype=float)
        # 1) Check demodulation closure for both per-channel 4-step and common-PZT 8-step GLS
        demod_err = {}
        for pzt_m in ("per_channel_4step", "common_8step"):
            acq = simulate_pzt_acquisition(w, theta_opt, geometry, rad, t_total_s=20.0, pzt_mode=pzt_m, zero_noise=True)
            demod_err[pzt_m] = float(np.max(np.abs(acq["r_hat"] - acq["rc_true_clean"])))
            if demod_err[pzt_m] >= 1e-12:
                raise AssertionError(f"Zero-noise demod closure failed for {cfg_name} {pzt_m}: {demod_err[pzt_m]}")

        # 2) Blind global solve on +-10 um ([90, 110] um) and +-50 um ([50, 150] um)
        acq0 = simulate_pzt_acquisition(w, theta_opt, geometry, rad, t_total_s=20.0, pzt_mode="per_channel_4step", zero_noise=True)
        blind_10 = solve_blind_sparse(w, acq0["r_hat"], acq0["sigma_r"], geometry, gap_bounds_um=(90.0, 110.0))
        sc_10 = score_seven_params(np.asarray(blind_10["theta_wls"]), theta_opt)
        blind_50 = solve_blind_sparse(w, acq0["r_hat"], acq0["sigma_r"], geometry, gap_bounds_um=(50.0, 150.0))
        sc_50 = score_seven_params(np.asarray(blind_50["theta_wls"]), theta_opt)

        # Also verify common_8step blind inversion on +-10 um
        acq_8 = simulate_pzt_acquisition(w, theta_opt, geometry, rad, t_total_s=20.0, pzt_mode="common_8step", zero_noise=True)
        blind_8 = solve_blind_sparse(w, acq_8["r_hat"], acq_8["sigma_r"], geometry, gap_bounds_um=(90.0, 110.0))
        sc_8 = score_seven_params(np.asarray(blind_8["theta_wls"]), theta_opt)

        for label, sc in (("span_pm10um", sc_10), ("span_pm50um", sc_50), ("common8_pm10um", sc_8)):
            max_film = max(sc["abs_error"][c] for c in ("HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm"))
            if sc["abs_error"]["gap_nm"] >= 1e-3 or max_film >= 1e-4:
                raise AssertionError(f"Zero-noise blind closure failed for {cfg_name} {label}: gap={sc['abs_error']['gap_nm']}, film={max_film}")

        results[cfg_name] = {
            "demod_closure_max_abs": demod_err,
            "pm10um_abs_err": sc_10["abs_error"],
            "pm50um_abs_err": sc_50["abs_error"],
            "common8_pm10um_abs_err": sc_8["abs_error"],
            "seconds_pm10um": blind_10["seconds"],
            "seconds_pm50um": blind_50["seconds"],
        }
        print(
            f"[ZERO] {cfg_name:16s}: demod_4={demod_err['per_channel_4step']:.2e}, "
            f"demod_8={demod_err['common_8step']:.2e}, "
            f"pm10um dL={sc_10['abs_error']['gap_nm']:.2e} nm, "
            f"pm50um dL={sc_50['abs_error']['gap_nm']:.2e} nm"
        )
    return results


def build_mc_tasks(configs: dict[str, list[float]]) -> list[dict]:
    scenarios = [
        ("S1_high_1s", dict(t_total_s=1.0, budget_mode="equal_total_power")),
        ("S1_low_filt_20s", dict(t_total_s=20.0, budget_mode="filtered_eq99x")),
        ("S2_pzt_unmon", dict(t_total_s=1.0, budget_mode="equal_total_power", pzt_scale_err=0.01, pzt_jitter_nm=1.0, lamp_fluct_rms=0.0015, use_monitor=False)),
        ("S2_pzt_mon", dict(t_total_s=1.0, budget_mode="equal_total_power", pzt_scale_err=0.01, pzt_jitter_nm=1.0, lamp_fluct_rms=0.0015, use_monitor=True)),
        ("S3_B1b_T1", dict(t_total_s=1.0, budget_mode="equal_total_power", b1b_tier=1)),
        ("S3_B1b_T2", dict(t_total_s=1.0, budget_mode="equal_total_power", b1b_tier=2)),
        ("S3_E2_T1", dict(t_total_s=1.0, budget_mode="equal_total_power", e2_tier=1)),
        ("S3_E2_T2", dict(t_total_s=1.0, budget_mode="equal_total_power", e2_tier=2)),
        ("S3_B1b_E2_T1", dict(t_total_s=1.0, budget_mode="equal_total_power", b1b_tier=1, e2_tier=1)),
        ("S3_B1b_E2_T2", dict(t_total_s=1.0, budget_mode="equal_total_power", b1b_tier=2, e2_tier=2)),
        ("S4_ALL_free", dict(t_total_s=1.0, budget_mode="equal_total_power", pzt_scale_err=0.01, pzt_jitter_nm=1.0, lamp_fluct_rms=0.0015, use_monitor=True, b1b_tier=1, e2_tier=1, b3_tier=1, d1_tier=1, b2_tier=1, with_prior=False)),
        ("S4_ALL_prior", dict(t_total_s=1.0, budget_mode="equal_total_power", pzt_scale_err=0.01, pzt_jitter_nm=1.0, lamp_fluct_rms=0.0015, use_monitor=True, b1b_tier=1, e2_tier=1, b3_tier=1, d1_tier=1, b2_tier=1, with_prior=True)),
    ]
    tasks = []
    for cfg_name, wls in configs.items():
        for sc_name, kw in scenarios:
            for seed in range(10):
                tasks.append({"config": cfg_name, "wavelengths_nm": wls, "scenario": sc_name, "seed": seed, "kwargs": kw})
    return tasks


_WORKER_BUNDLE = None
_WORKER_RAD = None


def _init_worker() -> None:
    global _WORKER_BUNDLE, _WORKER_RAD
    _WORKER_BUNDLE = load_frozen_bundle()
    _WORKER_RAD = Port1Radiometry("Diel_5050")


def _run_one_task(task: dict) -> dict:
    theta_opt = _WORKER_BUNDLE["theta_opt"]
    geometry = _WORKER_BUNDLE["geometry"]
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    kw = dict(task["kwargs"])
    with_prior = kw.pop("with_prior", False)

    acq = simulate_pzt_acquisition(w, theta_opt, geometry, _WORKER_RAD, seed=task["seed"], **kw)
    prior_nm = None
    if with_prior:
        rng_p = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 9999, task["seed"]]))
        prior_nm = theta_opt[3:] + rng_p.normal(0.0, 0.5, 4)

    sol = solve_blind_sparse(w, acq["r_hat"], acq["sigma_r"], geometry, gap_bounds_um=(90.0, 110.0), film_prior_nm=prior_nm, film_prior_sigma_nm=0.5)
    est_key = "theta_map" if with_prior else "theta_wls"
    sc_wls = score_seven_params(np.asarray(sol[est_key]), theta_opt)
    sc_ols = score_seven_params(np.asarray(sol["theta_ols"]), theta_opt)
    return {
        "config": task["config"],
        "scenario": task["scenario"],
        "seed": task["seed"],
        "saturation_count": acq["saturation_count"],
        "seconds": sol["seconds"],
        "wls_success": sol["wls_success"],
        "ols_success": sol["ols_success"],
        "wls_score": sc_wls,
        "ols_score": sc_ols,
        "theta_wls_est": sol[est_key],
        "theta_ols_est": sol["theta_ols"],
    }


def summarize_mc(records: list[dict]) -> tuple[pd.DataFrame, list[dict]]:
    rows_csv = []
    for r in records:
        for solver_tag, sc_key in (("primary_wls_or_map", "wls_score"), ("ols", "ols_score")):
            sc = r[sc_key]
            rows_csv.append({
                "config": r["config"],
                "scenario": r["scenario"],
                "seed": r["seed"],
                "solver": solver_tag,
                "saturation_count": r["saturation_count"],
                "boundary_hit": sc["boundary_hit"],
                "film_bound_PSS": sc["film_bound_PSS"],
                "fringe_skip": sc["fringe_skip"],
                "strict_pass": sc["strict_pass"],
                "legacy_pass": sc["legacy_pass"],
                **{f"abs_{c}": sc["abs_error"][c] for c in PARAM_COLS},
                **{f"signed_{c}": sc["signed_error"][c] for c in PARAM_COLS},
            })
    df = pd.DataFrame(rows_csv)

    groups = []
    for (cfg, sc_name, solver_tag), grp in df.groupby(["config", "scenario", "solver"], sort=False):
        groups.append({
            "config": cfg,
            "scenario": sc_name,
            "solver": solver_tag,
            "n": int(len(grp)),
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "PSS_abs_q95_nm": float(np.quantile(grp["abs_PSS_nm"], 0.95)),
            "HSQ_abs_median_nm": float(grp["abs_HSQ_nm"].median()),
            "beta_max_median_deg": float(np.maximum(grp["abs_beta_x_deg"], grp["abs_beta_y_deg"]).median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "boundary_hit_rate": float(grp["boundary_hit"].mean()),
            "pss_bound_rate": float(grp["film_bound_PSS"].mean()),
            "strict_pass_rate": float(grp["strict_pass"].mean()),
            "legacy_pass_rate": float(grp["legacy_pass"].mean()),
        })
    return df, groups


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--zero-only", action="store_true")
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep parallel workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bundle = load_frozen_bundle()
    configs = get_selected_configs()

    zero_res = verify_zero_noise_closures(configs, bundle["geometry"], bundle["theta_opt"])
    atomic_json(OUT_DIR / "m3_zero_noise_closure.json", zero_res)
    if args.zero_only:
        return

    tasks = build_mc_tasks(configs)
    print(f"Launching {len(tasks)} MC blind inversions across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker) as pool:
        records = list(pool.map(_run_one_task, tasks, chunksize=4))

    df_cases, groups = summarize_mc(records)
    df_cases.to_csv(OUT_DIR / "m3_mc_all_cases.csv", index=False)
    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "configs": configs,
        "total_tasks": len(tasks),
        "max_saturation_count": int(max(r["saturation_count"] for r in records)),
        "groups": groups,
    }
    atomic_json(OUT_DIR / "m3_mc_summary.json", summary)
    print(f"M3 completed in {summary['elapsed_s']:.2f} s; max saturation={summary['max_saturation_count']}")
    for g in groups:
        if g["solver"] == "primary_wls_or_map":
            print(
                f"  {g['config']:16s} | {g['scenario']:16s} | med_dL={g['gap_abs_median_nm']:7.3f} | "
                f"q95_dL={g['gap_abs_q95_nm']:8.3f} | skip={g['fringe_skip_rate']*100:4.0f}% | "
                f"PSS_bnd={g['pss_bound_rate']*100:4.0f}% | strict={g['strict_pass_rate']*100:4.0f}% | legacy={g['legacy_pass_rate']*100:4.0f}%"
            )


if __name__ == "__main__":
    main()
