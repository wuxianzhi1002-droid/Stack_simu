"""V4 forward PZT simulator (with hysteresis & creep) and tilt-invariant 8P blind solver + 2x2 ablation."""
from __future__ import annotations

import os
import sys
import time

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
from scipy.optimize import differential_evolution, least_squares
from scipy.signal import find_peaks
from scipy.special import j1
from scipy.stats import qmc

from common_baseline_v4 import (
    LOWER_8P,
    Q_E,
    SCALE_8P,
    UPPER_8P,
    ComplexCavityModel8P,
    Port1Radiometry,
    c79_group_index,
    c79_refractive_index,
    coherence_envelope,
    detector_circuit_params,
    responsivity_a_per_w,
    rf_slab_effective_reflection,
    uv_si_qe,
)
from lineshape_and_forward_v3 import (  # noqa: E402
    DE_GEN,
    DE_POP,
    DE_SEED,
    LOCAL_LIMIT,
    MC_SEED_BASE,
    demodulate_mstep_gls,
    lineshape_quadrature_grid,
)
from monitor import MONITOR  # noqa: E402
from stage1_bias_sweep import air_refractive_index_uv  # noqa: E402
from stage2_noise_generator import LEVELS  # noqa: E402


def simulate_pzt_acquisition_v4(
    wave_nm: np.ndarray,
    theta_true: np.ndarray,
    geometry: dict,
    rad: Port1Radiometry,
    *,
    t_total_s: float = 1.0,
    budget_mode: str = "equal_total_power",
    filter_bw_nm: float = 0.05,
    eta_mono: float = 1.0,
    pzt_mode: str = "per_channel_4step",
    seed: int = 0,
    zero_noise: bool = False,
    enable_shot_read_noise: bool = True,
    pzt_scale_err: float = 0.002,
    pzt_jitter_nm: float = 0.2,
    pzt_hyst_rel: float = 0.0,
    pzt_creep_nm: float = 0.0,
    lamp_fluct_rms: float = 0.0015,
    use_monitor: bool = True,
    monitor_gain_err: float | None = None,
    monitor_color_coeff: float = 0.08,
    b1b_tier: int = 1,
    e2_tier: int = 1,
    b3_tier: int = 1,
    b3_mode: str = "common_air",
    d1_tier: int = 1,
    b2_tier: int = 1,
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    lineshape: str = "Gaussian",
    wl_offset_nm: float | np.ndarray = 0.0,
    speckle_complex_rms: float = 0.0,
    include_rf_top: bool = True,
    r_top_mode: str = "diel_ar_0p5pct",
    delta_T_K: float = 0.0,
    delta_d_rf_nm: float = 0.0,
    use_spectral_integral: bool = True,
    grid_refine: int = 1,
) -> dict:
    """
    First-principles M-step PZT physical acquisition simulator (Verification B v4):
    Preserves v3 spectral-integral RF-window + S1-S4 hardware chain and adds explicit
    quadratic PZT hysteresis delta_hyst(u) = 4 * h_rel * u * (1 - u) * OPD_max
    and logarithmic step-to-step creep delta_creep(m) = c_nm * ln(1 + m).
    """
    rng = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, seed]))
    w_nom = np.asarray(wave_nm, dtype=float)
    wl_off = np.broadcast_to(np.asarray(wl_offset_nm, dtype=float), w_nom.shape)
    w_true = w_nom + wl_off
    n_k = len(w_nom)

    p_true = np.asarray(theta_true, dtype=float)
    if p_true.shape[0] == 7:
        p_true8 = np.append(p_true, 0.0)
    elif p_true.shape[0] == 8:
        p_true8 = p_true.copy()
    else:
        raise ValueError(f"Expected 7 or 8 parameters, got {p_true.shape[0]}")

    if pzt_mode == "per_channel_4step":
        n_m = 4
        opd_nom_nm = np.outer(w_nom / 4.0, np.arange(n_m, dtype=float))
    elif pzt_mode == "common_8step":
        n_m = 8
        opd_nom_nm = np.broadcast_to(75.0 * np.arange(n_m, dtype=float), (n_k, n_m)).copy()
    else:
        raise ValueError(f"Unknown pzt_mode: {pzt_mode}")

    dt_step = t_total_s / (n_k * n_m) if pzt_mode == "per_channel_4step" else t_total_s / n_m
    scale_e = dt_step / Q_E

    _, _, c_nom_w = rad.channel_powers_W(
        w_nom, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm, eta_mono=eta_mono
    )
    resp_nom = responsivity_a_per_w(w_nom, uv_si_qe(w_nom))
    z_ref_nom_e = c_nom_w * resp_nom[None, :] * scale_e

    if np.all(wl_off == 0.0):
        pa_w, pb_w, c_true_w = rad.channel_powers_W(
            w_nom, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm, eta_mono=eta_mono
        )
        resp_true = resp_nom
    else:
        pa_w, pb_w, c_true_w = rad.channel_powers_W(
            w_true, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm, eta_mono=eta_mono
        )
        resp_true = responsivity_a_per_w(w_true, uv_si_qe(w_true))
    z_ref_true_e = c_true_w * resp_true[None, :] * scale_e

    cm_nom = ComplexCavityModel8P(w_nom, geometry)
    rel_k = abs_k = 0.0
    if not zero_noise and b1b_tier > 0:
        rk_val, ak_val = LEVELS["B1b"][b1b_tier]
        rel_k = float(rng.choice((-1.0, 1.0)) * rk_val)
        abs_k = float(ak_val)

    ppm_cav = ppm_ref = 0.0
    if not zero_noise and b3_tier > 0:
        ppm_cav = float(rng.choice((-1.0, 1.0)) * LEVELS["B3"][b3_tier])
        if b3_mode == "common_air":
            ppm_ref = ppm_cav
        elif b3_mode == "cav_only":
            ppm_ref = 0.0
        elif b3_mode == "independent":
            ppm_ref = float(rng.choice((-1.0, 1.0)) * LEVELS["B3"][b3_tier])
        else:
            raise ValueError(f"Unknown b3_mode: {b3_mode}")

    centers_nm = None
    if not zero_noise and d1_tier > 0:
        sh_um, sc_val, rot_deg = LEVELS["D1"][d1_tier]
        sh = float(rng.choice((-1.0, 1.0)) * sh_um)
        sc = float(rng.choice((-1.0, 1.0)) * sc_val)
        ang = float(rng.choice((-1.0, 1.0)) * rot_deg)
        th = np.deg2rad(ang)
        rot = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        centers_nm = (1.0 + sc) * (cm_nom.centers @ rot.T) + np.array([sh * 1000.0, -0.5 * sh * 1000.0])

    theta_eff = p_true8.copy()
    vib_sig_L = vib_sig_b = 0.0
    if not zero_noise and b2_tier > 0:
        dl_b2, vl = LEVELS["B2a"][b2_tier]
        db, vb = LEVELS["B2b"][b2_tier]
        theta_eff[0] += float(rng.choice((-1.0, 1.0)) * 0.5 * dl_b2) * 1e-3
        drift_b = float(rng.choice((-1.0, 1.0)) * 0.5 * db)
        theta_eff[1] += drift_b
        theta_eff[2] += drift_b
        vib_sig_L = float(vl)
        vib_sig_b = float(vb)

    if not zero_noise and e2_tier > 0:
        eps_r = float(LEVELS["E2"][e2_tier])
        u_e = (w_true - 400.0) / 200.0
        loss = 1.0 - eps_r * (0.6 * (1.0 - u_e) + 0.4 * u_e * u_e)
    else:
        loss = np.ones_like(w_true)

    opd_true_nm = opd_nom_nm.copy()
    if not zero_noise and (pzt_scale_err != 0.0 or pzt_jitter_nm != 0.0):
        scale_sign = float(rng.choice((-1.0, 1.0)))
        if pzt_mode == "common_8step":
            jitter_m = rng.normal(0.0, pzt_jitter_nm, n_m)
            opd_true_nm = opd_true_nm * (1.0 + scale_sign * pzt_scale_err) + jitter_m[None, :]
        else:
            opd_true_nm = opd_true_nm * (1.0 + scale_sign * pzt_scale_err) + rng.normal(
                0.0, pzt_jitter_nm, opd_nom_nm.shape
            )

    # Explicit quadratic hysteresis & logarithmic creep injection (always active when nonzero)
    if pzt_hyst_rel != 0.0:
        u_m = np.arange(n_m, dtype=float) / max(n_m - 1, 1)
        opd_max_nm = opd_nom_nm[:, -1:]
        delta_hyst_nm = 4.0 * float(pzt_hyst_rel) * (u_m * (1.0 - u_m))[None, :] * opd_max_nm
        opd_true_nm = opd_true_nm + delta_hyst_nm
    if pzt_creep_nm != 0.0:
        m_idx = np.arange(n_m, dtype=float)
        delta_creep_nm = (float(pzt_creep_nm) * np.log1p(m_idx))[None, :]
        opd_true_nm = opd_true_nm + delta_creep_nm

    has_vib = (vib_sig_L > 0.0) or (vib_sig_b > 0.0)
    if has_vib:
        sig_slope = np.tan(np.deg2rad(vib_sig_b))
        c_use = cm_nom.centers if centers_nm is None else centers_nm
        local_sig = np.sqrt(vib_sig_L ** 2 + (c_use[:, 0] * sig_slope) ** 2 + (c_use[:, 1] * sig_slope) ** 2)
    else:
        local_sig = None

    if not zero_noise and speckle_complex_rms > 0.0:
        sp_sig = speckle_complex_rms / np.sqrt(2.0)
        speckle_factor = (1.0 + rng.normal(0.0, sp_sig, (5, n_k))) + 1j * rng.normal(0.0, sp_sig, (5, n_k))
    else:
        speckle_factor = np.ones((5, n_k), dtype=np.complex128)

    dl_arr = np.broadcast_to(np.asarray(linewidth_fwhm_nm, dtype=float), w_true.shape)
    dz_nm = 1000.0 * theta_eff[7]

    frames_e = np.empty((5, n_k, n_m), dtype=float)
    pb_eff = pb_w * (loss[None, :] ** 2)

    if use_spectral_integral and (np.any(dl_arr > 0.0) or include_rf_top or lineshape != "Gaussian"):
        for k in range(n_k):
            wl0 = float(w_true[k])
            dl_k = float(dl_arr[k]) if float(dl_arr[k]) > 0.0 else 1e-4
            opd_rf_max = 2.0 * float(c79_group_index(np.array([wl0]))[0]) * 3.0e6 if include_rf_top else 0.0
            opd_cav_max = 4.0 * theta_eff[0] * 1000.0 + 2.0 * abs(theta_eff[7]) * 1000.0
            lam, wt = lineshape_quadrature_grid(
                wl0,
                dl_k,
                lineshape=lineshape,
                max_opd_nm=max(opd_rf_max, opd_cav_max, 200_000.0),
                grid_refine=grid_refine,
            )

            n_air_cav = None
            n_air_ref = np.ones_like(lam)
            if ppm_cav != 0.0 or ppm_ref != 0.0:
                air0 = air_refractive_index_uv(lam)
                if ppm_cav != 0.0:
                    n_air_cav = (air0 + ppm_cav * 1e-6) / air0
                if ppm_ref != 0.0:
                    n_air_ref = (air0 + ppm_ref * 1e-6) / air0

            cm_q = ComplexCavityModel8P(lam, geometry, centers_nm=centers_nm)
            rc_q = cm_q.evaluate_complex(
                theta_eff[:7],
                n_air_ratio_cav=n_air_cav,
                rel_dk=rel_k,
                abs_dk=abs_k,
                linewidth_fwhm_nm=0.0,
            )
            dc_cav_q = cm_q.evaluate_dc(
                theta_eff[:7],
                n_air_ratio_cav=n_air_cav,
                rel_dk=rel_k,
                abs_dk=abs_k,
            )
            if has_vib:
                vib_fac = np.exp(-0.5 * (cm_q.q[None, :] * local_sig[:, None]) ** 2)
                rc_q = rc_q * vib_fac

            if include_rf_top:
                r_tot_q = rf_slab_effective_reflection(
                    lam, rc_q, r_top_mode=r_top_mode, delta_T_K=delta_T_K, delta_d_rf_nm=delta_d_rf_nm
                )
                n0_rf = float(c79_refractive_index(np.array([wl0]))[0])
                r_top0_sq = (
                    0.005
                    if r_top_mode == "diel_ar_0p5pct"
                    else (0.001 if r_top_mode == "ultra_ar_0p1pct" else ((1.0 - n0_rf) / (1.0 + n0_rf)) ** 2)
                )
                r_tot_norm = r_tot_q / (1.0 - r_top0_sq)
                dc_tot_q = np.abs(r_tot_norm) ** 2 + np.maximum(dc_cav_q - np.abs(rc_q) ** 2, 0.0)
            else:
                r_tot_norm = rc_q
                dc_tot_q = dc_cav_q

            dc_mean_spec_k = np.trapz(dc_tot_q * wt[None, :], lam, axis=1) * (np.abs(speckle_factor[:, k]) ** 2)
            dc_mean_e_k = (pa_w[:, k] * dc_mean_spec_k + pb_eff[:, k]) * resp_true[k] * scale_e

            r_cal_k = (r_tot_norm / loss[k]) * speckle_factor[:, k, None]
            ref_dz_lam = np.exp(-1j * 4.0 * np.pi * n_air_ref * dz_nm / lam)
            phi_m_lam = 2.0 * np.pi * opd_true_nm[k, :, None] / lam[None, :]
            field_arm = z_ref_true_e[:, k, None] * r_cal_k * ref_dz_lam[None, :]
            integrand = (field_arm[:, None, :] * np.exp(-1j * phi_m_lam)[None, :, :]).real
            ac_e_k = np.trapz(integrand * wt[None, None, :], lam, axis=2)
            frames_e[:, k, :] = dc_mean_e_k[:, None] + ac_e_k
    else:
        raise ValueError("v4 requires use_spectral_integral=True for physical fidelity")

    if not zero_noise and lamp_fluct_rms > 0.0:
        gray = rng.normal(0.0, lamp_fluct_rms, (n_k, n_m))
        color = rng.normal(0.0, MONITOR["color_rms_to_gray_rms"] * lamp_fluct_rms, (n_k, n_m))
        color_w = ((w_true - 400.0) / 200.0)[:, None]
        frames_e = frames_e * np.maximum(1.0 + gray[None, :, :] + color[None, :, :] * color_w[None, :, :], 0.05)

    i_peak_A = float(np.max(frames_e) / scale_e * 1.15)
    circuit = detector_circuit_params("step", dt_step, 1.0, 24, max(i_peak_A, 1e-12))
    if circuit["saturated"]:
        raise RuntimeError(f"V4 detector saturated: {circuit}")
    dark_e = 10e-12 * scale_e
    lsb = circuit["e_well"] / (2 ** 24)
    sat_count = 0
    if not zero_noise and enable_shot_read_noise:
        mean_e = np.maximum(frames_e, 0.0) + dark_e
        analog = rng.poisson(mean_e) + rng.normal(0.0, circuit["sigma_tia_e"], frames_e.shape)
        sat_count = int(np.count_nonzero(analog >= circuit["e_well"]))
        frames_e = np.clip(np.rint(analog / lsb), 0, 2 ** 24 - 1) * lsb - dark_e

    if not zero_noise and use_monitor and lamp_fluct_rms > 0.0:
        mon_power_A = 2.4e-6
        mon_circuit = detector_circuit_params(
            "step", dt_step, 1.0, MONITOR["adc_bits"], mon_power_A * 1.2, i_dark_A=MONITOR["dark_current_A"]
        )
        mon_dark_e = MONITOR["dark_current_A"] * scale_e
        mon_lsb = mon_circuit["e_well"] / (2 ** MONITOR["adc_bits"])
        mon_sig = 1.0 + gray + monitor_color_coeff * color
        mon_mean_e = np.maximum(mon_power_A * scale_e * mon_sig, 0.0) + mon_dark_e
        mon_analog = rng.poisson(mon_mean_e) + rng.normal(0.0, mon_circuit["sigma_tia_e"], mon_mean_e.shape)
        mon_codes = np.clip(np.rint(mon_analog / mon_lsb), 0, 2 ** MONITOR["adc_bits"] - 1)
        mon_meas = (mon_codes * mon_lsb - mon_dark_e) / (mon_power_A * scale_e)
        g_err = MONITOR["relative_calibration_gain_error"] if monitor_gain_err is None else float(monitor_gain_err)
        mon_est = np.maximum(1.0 + (mon_meas - 1.0) * (1.0 + g_err), 0.1)
        frames_e = frames_e / mon_est[None, :, :]

    r_hat = demodulate_mstep_gls(frames_e, opd_nom_nm, w_nom, z_ref_nom_e)
    dc_est_e = np.maximum(np.mean(frames_e, axis=-1), 0.0)
    var_step_e2 = dc_est_e + dark_e + circuit["sigma_tia_e"] ** 2 + (lsb ** 2) / 12.0
    sigma_r = np.sqrt((2.0 / n_m) * var_step_e2) / np.maximum(np.abs(z_ref_nom_e), 1e-30)

    return {
        "wave_nm": w_nom,
        "r_hat": r_hat,
        "sigma_r": sigma_r,
        "saturation_count": sat_count,
        "dt_step_s": dt_step,
        "circuit": circuit,
        "opd_nom_nm": opd_nom_nm,
        "opd_true_nm": opd_true_nm,
    }


def _select_best_converged(runs: list[dict], metric_key: str) -> tuple[dict, bool]:
    converged = [r for r in runs if r["success"]]
    if converged:
        return min(converged, key=lambda r: r[metric_key]), False
    return min(runs, key=lambda r: r[metric_key]), True


def _eval_axis_pair_sweep(
    model: ComplexCavityModel8P,
    paths: list[np.ndarray],
    gap_um: float,
    dz_um: float,
    betas_deg: np.ndarray,
    centers_axis_nm: np.ndarray,
    dl_arr: np.ndarray,
    lineshape_model: str,
) -> np.ndarray:
    """Fast vectorized evaluation of ROIs on one tilt axis (centers shape (2,)) across beta grid (B,)."""
    slopes = np.tan(np.deg2rad(betas_deg))  # (B,)
    local = 1000.0 * gap_um + slopes[:, None] * centers_axis_nm[None, :]  # (B, 2)
    rad = model.radius_nm * np.abs(slopes)  # (B,)
    ref_phase = np.exp(-1j * (1000.0 * dz_um) * model.q_ref)  # (W,)
    has_lw = bool(np.any(dl_arr > 0.0))

    if has_lw:
        gamma_0 = coherence_envelope(lineshape_model, dl_arr, model.wave, np.full_like(model.wave, -2000.0 * dz_um))
        rc = (paths[0] * gamma_0 * ref_phase)[None, None, :]
        rc = np.broadcast_to(rc, (len(betas_deg), 2, len(model.wave))).astype(np.complex128).copy()
        opd_unit = 2.0 * local[:, :, None] * model.cos_cav[None, None, :]
    else:
        rc = np.broadcast_to(
            (paths[0] * ref_phase)[None, None, :], (len(betas_deg), 2, len(model.wave))
        ).astype(np.complex128).copy()

    phase = np.exp(1j * local[:, :, None] * model.q[None, None, :])
    phase_j = phase.copy()
    for j in range(1, 13):
        z = j * model.q[None, :] * rad[:, None]  # (B, W)
        avg = np.ones_like(z)
        np.divide(2.0 * j1(z), z, out=avg, where=np.abs(z) > 1e-14)
        term = paths[j][None, None, :] * avg[:, None, :] * phase_j * ref_phase[None, None, :]
        if has_lw:
            opd_j = j * opd_unit - 2000.0 * dz_um
            term = term * coherence_envelope(lineshape_model, dl_arr, model.wave[None, None, :], opd_j)
        rc += term
        phase_j *= phase
    return rc


def _roi0_and_tilt_scan_seeds(
    model: ComplexCavityModel8P,
    r_hat: np.ndarray,
    w_norm: np.ndarray,
    lower: np.ndarray,
    upper: np.ndarray,
    films: np.ndarray,
    dl_arr: np.ndarray,
    lineshape_model: str,
    *,
    n_L: int = 1600,
    n_dz: int = 1600,
    n_pick_L: int = 30,
    n_tilt_eval: int = 24,
) -> list[tuple[float, np.ndarray]]:
    """
    Strictly blind, tilt-invariant coarse seeding:
      1) Scan L0 on ROI 0 (center=(0,0), independent of beta_x, beta_y).
      2) Scan dz_arm on ROI 0 complex phasor.
      3) Vectorized separable 1D scans for beta_x on ROIs {1,2} and beta_y on ROIs {3,4}.
    """
    span_L = upper[0] - lower[0]
    gaps = lower[0] + (np.arange(n_L) + 0.5) * (span_L / n_L)
    span_dz = upper[7] - lower[7]
    dzs = lower[7] + (np.arange(n_dz) + 0.5) * (span_dz / n_dz)
    has_lw = bool(np.any(dl_arr > 0.0))

    rhat0 = r_hat[0]
    w2_0 = w_norm[0] ** 2
    r2_hat0 = rhat0.real ** 2 + rhat0.imag ** 2
    r2_hat0_c = r2_hat0 - np.mean(r2_hat0)
    c0_0 = float(np.sum(w2_0 * r2_hat0))
    w2_r0_conj = np.conj(w2_0 * rhat0)
    phasor_dz = np.exp(-1j * (1000.0 * dzs[:, None] * model.q_ref[None, :]))

    all_raw = np.empty((len(films), n_L), dtype=float)
    all_ctr = np.empty((len(films), n_L), dtype=float)
    all_rc = []
    all_paths = []
    local_g = 1000.0 * gaps
    phase_base = np.exp(1j * local_g[:, None] * model.q[None, :])
    opd_u = 2.0 * local_g[:, None] * model.cos_cav[None, :]
    gammas = (
        [coherence_envelope(lineshape_model, dl_arr, model.wave[None, :], j * opd_u) for j in range(1, 13)]
        if has_lw
        else None
    )

    for fi, film in enumerate(films):
        paths = model._film_paths(tuple(film))
        all_paths.append(paths)
        rc_g = np.broadcast_to(paths[0][None, :], phase_base.shape).astype(np.complex128).copy()
        pj = phase_base.copy()
        for j in range(1, 13):
            term = paths[j][None, :] * pj
            if has_lw:
                term = term * gammas[j - 1]
            rc_g += term
            pj *= phase_base
        all_rc.append(rc_g)
        r2_g = rc_g.real ** 2 + rc_g.imag ** 2
        r2_g_c = r2_g - np.mean(r2_g, axis=1, keepdims=True)
        all_raw[fi] = np.mean(((r2_g - r2_hat0[None, :]) * w_norm[0][None, :]) ** 2, axis=1)
        all_ctr[fi] = np.mean(((r2_g_c - r2_hat0_c[None, :]) * w_norm[0][None, :]) ** 2, axis=1)

    chosen = []
    seen_bins = set()
    for arr in (all_raw, all_ctr):
        bf = np.argmin(arr, axis=0)
        pc = arr[bf, np.arange(n_L)]
        mins = np.r_[find_peaks(-pc)[0], 0, n_L - 1]
        picked = 0
        for idx in mins[np.argsort(pc[mins], kind="stable")]:
            bk = round(float(gaps[idx]) / 0.025)
            if bk in seen_bins:
                continue
            seen_bins.add(bk)
            fi = int(bf[idx])
            chosen.append((float(gaps[idx]), films[fi], all_paths[fi], all_rc[fi][idx]))
            picked += 1
            if picked >= n_pick_L:
                break

    cand_Ldz = []
    for g_val, film, paths, rc_c in chosen:
        rc2 = float(np.sum(w2_0 * (rc_c.real ** 2 + rc_c.imag ** 2)))
        cross = rc_c * w2_r0_conj
        cdz = (c0_0 + rc2 - 2.0 * (phasor_dz @ cross).real) / len(model.wave)
        mdz = np.r_[find_peaks(-cdz)[0], 0, n_dz - 1]
        for idz in mdz[np.argsort(cdz[mdz], kind="stable")[:3]]:
            cand_Ldz.append((float(cdz[idz]), g_val, film, paths, float(dzs[idz])))
    cand_Ldz.sort(key=lambda x: x[0])

    betas_x = np.linspace(lower[1], upper[1], 201)
    betas_y = np.linspace(lower[2], upper[2], 201)
    seeds = []
    for _, g_val, film, paths, dz_val in cand_Ldz[:n_tilt_eval]:
        rc_x = _eval_axis_pair_sweep(
            model, paths, g_val, dz_val, betas_x, model.centers[1:3, 0], dl_arr, lineshape_model
        )
        err_x = np.mean(
            ((rc_x.real - r_hat[None, 1:3].real) * w_norm[None, 1:3]) ** 2
            + ((rc_x.imag - r_hat[None, 1:3].imag) * w_norm[None, 1:3]) ** 2,
            axis=(1, 2),
        )
        best_bx = float(betas_x[int(np.argmin(err_x))])

        rc_y = _eval_axis_pair_sweep(
            model, paths, g_val, dz_val, betas_y, model.centers[3:5, 1], dl_arr, lineshape_model
        )
        err_y = np.mean(
            ((rc_y.real - r_hat[None, 3:5].real) * w_norm[None, 3:5]) ** 2
            + ((rc_y.imag - r_hat[None, 3:5].imag) * w_norm[None, 3:5]) ** 2,
            axis=(1, 2),
        )
        best_by = float(betas_y[int(np.argmin(err_y))])

        p0 = np.array([g_val, best_bx, best_by, *film, dz_val])
        diff0 = (model.evaluate_complex(p0, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model) - r_hat) * w_norm
        e0 = float(np.mean(diff0.real ** 2 + diff0.imag ** 2))
        seeds.append((e0, p0 / SCALE_8P))

    seeds.sort(key=lambda x: x[0])
    return seeds


def solve_blind_sparse_8p_v4(
    wave_nm: np.ndarray,
    r_hat: np.ndarray,
    sigma_r: np.ndarray,
    geometry: dict,
    *,
    gap_bounds_um: tuple[float, float] = (90.0, 110.0),
    dz_bounds_um: tuple[float, float] = (-10.0, 10.0),
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    lineshape_model: str = "Gaussian",
    film_prior_unbiased_nm: np.ndarray | None = None,
    film_prior_biased_nm: np.ndarray | None = None,
    film_prior_sigma_nm: float = 0.5,
    run_a01: bool = True,
    run_a10: bool = True,
    run_a11: bool = True,
    run_a11_biased: bool = True,
) -> dict:
    """
    Strictly blind 8-parameter solver with tilt-invariant ROI-0 + separable tilt coarse seeding,
    8D DE + multi-start bounded least-squares, and complete 2x2 prior/floor ablation:
      - A00: No prior + pure statistical WLS
      - A01: No prior + 0.01 model floor reweighting
      - A10: Unbiased prior + pure statistical weights (no 0.01 floor)
      - A11: Unbiased prior + 0.01 model floor MAP
      - A11_biased: Biased prior + 0.01 model floor MAP
      - OLS: Unweighted LS for FTS-style disagreement rejection
    """
    t0 = time.perf_counter()
    lower = LOWER_8P.copy()
    upper = UPPER_8P.copy()
    lower[0], upper[0] = gap_bounds_um
    lower[7], upper[7] = dz_bounds_um
    lo_s = lower / SCALE_8P
    hi_s = upper / SCALE_8P
    bounds = (lo_s, hi_s)

    model = ComplexCavityModel8P(wave_nm, geometry)
    inv_sig_stat = 1.0 / np.maximum(sigma_r, 1e-12)
    w_norm = inv_sig_stat / np.median(inv_sig_stat)
    inv_sig_floor = 1.0 / np.hypot(sigma_r, 0.01)
    dl_arr = np.asarray(linewidth_fwhm_nm, dtype=float)

    def resid_ols(x_s: np.ndarray) -> np.ndarray:
        diff = model.evaluate_complex(
            x_s * SCALE_8P, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model
        ) - r_hat
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def resid_wls(x_s: np.ndarray) -> np.ndarray:
        diff = (
            model.evaluate_complex(x_s * SCALE_8P, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model) - r_hat
        ) * w_norm
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def energy_wls(x_s: np.ndarray) -> float:
        r = resid_wls(x_s)
        return float(np.mean(r * r))

    films_lhs = qmc.scale(qmc.LatinHypercube(d=4, seed=DE_SEED).random(48), lower[3:7], upper[3:7])
    profile_scored = _roi0_and_tilt_scan_seeds(
        model, r_hat, w_norm, lower, upper, films_lhs, dl_arr, lineshape_model
    )
    profile_seeds = [x_s for _, x_s in profile_scored]

    rng_init = np.random.default_rng(DE_SEED)
    population = rng_init.uniform(lo_s, hi_s, (DE_POP, 8))
    n_seed_inject = min(len(profile_seeds), DE_POP // 2)
    population[:n_seed_inject] = profile_seeds[:n_seed_inject]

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

    order_de = np.argsort(de_res.population_energies, kind="stable")[:10]
    candidates = [("de", x) for x in de_res.population[order_de]] + [("profile", x) for x in profile_seeds[:14]]
    init_rms = [float(np.sqrt(np.mean(resid_wls(x) ** 2))) for _, x in candidates]
    ordered = sorted(zip(candidates, init_rms), key=lambda row: row[1])
    best_de = next(r for r in ordered if r[0][0] == "de")
    best_prof = next(r for r in ordered if r[0][0] == "profile")

    selected = []
    used_bins = set()
    for (src, cand), _ in [best_de, best_prof, *ordered]:
        key = (round(float(cand[0] * SCALE_8P[0]), 2), round(float(cand[7] * SCALE_8P[7]), 2))
        if key in used_bins and not (len(selected) == 1 and src == "profile"):
            continue
        used_bins.add(key)
        selected.append((src, cand))
        if len(selected) == LOCAL_LIMIT:
            break

    wls_runs = []
    for src, x0 in selected:
        fit = least_squares(resid_wls, x0, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10)
        wls_runs.append({
            "source": src,
            "parameters": (fit.x * SCALE_8P).tolist(),
            "rmse": float(np.sqrt(np.mean(fit.fun ** 2))),
            "chi2": float(np.sum(fit.fun ** 2)),
            "success": bool(fit.success),
            "status": int(fit.status),
        })
    best_wls, wls_fallback = _select_best_converged(wls_runs, "rmse")
    wls_sorted = sorted(wls_runs, key=lambda row: row["rmse"])

    ols_runs = []
    for r in wls_sorted[:4]:
        fit_o = least_squares(
            resid_ols, np.asarray(r["parameters"]) / SCALE_8P, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10
        )
        ols_runs.append({
            "parameters": (fit_o.x * SCALE_8P).tolist(),
            "rmse": float(np.sqrt(np.mean(fit_o.fun ** 2))),
            "success": bool(fit_o.success),
            "status": int(fit_o.status),
        })
    best_ols, ols_fallback = _select_best_converged(ols_runs, "rmse")

    out = {
        "theta_A00": best_wls["parameters"],
        "A00_residual": best_wls["rmse"],
        "A00_success": best_wls["success"],
        "A00_status": best_wls["status"],
        "A00_used_fallback": wls_fallback,
        "theta_OLS": best_ols["parameters"],
        "OLS_residual": best_ols["rmse"],
        "OLS_success": best_ols["success"],
        "OLS_status": best_ols["status"],
        "OLS_used_fallback": ols_fallback,
    }

    def _run_ls_regime(resid_fn, starts: list[np.ndarray], key_prefix: str) -> None:
        runs = []
        for x_st in starts:
            fit_r = least_squares(
                resid_fn, x_st, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10
            )
            runs.append({
                "parameters": (fit_r.x * SCALE_8P).tolist(),
                "chi2": float(np.sum(fit_r.fun ** 2)),
                "rmse": float(np.sqrt(np.mean(fit_r.fun ** 2))),
                "success": bool(fit_r.success),
                "status": int(fit_r.status),
            })
        best_r, fb_r = _select_best_converged(runs, "chi2")
        out[f"theta_{key_prefix}"] = best_r["parameters"]
        out[f"{key_prefix}_residual"] = best_r["chi2"]
        out[f"{key_prefix}_success"] = best_r["success"]
        out[f"{key_prefix}_status"] = best_r["status"]
        out[f"{key_prefix}_used_fallback"] = fb_r

    if run_a01:
        def resid_a01(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE_8P
            diff = (model.evaluate_complex(p, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model) - r_hat) * inv_sig_floor
            return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

        starts_a01 = [np.asarray(r["parameters"]) / SCALE_8P for r in wls_sorted[:4]]
        starts_a01.append(np.asarray(best_ols["parameters"]) / SCALE_8P)
        _run_ls_regime(resid_a01, starts_a01, "A01")

    def _build_prior_starts(prior_arr: np.ndarray) -> list[np.ndarray]:
        p_clip = np.clip(prior_arr, lower[3:7] + 0.01, upper[3:7] - 0.01)
        starts = [np.asarray(r["parameters"]) / SCALE_8P for r in wls_sorted[:3]]
        x_wls_p = np.asarray(best_wls["parameters"], dtype=float)
        x_wls_p[3:7] = p_clip
        starts.append(x_wls_p / SCALE_8P)
        p_scan = _roi0_and_tilt_scan_seeds(
            model,
            r_hat,
            w_norm,
            lower,
            upper,
            p_clip[None, :],
            dl_arr,
            lineshape_model,
            n_L=1600,
            n_dz=1600,
            n_pick_L=10,
            n_tilt_eval=6,
        )
        for _, xs in p_scan[:2]:
            starts.append(xs)
        return starts

    if run_a10 and film_prior_unbiased_nm is not None:
        prior_u = np.asarray(film_prior_unbiased_nm, dtype=float)

        def resid_a10(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE_8P
            diff = (model.evaluate_complex(p, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model) - r_hat) * inv_sig_stat
            prior_res = (p[3:7] - prior_u) / film_prior_sigma_nm
            return np.concatenate([diff.real.ravel(), diff.imag.ravel(), prior_res])

        _run_ls_regime(resid_a10, _build_prior_starts(prior_u), "A10")

    if run_a11 and film_prior_unbiased_nm is not None:
        prior_u = np.asarray(film_prior_unbiased_nm, dtype=float)

        def resid_a11(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE_8P
            diff = (model.evaluate_complex(p, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model) - r_hat) * inv_sig_floor
            prior_res = (p[3:7] - prior_u) / film_prior_sigma_nm
            return np.concatenate([diff.real.ravel(), diff.imag.ravel(), prior_res])

        _run_ls_regime(resid_a11, _build_prior_starts(prior_u), "A11")

    if run_a11_biased and film_prior_biased_nm is not None:
        prior_b = np.asarray(film_prior_biased_nm, dtype=float)

        def resid_a11_b(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE_8P
            diff = (model.evaluate_complex(p, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model) - r_hat) * inv_sig_floor
            prior_res = (p[3:7] - prior_b) / film_prior_sigma_nm
            return np.concatenate([diff.real.ravel(), diff.imag.ravel(), prior_res])

        _run_ls_regime(resid_a11_b, _build_prior_starts(prior_b), "A11_biased")

    out["seconds"] = time.perf_counter() - t0
    return out
