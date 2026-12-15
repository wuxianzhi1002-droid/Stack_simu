"""V3 forward spectral-integral simulator (throughput, wavelength offset, non-Gaussian lineshapes, pulse RIN, speckle) and 8P blind solver."""
from __future__ import annotations

import time
import numpy as np
from scipy.optimize import differential_evolution, least_squares
from scipy.signal import find_peaks
from scipy.special import wofz
from scipy.stats import qmc

from common_baseline import (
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
from monitor import MONITOR  # noqa: E402
from stage1_bias_sweep import air_refractive_index_uv  # noqa: E402
from stage2_noise_generator import LEVELS  # noqa: E402

MC_SEED_BASE = 20261211
DE_SEED = 20261011
DE_POP = 64
DE_GEN = 45
LOCAL_LIMIT = 14


def lineshape_quadrature_grid(
    wl0_nm: float,
    dl_fwhm_nm: float,
    lineshape: str = "Gaussian",
    max_opd_nm: float = 200_000.0,
    *,
    grid_refine: int = 1,
    lorentz_half_mult: float = 25.0,
    lorentz_taper_start_mult: float | None = 20.0,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Build fine quadrature grid (lam, weights) normalized to integral 1.0 with exact FWHM = dl_fwhm_nm.
    Supported lineshapes: Gaussian, Triangular, SuperGaussian_n4, Lorentzian, Voigt_80L.
    """
    if grid_refine < 1:
        raise ValueError("grid_refine must be >= 1")
    w = float(dl_fwhm_nm)
    if lineshape == "Gaussian":
        sig = w / (2.0 * np.sqrt(2.0 * np.log(2.0)))
        half_w = 7.0 * sig
        min_pts = 101 * grid_refine
        step_cap = sig / (8.0 * grid_refine)
    elif lineshape == "Triangular":
        half_w = w
        min_pts = 201 * grid_refine
        step_cap = w / (32.0 * grid_refine)
    elif lineshape == "SuperGaussian_n4":
        half_w = 2.5 * w
        min_pts = 201 * grid_refine
        step_cap = w / (32.0 * grid_refine)
    elif lineshape in ("Lorentzian", "Voigt_80L"):
        half_w = lorentz_half_mult * w
        min_pts = 401 * grid_refine
        step_cap = w / (32.0 * grid_refine)
    else:
        raise ValueError(f"Unknown lineshape: {lineshape}")

    min_lam = max(wl0_nm - half_w, 180.0)
    max_lam = wl0_nm + half_w
    period_nm = (min_lam ** 2) / max(max_opd_nm, 1.0)
    step = min(period_nm / (24.0 * grid_refine), step_cap)
    n_pts = max(int(np.ceil((max_lam - min_lam) / step)) | 1, min_pts)
    lam = np.linspace(min_lam, max_lam, n_pts)
    u = lam - wl0_nm

    if lineshape == "Gaussian":
        sig = w / (2.0 * np.sqrt(2.0 * np.log(2.0)))
        wt = np.exp(-0.5 * (u / sig) ** 2)
    elif lineshape == "Triangular":
        wt = np.maximum(0.0, 1.0 - np.abs(u) / w)
    elif lineshape == "SuperGaussian_n4":
        wt = np.exp(-np.log(2.0) * (2.0 * np.abs(u) / w) ** 4)
    elif lineshape == "Lorentzian":
        wt = 1.0 / (u ** 2 + (0.5 * w) ** 2)
    elif lineshape == "Voigt_80L":
        # Olivero-Longbothum calibrated mixture: f_L = 0.80*w, f_G = 0.39036*w -> FWHM = w
        f_l = 0.80 * w
        f_g = 0.43447565 * w
        sig_v = f_g / (2.0 * np.sqrt(2.0 * np.log(2.0)))
        gam_v = 0.5 * f_l
        wt = wofz((u + 1j * gam_v) / (sig_v * np.sqrt(2.0))).real / (sig_v * np.sqrt(2.0 * np.pi))
    else:
        raise ValueError(lineshape)

    if lineshape in ("Lorentzian", "Voigt_80L") and lorentz_taper_start_mult is not None:
        t0 = lorentz_taper_start_mult * w
        t1 = half_w
        au = np.abs(u)
        mask = au > t0
        win = np.ones_like(u)
        win[mask] = 0.5 * (1.0 + np.cos(np.pi * (au[mask] - t0) / (t1 - t0)))
        wt = wt * win

    wt = wt / np.trapz(wt, lam)
    return lam, wt


def measure_fwhm_nm(lam: np.ndarray, wt: np.ndarray) -> float:
    """Measure numerical FWHM of a centered normalized spectral grid by linear half-max interpolation."""
    half_max = 0.5 * float(np.max(wt))
    idx_pk = int(np.argmax(wt))
    left_x = float(np.interp(half_max, wt[: idx_pk + 1], lam[: idx_pk + 1]))
    right_x = float(np.interp(half_max, wt[idx_pk:][::-1], lam[idx_pk:][::-1]))
    return right_x - left_x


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


def simulate_pzt_acquisition_v3(
    wave_nm: np.ndarray,
    theta_true: np.ndarray,
    geometry: dict,
    rad: Port1Radiometry,
    *,
    t_total_s: float,
    budget_mode: str = "equal_total_power",
    filter_bw_nm: float = 0.05,
    eta_mono: float = 1.0,
    pzt_mode: str = "per_channel_4step",
    seed: int = 0,
    zero_noise: bool = False,
    enable_shot_read_noise: bool = True,
    pzt_scale_err: float = 0.0,
    pzt_jitter_nm: float = 0.0,
    lamp_fluct_rms: float = 0.0,
    use_monitor: bool = False,
    monitor_gain_err: float | None = None,
    monitor_color_coeff: float = 0.08,
    b1b_tier: int = 0,
    e2_tier: int = 0,
    b3_tier: int = 0,
    b3_mode: str = "common_air",
    d1_tier: int = 0,
    b2_tier: int = 0,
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
    First-principles M-step PZT physical acquisition simulator (Verification B v3):
      - True wavelength offset wl_offset_nm (while nominal demodulator uses wave_nm)
      - Arbitrary normalized source lineshape (Gaussian, Triangular, SuperGaussian_n4, Lorentzian, Voigt_80L)
      - Monochromator/filter throughput eta_mono
      - Multimode fiber modal speckle complex perturbation speckle_complex_rms
      - Pulse RIN / lamp fluctuation with optional 16-bit simultaneous power monitor
      - 3 mm parallel C79-80 RF window + thermal drift dT + unknown dz_arm + S1-S4 hardware chain.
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

    # Nominal calibration reference phasor amplitude (known to blind solver at nominal w_nom)
    _, _, c_nom_w = rad.channel_powers_W(w_nom, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm, eta_mono=eta_mono)
    resp_nom = responsivity_a_per_w(w_nom, uv_si_qe(w_nom))
    z_ref_nom_e = c_nom_w * resp_nom[None, :] * scale_e

    # True arriving channel power & responsivity at w_true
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

    # Sample perturbations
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
        u = (w_true - 400.0) / 200.0
        loss = 1.0 - eps_r * (0.6 * (1.0 - u) + 0.4 * u * u)
    else:
        loss = np.ones_like(w_true)

    if not zero_noise and (pzt_scale_err != 0.0 or pzt_jitter_nm != 0.0):
        scale_sign = float(rng.choice((-1.0, 1.0)))
        if pzt_mode == "common_8step":
            jitter_m = rng.normal(0.0, pzt_jitter_nm, n_m)
            opd_true_nm = opd_nom_nm * (1.0 + scale_sign * pzt_scale_err) + jitter_m[None, :]
        else:
            opd_true_nm = opd_nom_nm * (1.0 + scale_sign * pzt_scale_err) + rng.normal(0.0, pzt_jitter_nm, opd_nom_nm.shape)
    else:
        opd_true_nm = opd_nom_nm

    has_vib = (vib_sig_L > 0.0) or (vib_sig_b > 0.0)
    if has_vib:
        sig_slope = np.tan(np.deg2rad(vib_sig_b))
        c_use = cm_nom.centers if centers_nm is None else centers_nm
        local_sig = np.sqrt(vib_sig_L ** 2 + (c_use[:, 0] * sig_slope) ** 2 + (c_use[:, 1] * sig_slope) ** 2)
    else:
        local_sig = None

    # Multimode fiber modal speckle complex perturbation per (ROI, channel)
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
                wl0, dl_k, lineshape=lineshape, max_opd_nm=max(opd_rf_max, opd_cav_max, 200_000.0),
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
        cm_true = ComplexCavityModel8P(w_true, geometry, centers_nm=centers_nm)
        air0 = air_refractive_index_uv(w_true)
        n_air_cav = (air0 + ppm_cav * 1e-6) / air0 if ppm_cav != 0.0 else None
        n_air_ref = (air0 + ppm_ref * 1e-6) / air0 if ppm_ref != 0.0 else None
        rc_true = cm_true.evaluate_complex(
            theta_eff,
            n_air_ratio_cav=n_air_cav,
            n_air_ratio_ref=n_air_ref,
            rel_dk=rel_k,
            abs_dk=abs_k,
            centers_nm=centers_nm,
            linewidth_fwhm_nm=dl_arr,
            lineshape=lineshape,
        )
        dc_true = cm_true.evaluate_dc(
            theta_eff[:7],
            n_air_ratio_cav=n_air_cav,
            rel_dk=rel_k,
            abs_dk=abs_k,
            centers_nm=centers_nm,
        )
        if has_vib:
            rc_true = rc_true * np.exp(-0.5 * (cm_true.q[None, :] * local_sig[:, None]) ** 2)
        rc_obs_target = (rc_true / loss[None, :]) * speckle_factor
        phi_true = 2.0 * np.pi * opd_true_nm / w_true[:, None]
        z_true_e = z_ref_true_e * rc_obs_target
        dc_mean_e = (pa_w * dc_true * (np.abs(speckle_factor) ** 2) + pb_eff) * resp_true[None, :] * scale_e
        frames_e = dc_mean_e[:, :, None] + (z_true_e[:, :, None] * np.exp(-1j * phi_true[None, :, :])).real

    # Frame-to-frame lamp fluctuation / pulse RIN (gray + chromatic)
    if not zero_noise and lamp_fluct_rms > 0.0:
        gray = rng.normal(0.0, lamp_fluct_rms, (n_k, n_m))
        color = rng.normal(0.0, MONITOR["color_rms_to_gray_rms"] * lamp_fluct_rms, (n_k, n_m))
        color_w = ((w_true - 400.0) / 200.0)[:, None]
        frames_e = frames_e * np.maximum(1.0 + gray[None, :, :] + color[None, :, :] * color_w[None, :, :], 0.05)

    # Detector chain (shot + TIA + 24-bit ADC)
    i_peak_A = float(np.max(frames_e) / scale_e * 1.15)
    circuit = detector_circuit_params("step", dt_step, 1.0, 24, max(i_peak_A, 1e-12))
    if circuit["saturated"]:
        raise RuntimeError(f"V3 detector saturated: {circuit}")
    dark_e = 10e-12 * scale_e
    lsb = circuit["e_well"] / (2 ** 24)
    sat_count = 0
    if not zero_noise and enable_shot_read_noise:
        mean_e = np.maximum(frames_e, 0.0) + dark_e
        analog = rng.poisson(mean_e) + rng.normal(0.0, circuit["sigma_tia_e"], frames_e.shape)
        sat_count = int(np.count_nonzero(analog >= circuit["e_well"]))
        frames_e = np.clip(np.rint(analog / lsb), 0, 2 ** 24 - 1) * lsb - dark_e

    # Simultaneous 16-bit power monitor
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

    # Blind demodulation using NOMINAL phase matrix & NOMINAL z_ref_nom_e
    r_hat = demodulate_mstep_gls(frames_e, opd_nom_nm, w_nom, z_ref_nom_e)

    # Blind noise variance estimate
    dc_est_e = np.maximum(np.mean(frames_e, axis=-1), 0.0)
    var_step_e2 = dc_est_e + dark_e + circuit["sigma_tia_e"] ** 2 + (lsb ** 2) / 12.0
    if pzt_mode == "per_channel_4step":
        sigma_r = np.sqrt((2.0 / n_m) * var_step_e2) / np.maximum(np.abs(z_ref_nom_e), 1e-30)
    else:
        sigma_r = np.empty((5, n_k), dtype=float)
        for k in range(n_k):
            phi = 2.0 * np.pi * opd_nom_nm[k] / w_nom[k]
            design = np.column_stack([np.ones(n_m), np.cos(phi), np.sin(phi)])
            cov_b = np.linalg.inv(design.T @ design)
            amp_factor = 0.5 * (cov_b[1, 1] + cov_b[2, 2])
            sigma_r[:, k] = np.sqrt(amp_factor * var_step_e2[:, k]) / np.maximum(np.abs(z_ref_nom_e[:, k]), 1e-30)

    return {
        "wave_nm": w_nom,
        "r_hat": r_hat,
        "sigma_r": sigma_r,
        "saturation_count": sat_count,
        "dt_step_s": dt_step,
        "circuit": circuit,
        "opd_nom_nm": opd_nom_nm,
        "z_ref_e": z_ref_nom_e,
        "rc_true_clean_8p": cm_nom.evaluate_complex(p_true8, linewidth_fwhm_nm=dl_arr, lineshape=lineshape),
    }


def _select_best_converged(runs: list[dict], metric_key: str) -> tuple[dict, bool]:
    """Strictly select minimum-cost run among converged (success=True) candidates; fall back only if none converged."""
    converged = [r for r in runs if r["success"]]
    if converged:
        return min(converged, key=lambda r: r[metric_key]), False
    return min(runs, key=lambda r: r[metric_key]), True


def solve_blind_sparse_8p_v3(
    wave_nm: np.ndarray,
    r_hat: np.ndarray,
    sigma_r: np.ndarray,
    geometry: dict,
    *,
    gap_bounds_um: tuple[float, float] = (90.0, 110.0),
    dz_bounds_um: tuple[float, float] = (-10.0, 10.0),
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    lineshape_model: str = "Gaussian",
    film_prior_nm: np.ndarray | None = None,
    film_prior_sigma_nm: float = 0.5,
    include_floor_reweight_control: bool = False,
) -> dict:
    """
    Strictly blind 8-parameter DE + multi-start bounded least-squares inversion (v3).
    Records convergence status for WLS, OLS, MAP, and optional 0.01-floor-only control,
    and strictly prefers converged candidates.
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
        diff = model.evaluate_complex(
            x_s * SCALE_8P, linewidth_fwhm_nm=linewidth_fwhm_nm, lineshape=lineshape_model
        ) - r_hat
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def resid_wls(x_s: np.ndarray) -> np.ndarray:
        diff = (
            model.evaluate_complex(
                x_s * SCALE_8P, linewidth_fwhm_nm=linewidth_fwhm_nm, lineshape=lineshape_model
            ) - r_hat
        ) * w_norm
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def energy_wls(x_s: np.ndarray) -> float:
        r = resid_wls(x_s)
        return float(np.mean(r * r))

    # --- Step 1: 1D |r|^2 coarse scan over L0 ---
    span_L = upper[0] - lower[0]
    n_cells_L = max(int(np.ceil(span_L / 0.02)), 500)
    gaps = lower[0] + (np.arange(n_cells_L) + 0.5) * (span_L / n_cells_L)

    span_dz = upper[7] - lower[7]
    n_cells_dz = max(int(np.ceil(span_dz / 0.02)), 500)
    dzs = lower[7] + (np.arange(n_cells_dz) + 0.5) * (span_dz / n_cells_dz)

    films = qmc.scale(qmc.LatinHypercube(d=4, seed=DE_SEED).random(24), lower[3:7], upper[3:7])

    dl_arr = np.asarray(linewidth_fwhm_nm, dtype=float)
    has_lw = bool(np.any(dl_arr > 0.0))

    r2_hat = r_hat.real ** 2 + r_hat.imag ** 2
    w2 = w_norm ** 2
    w2_sum = np.sum(w2, axis=0)
    w2_rhat_sum = np.sum(w2 * r_hat, axis=0)
    c0_wls = float(np.sum(w2 * r2_hat))

    phasor_dz = np.exp(-1j * (1000.0 * dzs[:, None] * model.q_ref[None, :]))

    r2_hat_c = r2_hat - np.mean(r2_hat, axis=1, keepdims=True)
    all_costs_raw = np.empty((len(films), n_cells_L), dtype=float)
    all_costs_ctr = np.empty((len(films), n_cells_L), dtype=float)
    all_rc_g = []
    for f_i, film in enumerate(films):
        paths = model._film_paths(tuple(film))
        local_g = 1000.0 * gaps
        phase = np.exp(1j * local_g[:, None] * model.q[None, :])
        rc_g = np.broadcast_to(paths[0][None, :], phase.shape).astype(np.complex128).copy()
        phase_j = phase.copy()
        if has_lw:
            opd_u = 2.0 * local_g[:, None] * model.cos_cav[None, :]
        for j in range(1, 13):
            term_g = paths[j][None, :] * phase_j
            if has_lw:
                term_g = term_g * coherence_envelope(lineshape_model, dl_arr, model.wave[None, :], j * opd_u)
            rc_g += term_g
            phase_j *= phase

        all_rc_g.append(rc_g)
        r2_g = rc_g.real ** 2 + rc_g.imag ** 2
        r2_g_c = r2_g - np.mean(r2_g, axis=1, keepdims=True)
        diff_raw = (r2_g[:, None, :] - r2_hat[None, :, :]) * w_norm[None, :, :]
        diff_ctr = (r2_g_c[:, None, :] - r2_hat_c[None, :, :]) * w_norm[None, :, :]
        all_costs_raw[f_i] = np.mean(diff_raw ** 2, axis=(1, 2))
        all_costs_ctr[f_i] = np.mean(diff_ctr ** 2, axis=(1, 2))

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

    # --- Step 2: 1D complex scan over dz_arm ---
    profile_scored = []
    for g_val, film, rc_cand in chosen_L:
        rc2_term = float(np.sum(w2_sum * (rc_cand.real ** 2 + rc_cand.imag ** 2)))
        cross_vec = rc_cand * np.conj(w2_rhat_sum)
        costs_dz = (c0_wls + rc2_term - 2.0 * (phasor_dz @ cross_vec).real) / (5.0 * len(wave_nm))
        minima_dz = np.r_[find_peaks(-costs_dz)[0], 0, n_cells_dz - 1]
        order_dz = minima_dz[np.argsort(costs_dz[minima_dz], kind="stable")[:3]]
        for idx_dz in order_dz:
            x_s = np.array([g_val, 0.0, 0.0, *film, float(dzs[idx_dz])]) / SCALE_8P
            profile_scored.append((energy_wls(x_s), x_s))

    profile_scored.sort(key=lambda r: r[0])
    profile_seeds = [x_s for _, x_s in profile_scored]

    # --- Step 3: 8D DE + multi-start bounded LS ---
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
    best_wls, wls_fallback = _select_best_converged(wls_runs, "rmse")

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
    best_ols, ols_fallback = _select_best_converged(ols_runs, "rmse")

    out = {
        "theta_wls": best_wls["parameters"],
        "wls_rmse": best_wls["rmse"],
        "wls_success": best_wls["success"],
        "wls_status": best_wls["status"],
        "wls_used_fallback": wls_fallback,
        "theta_ols": best_ols["parameters"],
        "ols_rmse": best_ols["rmse"],
        "ols_success": best_ols["success"],
        "ols_status": best_ols["status"],
        "ols_used_fallback": ols_fallback,
        "de_best": (de_res.x * SCALE_8P).tolist(),
    }

    inv_sig_floor = 1.0 / np.hypot(sigma_r, 0.01)

    if include_floor_reweight_control:
        def resid_wls_floor(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE_8P
            diff = (
                model.evaluate_complex(p, linewidth_fwhm_nm=linewidth_fwhm_nm, lineshape=lineshape_model) - r_hat
            ) * inv_sig_floor
            return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

        floor_runs = []
        for r in sorted(wls_runs, key=lambda row: row["rmse"])[:2]:
            fit_f = least_squares(
                resid_wls_floor, np.asarray(r["parameters"]) / SCALE_8P, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10
            )
            floor_runs.append({
                "parameters": (fit_f.x * SCALE_8P).tolist(),
                "chi2": float(np.sum(fit_f.fun ** 2)),
                "success": bool(fit_f.success),
                "status": int(fit_f.status),
            })
        best_floor, floor_fallback = _select_best_converged(floor_runs, "chi2")
        out["theta_wls_floor001"] = best_floor["parameters"]
        out["wls_floor001_success"] = best_floor["success"]
        out["wls_floor001_status"] = best_floor["status"]
        out["wls_floor001_used_fallback"] = floor_fallback

    if film_prior_nm is not None:
        prior = np.asarray(film_prior_nm, dtype=float)

        def resid_map(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE_8P
            diff = (
                model.evaluate_complex(p, linewidth_fwhm_nm=linewidth_fwhm_nm, lineshape=lineshape_model) - r_hat
            ) * inv_sig_floor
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
                "status": int(fit_m.status),
            })
        best_map, map_fallback = _select_best_converged(map_runs, "chi2")
        out["theta_map"] = best_map["parameters"]
        out["map_success"] = best_map["success"]
        out["map_status"] = best_map["status"]
        out["map_used_fallback"] = map_fallback

    out["seconds"] = time.perf_counter() - t0
    return out
