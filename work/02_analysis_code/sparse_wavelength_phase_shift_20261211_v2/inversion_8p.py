"""Shared 8-parameter physical forward simulator (Gaussian spectral integral + RF slab) and strictly blind 2D-seeded DE + multi-start LS solver."""
from __future__ import annotations

import time
import numpy as np
from scipy.optimize import differential_evolution, least_squares
from scipy.signal import find_peaks
from scipy.stats import qmc

from common_baseline import (
    LOWER,
    LOWER_8P,
    Q_E,
    SCALE,
    SCALE_8P,
    UPPER,
    UPPER_8P,
    ComplexCavityModel8P,
    Port1Radiometry,
    c79_group_index,
    c79_refractive_index,
    detector_circuit_params,
    responsivity_a_per_w,
    rf_slab_effective_reflection,
    uv_si_qe,
)
from monitor import MONITOR  # noqa: E402
from stage1_bias_sweep import air_refractive_index_uv  # noqa: E402
from stage2_noise_generator import LEVELS  # noqa: E402

MC_SEED_BASE = 20261211
DE_SEED = 20261011
DE_POP = 64
DE_GEN = 45
LOCAL_LIMIT = 14


def quadrature_grid(wl0_nm: float, dl_fwhm_nm: float, max_opd_nm: float) -> tuple[np.ndarray, np.ndarray]:
    """Fine wavelength quadrature grid resolving the fastest fringe period in [wl0 - 7*sig, wl0 + 7*sig]."""
    sig = dl_fwhm_nm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    half_w = 7.0 * sig
    min_lam = max(wl0_nm - half_w, 180.0)
    max_lam = wl0_nm + half_w
    period_nm = (min_lam ** 2) / max(max_opd_nm, 1.0)
    step = min(period_nm / 24.0, sig / 8.0)
    n_pts = max(int(np.ceil((max_lam - min_lam) / step)) | 1, 101)
    lam = np.linspace(min_lam, max_lam, n_pts)
    weights = np.exp(-0.5 * ((lam - wl0_nm) / sig) ** 2)
    weights /= np.trapz(weights, lam)
    return lam, weights


def demodulate_mstep_gls(
    intensities_e: np.ndarray,
    opd_shifts_nm: np.ndarray,
    wavelengths_nm: np.ndarray,
    z_ref_e: np.ndarray,
) -> np.ndarray:
    """Generalized linear least squares demodulation for M-step PZT OPD shifts."""
    n_roi, n_k, n_m = intensities_e.shape
    opd_mat = np.broadcast_to(np.asarray(opd_shifts_nm, dtype=float), (n_k, n_m))
    r_hat = np.empty((n_roi, n_k), dtype=np.complex128)
    for k in range(n_k):
        phi = 2.0 * np.pi * opd_mat[k] / wavelengths_nm[k]
        design = np.column_stack([np.ones(n_m), np.cos(phi), np.sin(phi)])
        pinv = np.linalg.pinv(design)
        coeffs = pinv @ intensities_e[:, k, :].T
        z_est = coeffs[1] + 1j * coeffs[2]
        r_hat[:, k] = z_est / z_ref_e[:, k]
    return r_hat


def simulate_pzt_acquisition_8p(
    wave_nm: np.ndarray,
    theta_true: np.ndarray,
    geometry: dict,
    rad: Port1Radiometry,
    *,
    t_total_s: float,
    budget_mode: str = "equal_total_power",
    filter_bw_nm: float = 0.05,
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
    b3_mode: str = "common_air",
    d1_tier: int = 0,
    b2_tier: int = 0,
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    include_rf_top: bool = True,
    r_top_mode: str = "diel_ar_0p5pct",
    delta_T_K: float = 0.0,
    delta_d_rf_nm: float = 0.0,
    use_spectral_integral: bool = True,
) -> dict:
    """
    First-principles M-step PZT physical acquisition simulator with:
      - Exact Gaussian spectral integration over source linewidth S_k(lambda)
      - 3 mm parallel C79-80 RF window upper-surface reflection + thermal drift dT
      - Unknown reference-arm static/thermal offset dz_arm (8th parameter)
      - Full hardware & model perturbations (B1b, E2, B3, D1, B2a/B2b, PZT, lamp + monitor, UV-Si PD + TIA + 24-bit ADC)
      - Nominal phase-matrix GLS demodulation (no truth leakage).
    """
    rng = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, seed]))
    w = np.asarray(wave_nm, dtype=float)
    n_k = len(w)

    p_true = np.asarray(theta_true, dtype=float)
    if p_true.shape[0] == 7:
        p_true8 = np.append(p_true, 0.0)
    elif p_true.shape[0] == 8:
        p_true8 = p_true.copy()
    else:
        raise ValueError(f"Expected 7 or 8 parameters, got {p_true.shape[0]}")

    if pzt_mode == "per_channel_4step":
        n_m = 4
        opd_nom_nm = np.outer(w / 4.0, np.arange(n_m, dtype=float))
    elif pzt_mode == "common_8step":
        n_m = 8
        opd_nom_nm = np.broadcast_to(75.0 * np.arange(n_m, dtype=float), (n_k, n_m)).copy()
    else:
        raise ValueError(f"Unknown pzt_mode: {pzt_mode}")

    dt_step = t_total_s / (n_k * n_m) if pzt_mode == "per_channel_4step" else t_total_s / n_m
    pa_w, pb_w, c_inst_w = rad.channel_powers_W(w, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm)
    qe = uv_si_qe(w)
    resp = responsivity_a_per_w(w, qe)
    scale_e = dt_step / Q_E
    z_ref_e = c_inst_w * resp[None, :] * scale_e  # (5, K)

    # Physical sample perturbations
    cm_nom = ComplexCavityModel8P(w, geometry)
    rel_k = abs_k = 0.0
    if not zero_noise and b1b_tier > 0:
        rk_val, ak_val = LEVELS["B1b"][b1b_tier]
        rel_k = float(rng.choice((-1.0, 1.0)) * rk_val)
        abs_k = float(ak_val)

    ppm_cav = 0.0
    ppm_ref = 0.0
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
    vib_sig_L = 0.0
    vib_sig_b = 0.0
    if not zero_noise and b2_tier > 0:
        dl_b2, vl = LEVELS["B2a"][b2_tier]
        db, vb = LEVELS["B2b"][b2_tier]
        theta_eff[0] += float(rng.choice((-1.0, 1.0)) * 0.5 * dl_b2) * 1e-3
        drift_b = float(rng.choice((-1.0, 1.0)) * 0.5 * db)
        theta_eff[1] += drift_b
        theta_eff[2] += drift_b
        vib_sig_L = float(vl)
        vib_sig_b = float(vb)

    # Reference mirror smooth reflectivity residual E2
    if not zero_noise and e2_tier > 0:
        eps_r = float(LEVELS["E2"][e2_tier])
        u = (w - 400.0) / 200.0
        loss = 1.0 - eps_r * (0.6 * (1.0 - u) + 0.4 * u * u)
    else:
        loss = np.ones_like(w)

    # True PZT OPD shifts
    if not zero_noise and (pzt_scale_err != 0.0 or pzt_jitter_nm != 0.0):
        scale_sign = float(rng.choice((-1.0, 1.0)))
        if pzt_mode == "common_8step":
            jitter_m = rng.normal(0.0, pzt_jitter_nm, n_m)
            opd_true_nm = opd_nom_nm * (1.0 + scale_sign * pzt_scale_err) + jitter_m[None, :]
        else:
            opd_true_nm = opd_nom_nm * (1.0 + scale_sign * pzt_scale_err) + rng.normal(0.0, pzt_jitter_nm, opd_nom_nm.shape)
    else:
        opd_true_nm = opd_nom_nm

    # Vibration local sigma per ROI
    has_vib = (vib_sig_L > 0.0) or (vib_sig_b > 0.0)
    if has_vib:
        sig_slope = np.tan(np.deg2rad(vib_sig_b))
        c_use = cm_nom.centers if centers_nm is None else centers_nm
        local_sig = np.sqrt(vib_sig_L ** 2 + (c_use[:, 0] * sig_slope) ** 2 + (c_use[:, 1] * sig_slope) ** 2)
    else:
        local_sig = None

    dl_arr = np.broadcast_to(np.asarray(linewidth_fwhm_nm, dtype=float), w.shape)
    dz_nm = 1000.0 * theta_eff[7]

    frames_e = np.empty((5, n_k, n_m), dtype=float)
    pb_eff = pb_w * (loss[None, :] ** 2)

    if use_spectral_integral and (np.any(dl_arr > 0.0) or include_rf_top):
        for k in range(n_k):
            wl0 = float(w[k])
            dl_k = float(dl_arr[k]) if float(dl_arr[k]) > 0.0 else 1e-4
            opd_rf_max = 2.0 * float(c79_group_index(np.array([wl0]))[0]) * 3.0e6 if include_rf_top else 0.0
            opd_cav_max = 4.0 * theta_eff[0] * 1000.0 + 2.0 * abs(theta_eff[7]) * 1000.0
            lam, wt = quadrature_grid(wl0, dl_k, max_opd_nm=max(opd_rf_max, opd_cav_max, 200_000.0))

            n_air_cav = None
            n_air_ref = np.ones_like(lam)
            if ppm_cav != 0.0 or ppm_ref != 0.0:
                air0 = air_refractive_index_uv(lam)
                if ppm_cav != 0.0:
                    n_air_cav = (air0 + ppm_cav * 1e-6) / air0
                if ppm_ref != 0.0:
                    n_air_ref = (air0 + ppm_ref * 1e-6) / air0

            cm_q = ComplexCavityModel8P(lam, geometry, centers_nm=centers_nm)
            # Sample cavity only (dz=0 inside cm_q; dz_arm enters strictly outside rf_slab as reference arm offset)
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

            dc_mean_spec_k = np.trapz(dc_tot_q * wt[None, :], lam, axis=1)
            dc_mean_e_k = (pa_w[:, k] * dc_mean_spec_k + pb_eff[:, k]) * resp[k] * scale_e  # (5,)

            r_cal_k = r_tot_norm / loss[k]
            ref_dz_lam = np.exp(-1j * 4.0 * np.pi * n_air_ref * dz_nm / lam)  # (W_q,)
            phi_m_lam = 2.0 * np.pi * opd_true_nm[k, :, None] / lam[None, :]  # (M, W_q)
            field_arm = z_ref_e[:, k, None] * r_cal_k * ref_dz_lam[None, :]  # (5, W_q)
            integrand = (field_arm[:, None, :] * np.exp(-1j * phi_m_lam)[None, :, :]).real  # (5, M, W_q)
            ac_e_k = np.trapz(integrand * wt[None, None, :], lam, axis=2)  # (5, M)
            frames_e[:, k, :] = dc_mean_e_k[:, None] + ac_e_k
    else:
        air0 = air_refractive_index_uv(w)
        n_air_cav = (air0 + ppm_cav * 1e-6) / air0 if ppm_cav != 0.0 else None
        n_air_ref = (air0 + ppm_ref * 1e-6) / air0 if ppm_ref != 0.0 else None
        rc_true = cm_nom.evaluate_complex(
            theta_eff,
            n_air_ratio_cav=n_air_cav,
            n_air_ratio_ref=n_air_ref,
            rel_dk=rel_k,
            abs_dk=abs_k,
            centers_nm=centers_nm,
            linewidth_fwhm_nm=dl_arr,
        )
        dc_true = cm_nom.evaluate_dc(
            theta_eff[:7],
            n_air_ratio_cav=n_air_cav,
            rel_dk=rel_k,
            abs_dk=abs_k,
            centers_nm=centers_nm,
        )
        if has_vib:
            rc_true = rc_true * np.exp(-0.5 * (cm_nom.q[None, :] * local_sig[:, None]) ** 2)
        rc_obs_target = rc_true / loss[None, :]
        phi_true = 2.0 * np.pi * opd_true_nm / w[:, None]
        z_true_e = z_ref_e * rc_obs_target
        dc_mean_e = (pa_w * dc_true + pb_eff) * resp[None, :] * scale_e
        frames_e = dc_mean_e[:, :, None] + (z_true_e[:, :, None] * np.exp(-1j * phi_true[None, :, :])).real

    # Millisecond lamp fluctuation (gray + chromatic)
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

    # Simultaneous power monitor
    if not zero_noise and use_monitor and lamp_fluct_rms > 0.0:
        mon_power_A = 2.4e-6
        mon_circuit = detector_circuit_params(
            "step", dt_step, 1.0, MONITOR["adc_bits"], mon_power_A * 1.2, i_dark_A=MONITOR["dark_current_A"]
        )
        mon_dark_e = MONITOR["dark_current_A"] * scale_e
        mon_lsb = mon_circuit["e_well"] / (2 ** MONITOR["adc_bits"])
        mon_sig = 1.0 + gray + 0.08 * color
        mon_mean_e = np.maximum(mon_power_A * scale_e * mon_sig, 0.0) + mon_dark_e
        mon_analog = rng.poisson(mon_mean_e) + rng.normal(0.0, mon_circuit["sigma_tia_e"], mon_mean_e.shape)
        mon_codes = np.clip(np.rint(mon_analog / mon_lsb), 0, 2 ** MONITOR["adc_bits"] - 1)
        mon_meas = (mon_codes * mon_lsb - mon_dark_e) / (mon_power_A * scale_e)
        mon_est = 1.0 + (mon_meas - 1.0) * (1.0 + MONITOR["relative_calibration_gain_error"])
        frames_e = frames_e / mon_est[None, :, :]

    # Blind demodulation using NOMINAL phase matrix only
    r_hat = demodulate_mstep_gls(frames_e, opd_nom_nm, w, z_ref_e)

    # Blind noise variance estimate
    dc_est_e = np.maximum(np.mean(frames_e, axis=-1), 0.0)
    var_step_e2 = dc_est_e + dark_e + circuit["sigma_tia_e"] ** 2 + (lsb ** 2) / 12.0
    if pzt_mode == "per_channel_4step":
        sigma_r = np.sqrt((2.0 / n_m) * var_step_e2) / np.maximum(np.abs(z_ref_e), 1e-30)
    else:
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
        "rc_true_clean_8p": cm_nom.evaluate_complex(p_true8, linewidth_fwhm_nm=dl_arr),
    }


def solve_7p_rigid(
    wave_nm: np.ndarray,
    r_hat: np.ndarray,
    sigma_r: np.ndarray,
    geometry: dict,
    *,
    gap_bounds_um: tuple[float, float] = (90.0, 110.0),
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
) -> dict:
    """v1-equivalent 7P rigid-zero (dz_arm == 0) blind solver for M2 ablation comparison."""
    t0 = time.perf_counter()
    lower = LOWER.copy()
    upper = UPPER.copy()
    lower[0], upper[0] = gap_bounds_um
    lo_s = lower / SCALE
    hi_s = upper / SCALE
    bounds = (lo_s, hi_s)

    model = ComplexCavityModel8P(wave_nm, geometry)
    inv_sig = 1.0 / np.maximum(sigma_r, 1e-12)
    w_norm = inv_sig / np.median(inv_sig)

    def resid_wls(x_s: np.ndarray) -> np.ndarray:
        diff = (model.evaluate_complex(x_s * SCALE, linewidth_fwhm_nm=linewidth_fwhm_nm) - r_hat) * w_norm
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def energy_wls(x_s: np.ndarray) -> float:
        r = resid_wls(x_s)
        return float(np.mean(r * r))

    span_um = upper[0] - lower[0]
    n_cells = max(int(np.ceil(span_um / 0.02)), 500)
    step_um = span_um / n_cells
    gaps = lower[0] + (np.arange(n_cells) + 0.5) * step_um
    films = qmc.scale(qmc.LatinHypercube(d=4, seed=DE_SEED).random(3), lower[3:], upper[3:])

    rng_init = np.random.default_rng(DE_SEED)
    population = rng_init.uniform(lo_s, hi_s, (56, 7))
    profile_seeds = []
    dl_arr = np.asarray(linewidth_fwhm_nm, dtype=float)
    has_lw = bool(np.any(dl_arr > 0.0))
    for film in films:
        paths = model._film_paths(tuple(film))
        local_g = 1000.0 * gaps
        phase = np.exp(1j * local_g[:, None] * model.q[None, :])
        rc_g = np.broadcast_to(paths[0][None, :], phase.shape).astype(np.complex128).copy()
        phase_j = phase.copy()
        if has_lw:
            opd_u = 2.0 * local_g[:, None] * model.cos_cav[None, :]
            coh_sc = (np.pi ** 2 / (4.0 * np.log(2.0))) * ((dl_arr * opd_u / (model.wave[None, :] ** 2)) ** 2)
        for j in range(1, 13):
            term_g = paths[j][None, :] * phase_j
            if has_lw:
                term_g = term_g * np.exp(- (j ** 2) * coh_sc)
            rc_g += term_g
            phase_j *= phase
        diff_g = (rc_g[:, None, :] - r_hat[None, :, :]) * w_norm[None, :, :]
        costs = np.mean(diff_g.real ** 2 + diff_g.imag ** 2, axis=(1, 2))
        minima = np.r_[find_peaks(-costs)[0], 0, n_cells - 1]
        order = minima[np.argsort(costs[minima], kind="stable")[:4]]
        for idx in order:
            profile_seeds.append(np.array([gaps[idx], 0.0, 0.0, *film]) / SCALE)
    population[: len(profile_seeds)] = profile_seeds

    de_res = differential_evolution(
        energy_wls, list(zip(lo_s, hi_s)), init=population, seed=DE_SEED,
        maxiter=40, tol=1e-8, atol=0, updating="deferred", polish=False,
    )
    order_de = np.argsort(de_res.population_energies, kind="stable")[:8]
    candidates = [("de", x) for x in de_res.population[order_de]] + [("profile", x) for x in profile_seeds]
    init_rms = [float(np.sqrt(np.mean(resid_wls(x) ** 2))) for _, x in candidates]
    ordered = sorted(zip(candidates, init_rms), key=lambda row: row[1])
    selected = []
    used_bins = set()
    for (src, cand), _ in ordered:
        key = round(float(cand[0] * SCALE[0]), 2)
        if key in used_bins:
            continue
        used_bins.add(key)
        selected.append((src, cand))
        if len(selected) == 10:
            break
    wls_runs = []
    for src, x0 in selected:
        fit = least_squares(resid_wls, x0, bounds=bounds, max_nfev=200, ftol=1e-10, xtol=1e-10, gtol=1e-10)
        wls_runs.append({
            "parameters": (fit.x * SCALE).tolist(),
            "rmse": float(np.sqrt(np.mean(fit.fun ** 2))),
            "success": bool(fit.success),
        })
    best_wls = min(wls_runs, key=lambda r: r["rmse"])
    return {
        "theta_wls_7p": best_wls["parameters"],
        "wls_rmse": best_wls["rmse"],
        "wls_success": best_wls["success"],
        "seconds": time.perf_counter() - t0,
    }


def solve_blind_sparse_8p(
    wave_nm: np.ndarray,
    r_hat: np.ndarray,
    sigma_r: np.ndarray,
    geometry: dict,
    *,
    gap_bounds_um: tuple[float, float] = (90.0, 110.0),
    dz_bounds_um: tuple[float, float] = (-10.0, 10.0),
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    film_prior_nm: np.ndarray | None = None,
    film_prior_sigma_nm: float = 0.5,
) -> dict:
    """
    Strictly blind 8-parameter DE + multi-start bounded least-squares inversion.
    Physics-reduced 2D fringe-complete coarse scan:
      Step 1: 1D |r|^2 scan over L0 on <= 20 nm grid (invariant to common dz_arm phase)
      Step 2: 1D complex phase-matched scan over dz_arm on <= 20 nm grid for each L0 candidate
      Step 3: 8D Differential Evolution + multi-start bounded least_squares (WLS, OLS, and MAP if prior given).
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
    inv_sig = 1.0 / np.maximum(sigma_r, 1e-12)
    w_norm = inv_sig / np.median(inv_sig)

    def resid_ols(x_s: np.ndarray) -> np.ndarray:
        diff = model.evaluate_complex(x_s * SCALE_8P, linewidth_fwhm_nm=linewidth_fwhm_nm) - r_hat
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def resid_wls(x_s: np.ndarray) -> np.ndarray:
        diff = (model.evaluate_complex(x_s * SCALE_8P, linewidth_fwhm_nm=linewidth_fwhm_nm) - r_hat) * w_norm
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def energy_wls(x_s: np.ndarray) -> float:
        r = resid_wls(x_s)
        return float(np.mean(r * r))

    # --- Step 1: 1D |r|^2 coarse scan over L0 (<= 20 nm step) ---
    span_L = upper[0] - lower[0]
    n_cells_L = max(int(np.ceil(span_L / 0.02)), 500)
    gaps = lower[0] + (np.arange(n_cells_L) + 0.5) * (span_L / n_cells_L)

    span_dz = upper[7] - lower[7]
    n_cells_dz = max(int(np.ceil(span_dz / 0.02)), 500)
    dzs = lower[7] + (np.arange(n_cells_dz) + 0.5) * (span_dz / n_cells_dz)

    films = qmc.scale(qmc.LatinHypercube(d=4, seed=DE_SEED).random(24), lower[3:7], upper[3:7])

    dl_arr = np.asarray(linewidth_fwhm_nm, dtype=float)
    has_lw = bool(np.any(dl_arr > 0.0))
    coh_pref = np.pi ** 2 / (4.0 * np.log(2.0))

    r2_hat = r_hat.real ** 2 + r_hat.imag ** 2  # (5, K)
    w2 = w_norm ** 2  # (5, K)
    w2_sum = np.sum(w2, axis=0)  # (K,)
    w2_rhat_sum = np.sum(w2 * r_hat, axis=0)  # (K,) complex
    c0_wls = float(np.sum(w2 * r2_hat))

    # Precompute phasor matrix for Step 2: (D, K)
    phasor_dz = np.exp(-1j * (1000.0 * dzs[:, None] * model.q_ref[None, :]))

    r2_hat_c = r2_hat - np.mean(r2_hat, axis=1, keepdims=True)
    all_costs_raw = np.empty((len(films), n_cells_L), dtype=float)
    all_costs_ctr = np.empty((len(films), n_cells_L), dtype=float)
    all_rc_g = []
    for f_i, film in enumerate(films):
        paths = model._film_paths(tuple(film))
        local_g = 1000.0 * gaps  # (G,)
        phase = np.exp(1j * local_g[:, None] * model.q[None, :])  # (G, K)
        rc_g = np.broadcast_to(paths[0][None, :], phase.shape).astype(np.complex128).copy()
        phase_j = phase.copy()
        if has_lw:
            opd_u = 2.0 * local_g[:, None] * model.cos_cav[None, :]
            dl_w2 = np.broadcast_to(dl_arr, model.wave.shape)[None, :] / (model.wave[None, :] ** 2)
        for j in range(1, 13):
            term_g = paths[j][None, :] * phase_j
            if has_lw:
                term_g = term_g * np.exp(-coh_pref * ((dl_w2 * (j * opd_u)) ** 2))
            rc_g += term_g
            phase_j *= phase

        all_rc_g.append(rc_g)
        r2_g = rc_g.real ** 2 + rc_g.imag ** 2  # (G, K)
        r2_g_c = r2_g - np.mean(r2_g, axis=1, keepdims=True)
        diff_raw = (r2_g[:, None, :] - r2_hat[None, :, :]) * w_norm[None, :, :]
        diff_ctr = (r2_g_c[:, None, :] - r2_hat_c[None, :, :]) * w_norm[None, :, :]
        all_costs_raw[f_i] = np.mean(diff_raw ** 2, axis=(1, 2))
        all_costs_ctr[f_i] = np.mean(diff_ctr ** 2, axis=(1, 2))

    # Profile minimization over 24 LHS films using both raw and DC-centered |r|^2 with 30 nm bin deduplication
    chosen_L = []
    seen_L_bins = set()
    for arr_cost, n_pick in ((all_costs_raw, 20), (all_costs_ctr, 20)):
        best_f_per_g = np.argmin(arr_cost, axis=0)
        prof_costs = arr_cost[best_f_per_g, np.arange(n_cells_L)]
        minima_L = np.r_[find_peaks(-prof_costs)[0], 0, n_cells_L - 1]
        picked = 0
        for idx_L in minima_L[np.argsort(prof_costs[minima_L], kind="stable")]:
            b_key = round(float(gaps[idx_L]) / 0.03)
            if b_key in seen_L_bins:
                continue
            seen_L_bins.add(b_key)
            f_idx = int(best_f_per_g[idx_L])
            chosen_L.append((float(gaps[idx_L]), films[f_idx], all_rc_g[f_idx][idx_L]))
            picked += 1
            if picked >= n_pick:
                break

    # --- Step 2: 1D complex scan over dz_arm (<= 20 nm step) for each candidate L0 ---
    profile_scored = []
    for g_val, film, rc_cand in chosen_L:
        # Exact WLS cost across all D dz_grid values via O(D*K) inner product:
        # sum_{c,k} w2 |rc_cand * e^{-i phi_dz} - r_hat|^2 = C0 + sum_k w2_sum |rc_cand|^2 - 2 Re sum_k e^{-i phi_dz} * rc_cand * conj(w2_rhat_sum)
        rc2_term = float(np.sum(w2_sum * (rc_cand.real ** 2 + rc_cand.imag ** 2)))
        cross_vec = rc_cand * np.conj(w2_rhat_sum)  # (K,)
        costs_dz = (c0_wls + rc2_term - 2.0 * (phasor_dz @ cross_vec).real) / (5.0 * len(wave_nm))
        minima_dz = np.r_[find_peaks(-costs_dz)[0], 0, n_cells_dz - 1]
        order_dz = minima_dz[np.argsort(costs_dz[minima_dz], kind="stable")[:3]]
        for idx_dz in order_dz:
            x_s = np.array([g_val, 0.0, 0.0, *film, float(dzs[idx_dz])]) / SCALE_8P
            profile_scored.append((energy_wls(x_s), x_s))

    profile_scored.sort(key=lambda r: r[0])
    profile_seeds = [x_s for _, x_s in profile_scored]

    # --- Step 3: 8D Differential Evolution seeded with 2D profile minima + random population ---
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
            "success": bool(fit.success),
            "status": int(fit.status),
        })
    best_wls = min(wls_runs, key=lambda r: r["rmse"])

    # Polish OLS from top 4 WLS basins
    ols_runs = []
    for r in sorted(wls_runs, key=lambda row: row["rmse"])[:4]:
        fit_o = least_squares(
            resid_ols, np.asarray(r["parameters"]) / SCALE_8P, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10
        )
        ols_runs.append({
            "parameters": (fit_o.x * SCALE_8P).tolist(),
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
        "de_best": (de_res.x * SCALE_8P).tolist(),
        "seconds": time.perf_counter() - t0,
    }

    if film_prior_nm is not None:
        prior = np.asarray(film_prior_nm, dtype=float)
        inv_sig_map = 1.0 / np.hypot(sigma_r, 0.01)

        def resid_map(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE_8P
            diff = (model.evaluate_complex(p, linewidth_fwhm_nm=linewidth_fwhm_nm) - r_hat) * inv_sig_map
            prior_res = (p[3:7] - prior) / film_prior_sigma_nm
            return np.concatenate([diff.real.ravel(), diff.imag.ravel(), prior_res])

        x_prior_seed = np.asarray(best_wls["parameters"], dtype=float)
        x_prior_seed[3:7] = np.clip(prior, lower[3:7] + 0.01, upper[3:7] - 0.01)
        map_runs = []
        for x_st in (np.asarray(best_wls["parameters"]) / SCALE_8P, x_prior_seed / SCALE_8P):
            fit_m = least_squares(resid_map, x_st, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10)
            map_runs.append({
                "parameters": (fit_m.x * SCALE_8P).tolist(),
                "chi2": float(np.sum(fit_m.fun ** 2)),
                "success": bool(fit_m.success),
            })
        best_map = min(map_runs, key=lambda r: r["chi2"])
        out["theta_map"] = best_map["parameters"]
        out["map_success"] = best_map["success"]

    return out
