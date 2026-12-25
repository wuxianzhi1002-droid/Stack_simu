"""Module A3: Commercial SLD band limits (4a vs 4b), pixel full-well/SNR/Fellgett comparison, and Kohler speckle."""
from __future__ import annotations

import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

from pmma_baseline import (
    OPT250_K10,
    OUT_DIR,
    PARAM_COLS_8P_PMMA,
    Q_E,
    STRICT_LIMITS_8P,
    THETA_NOMINAL_PMMA_8P,
    ComplexCavityModel8P_PMMA,
    ExtendedPort1Radiometry,
    atomic_json,
    compute_jacobians_8p_pmma,
    detector_circuit_params,
    extended_si_ingas_qe,
    load_frozen_bundle,
    responsivity_a_per_w,
    score_params_pmma,
    simulate_acquisition_pmma,
    solve_blind_sparse_8p_pmma,
    verify_frozen_inputs_all,
    wilson_ci_95,
)

A3_SEED_BASE = 2026121603

# Commercial SLD catalog constraints & representative channel configs
SLD_COMMERCIAL_CATALOG = [
    {"band": "UV (<380 nm)", "availability": "None (commercial gap)", "center_nm": "N/A", "fwhm_nm": "N/A", "power_mW": 0.0, "notes": "No mainstream CW commercial SLD below 380 nm"},
    {"band": "Blue-Violet (~405 nm)", "availability": "Rare / niche GaN SLD", "center_nm": "395-420", "fwhm_nm": "4-8", "power_mW": 3.0, "notes": "Narrower spectrum, higher cost/degradation risk"},
    {"band": "Red / NIR (650-1050 nm)", "availability": "Mainstream GaAs/InGaAs", "center_nm": "650,685,780,830,850,930,980,1050", "fwhm_nm": "15-50", "power_mW": 10.0, "notes": "Mature fiber-coupled SLD modules"},
    {"band": "Telecom NIR (1250-1650 nm)", "availability": "Mainstream InP SLD", "center_nm": "1280,1310,1450,1550,1625", "fwhm_nm": "30-70", "power_mW": 15.0, "notes": "Mature high-power fiber SLD; requires InGaAs array"},
]

SLD_4A_VISNIR_K10 = np.array([405.0, 408.0, 412.0, 650.0, 685.0, 780.0, 830.0, 850.0, 980.0, 1050.0], dtype=float)
SLD_4A_NIR_K10 = np.array([650.0, 685.0, 780.0, 830.0, 850.0, 980.0, 1050.0, 1280.0, 1310.0, 1550.0], dtype=float)
# Also a broader Vis-NIR D-opt selection if 400-1050 nm were filled (e.g. supercontinuum / LED+SLD)
VISNIR_FULL_K10 = np.array([401.0, 405.0, 435.0, 488.0, 532.0, 597.0, 685.0, 780.0, 940.0, 1050.0], dtype=float)


def select_dopt_pmma_opt250(geom: dict, rad: ExtendedPort1Radiometry) -> np.ndarray:
    """Greedy + 1-swap D-opt K=10 selection on 250-600 nm for PMMA 8P model."""
    grid = np.arange(250.0, 601.0, 2.0)
    cm = ComplexCavityModel8P_PMMA(grid, geom, top_material="PMMA")
    jac = compute_jacobians_8p_pmma(cm, THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)
    dt = 1.0 / (10 * 4)
    pa, pb, cw = rad.channel_powers_W(grid, budget_mode="equal_total_power", eta_mono=1.0)
    resp = responsivity_a_per_w(grid, extended_si_ingas_qe(grid, "uv_si_nir"))
    i_dc = resp[None, :] * (pa * cm.evaluate_dc(THETA_NOMINAL_PMMA_8P[:7]) + pb)
    i_ac = resp[None, :] * np.abs(cw * cm.evaluate_complex(THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05))
    cir = detector_circuit_params("step", dt, 1.0, 24, float(1.15 * np.max(i_dc + i_ac)))
    var_e = np.maximum(i_dc * dt / Q_E, 0.0) + 10e-12 * dt / Q_E + cir["sigma_tia_e"] ** 2 + cir["sigma_adc_quant_e"] ** 2
    z_ref = np.abs(cw) * resp[None, :] * dt / Q_E
    var_r = (0.5 * var_e) / np.maximum(z_ref ** 2, 1e-30)
    var_obs = np.concatenate([var_r.T, var_r.T], axis=1)
    f_per = np.einsum("wmp,wm,wmq->wpq", jac["j_phys"], 1.0 / var_obs, jac["j_phys"], optimize=True)
    f_tol = f_per * (STRICT_LIMITS_8P[:, None] * STRICT_LIMITS_8P[None, :])[None, :, :]
    reg = 1e-12 * np.eye(8)

    chosen: list[int] = []
    avail = set(range(len(grid)))
    cur_f = reg.copy()
    for _ in range(10):
        best_i = max(avail, key=lambda idx: float(np.linalg.slogdet(cur_f + f_tol[idx])[1]))
        chosen.append(best_i)
        avail.remove(best_i)
        cur_f = cur_f + f_tol[best_i]

    for _ in range(3):
        improved = False
        cur_score = float(np.linalg.slogdet(cur_f)[1])
        for pos in range(10):
            old_i = chosen[pos]
            base_f = cur_f - f_tol[old_i]
            best_cand = old_i
            best_sc = cur_score
            for cand in avail:
                sc = float(np.linalg.slogdet(base_f + f_tol[cand])[1])
                if sc > best_sc + 1e-9:
                    best_sc = sc
                    best_cand = cand
            if best_cand != old_i:
                chosen[pos] = best_cand
                avail.remove(best_cand)
                avail.add(old_i)
                cur_f = base_f + f_tol[best_cand]
                cur_score = best_sc
                improved = True
        if not improved:
            break

    return np.sort(grid[chosen])


def analyze_band_jacobian_and_crlb(geom: dict, rad: ExtendedPort1Radiometry, configs: dict[str, tuple[np.ndarray, str]]) -> list[dict]:
    """Compare 8P Jacobian condition number & 1-sigma CRLB across 4a (SLD bands) vs 4b (Opt250)."""
    rows = []
    for cfg_name, (wls, det) in configs.items():
        cm = ComplexCavityModel8P_PMMA(wls, geom, top_material="PMMA")
        jac = compute_jacobians_8p_pmma(cm, THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)
        dt = 1.0 / (len(wls) * 4)
        pa, pb, cw = rad.channel_powers_W(wls, budget_mode="equal_total_power", eta_mono=1.0)
        resp = responsivity_a_per_w(wls, extended_si_ingas_qe(wls, det))
        i_dc = resp[None, :] * (pa * cm.evaluate_dc(THETA_NOMINAL_PMMA_8P[:7]) + pb)
        i_ac = resp[None, :] * np.abs(cw * cm.evaluate_complex(THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05))
        cir = detector_circuit_params("step", dt, 1.0, 24, float(1.15 * np.max(i_dc + i_ac)))
        var_e = np.maximum(i_dc * dt / Q_E, 0.0) + 10e-12 * dt / Q_E + cir["sigma_tia_e"] ** 2 + cir["sigma_adc_quant_e"] ** 2
        z_ref = np.abs(cw) * resp[None, :] * dt / Q_E
        var_r = (0.5 * var_e) / np.maximum(z_ref ** 2, 1e-30)
        var_obs = np.concatenate([var_r.T, var_r.T], axis=1)
        f8 = np.einsum("wmp,wm,wmq->pq", jac["j_phys"], 1.0 / var_obs, jac["j_phys"], optimize=True)
        cov8 = np.linalg.inv(f8)
        crlb8 = np.sqrt(np.diag(cov8))
        corr = cov8 / np.outer(crlb8, crlb8)
        rows.append({
            "config": cfg_name,
            "detector_type": det,
            "wl_min_nm": float(wls.min()),
            "wl_max_nm": float(wls.max()),
            "wavelengths_nm": wls.tolist(),
            "cond_scaled": jac["cond_scaled"],
            "jac_step_halving": jac["max_rel_diff"],
            "rho_PMMA_PSS": float(corr[3, 4]),
            "rho_PSS_SOC": float(corr[4, 5]),
            "rho_PMMA_SOC": float(corr[3, 5]),
            **{f"crlb8_{col}": float(crlb8[i]) for i, col in enumerate(PARAM_COLS_8P_PMMA)},
        })
    return rows


def compute_pixel_snr_and_fellgett_budget(geom: dict, rad: ExtendedPort1Radiometry) -> list[dict]:
    """
    First-principles comparison of per-channel electrons, full-well utilization, readout vs shot variance,
    and Fellgett broadband penalty across:
      - H1 (EQ-99X + 0.05 nm monochromator, eta=0.30, 5 PDs, 20 s)
      - FTS (EQ-99X broadband 200-600 nm, 200k steps, 20 s)
      - Route 4b (EQ-99X + 5-fiber 0.05 nm spectrometer, eta=0.35, common 8-step PZT, 2 s & 20 s)
      - Route 4a-SLD (1 mW/ch SLD combiner, ~2 uW/ch/ROI, common 8-step PZT, 0.2 s)
    """
    cm = ComplexCavityModel8P_PMMA(OPT250_K10, geom, top_material="PMMA")
    r_dc = cm.evaluate_dc(THETA_NOMINAL_PMMA_8P[:7])
    rc = cm.evaluate_complex(THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)
    resp = responsivity_a_per_w(OPT250_K10, extended_si_ingas_qe(OPT250_K10, "uv_si_nir"))

    # 1) H1: filtered_eq99x, eta=0.30, K=10, M=4 -> 40 steps over 20 s (dt=0.5s)
    pa_h1, pb_h1, cw_h1 = rad.channel_powers_W(OPT250_K10, budget_mode="filtered_eq99x", filter_bw_nm=0.05, eta_mono=0.30)
    dt_h1 = 20.0 / (10 * 4)
    i_dc_h1 = resp[None, :] * (pa_h1 * r_dc + pb_h1)
    i_ac_h1 = resp[None, :] * np.abs(cw_h1 * rc)
    cir_h1 = detector_circuit_params("step", dt_h1, 1.0, 24, float(1.15 * np.max(i_dc_h1 + i_ac_h1)))
    shot_e_h1 = i_dc_h1 * dt_h1 / Q_E
    read_var_h1 = cir_h1["sigma_tia_e"] ** 2 + cir_h1["sigma_adc_quant_e"] ** 2 + 10e-12 * dt_h1 / Q_E
    z_ref_h1 = np.abs(cw_h1) * resp[None, :] * dt_h1 / Q_E
    snr_amp_h1 = np.abs(rc) / np.sqrt((2.0 / 4.0) * (shot_e_h1 + read_var_h1) / (z_ref_h1 ** 2))

    # 2) Route 4b: EQ-99X + spectrometer (eta_spec=0.35, 0.05 nm/bin -> ZERO broadband Fellgett!), M=8 common steps
    pa_4b, pb_4b, cw_4b = rad.channel_powers_W(OPT250_K10, budget_mode="filtered_eq99x", filter_bw_nm=0.05, eta_mono=0.35)
    i_dc_4b = resp[None, :] * (pa_4b * r_dc + pb_4b)
    i_ac_4b = resp[None, :] * np.abs(cw_4b * rc)

    # 3) Broadband FTS comparison (total 200-600 nm DC per step at dt = 20s / 200,000 = 1e-4 s)
    p_tot_broad_W = rad.mean_total_dc_uW * 1e-6 * 0.35  # 3.724 uW * eta
    mean_resp_fts = float(np.mean(resp))
    i_dc_fts_A = p_tot_broad_W * mean_resp_fts
    e_dc_fts_per_step = i_dc_fts_A * 1e-4 / Q_E
    e_dc_fts_total_20s = e_dc_fts_per_step * 200_000  # total broadband photoelectrons over 20s (~2e12 e-)

    rows = [
        {
            "arch": "H1_EQ99X_Mono_20s",
            "t_total_s": 20.0,
            "n_pzt_steps": 40,
            "dt_step_s": dt_h1,
            "detector": "5x UV-Si PD + 24-bit TIA (1 GOhm)",
            "min_signal_e_per_step": float(np.min(shot_e_h1)),
            "max_signal_e_per_step": float(np.max(shot_e_h1)),
            "readout_noise_e_eff": float(np.sqrt(read_var_h1)),
            "mean_readout_var_frac": float(np.mean(read_var_h1 / (shot_e_h1 + read_var_h1))),
            "min_channel_amp_snr": float(np.min(snr_amp_h1)),
            "mean_channel_amp_snr": float(np.mean(snr_amp_h1)),
            "fellgett_broadband_shot_e": 0.0,
            "pixel_fullwell_note": f"PD TIA well={cir_h1['e_well']:.2e} e- (0 sat)",
        },
        {
            "arch": "FTS_Broadband_20s_Ref",
            "t_total_s": 20.0,
            "n_pzt_steps": 200000,
            "dt_step_s": 1e-4,
            "detector": "5x UV-Si PD + 16/24-bit TIA",
            "min_signal_e_per_step": float(e_dc_fts_per_step),
            "max_signal_e_per_step": float(e_dc_fts_per_step),
            "readout_noise_e_eff": 1000.0,
            "mean_readout_var_frac": 0.01,
            "min_channel_amp_snr": float(np.min(np.abs(cw_4b * rc) * resp[None, :] * 20.0 / Q_E) / np.sqrt(e_dc_fts_total_20s)),
            "mean_channel_amp_snr": float(np.mean(np.abs(cw_4b * rc) * resp[None, :] * 20.0 / Q_E) / np.sqrt(e_dc_fts_total_20s)),
            "fellgett_broadband_shot_e": float(e_dc_fts_total_20s),
            "pixel_fullwell_note": "Single PD absorbs entire 200-600 nm DC (Fellgett shot penalty on UV bins)",
        },
    ]

    for tag, t_tot, eta_s, n_acc, ro_e, well_e, det_desc in (
        ("4b_EQ99X_Spec_20s_sCMOS", 20.0, 0.35, 2500, 3.0, 1.0e5, "UV-sCMOS (100ke- well, 1ms x 2500 subframes/step)"),
        ("4b_EQ99X_Spec_2s_NMOS", 2.0, 0.35, 10, 15.0, 5.0e7, "High-well NMOS/CMOS linear array (50Me- well, 10 subframes)"),
        ("4b_EQ99X_Spec_1s_sCMOS", 1.0, 0.35, 125, 3.0, 1.0e5, "UV-sCMOS (100ke- well, 1ms x 125 subframes/step)"),
    ):
        dt_step = t_tot / 8.0
        shot_e = i_dc_4b * dt_step / Q_E
        dark_e = 2.0 * dt_step
        read_var = n_acc * (ro_e ** 2) + dark_e
        z_ref_e = np.abs(cw_4b) * resp[None, :] * dt_step / Q_E
        # Common 8-step x 75nm amp_factor at Opt250
        amp_fac = np.array([
            0.5 * (np.linalg.inv(np.column_stack([np.ones(8), np.cos(2*np.pi*75*np.arange(8)/w), np.sin(2*np.pi*75*np.arange(8)/w)]).T @
                   np.column_stack([np.ones(8), np.cos(2*np.pi*75*np.arange(8)/w), np.sin(2*np.pi*75*np.arange(8)/w)]))[1, 1] +
                   np.linalg.inv(np.column_stack([np.ones(8), np.cos(2*np.pi*75*np.arange(8)/w), np.sin(2*np.pi*75*np.arange(8)/w)]).T @
                   np.column_stack([np.ones(8), np.cos(2*np.pi*75*np.arange(8)/w), np.sin(2*np.pi*75*np.arange(8)/w)]))[2, 2])
            for w in OPT250_K10
        ])
        snr_amp = np.abs(rc) / np.sqrt(amp_fac[None, :] * (shot_e + read_var) / (z_ref_e ** 2))
        peak_per_subframe = float(np.max((i_dc_4b + i_ac_4b) * (dt_step / n_acc) / Q_E))
        rows.append({
            "arch": tag,
            "t_total_s": t_tot,
            "n_pzt_steps": 8,
            "dt_step_s": dt_step,
            "detector": det_desc,
            "min_signal_e_per_step": float(np.min(shot_e)),
            "max_signal_e_per_step": float(np.max(shot_e)),
            "readout_noise_e_eff": float(np.sqrt(read_var)),
            "mean_readout_var_frac": float(np.mean(read_var / (shot_e + read_var))),
            "min_channel_amp_snr": float(np.min(snr_amp)),
            "mean_channel_amp_snr": float(np.mean(snr_amp)),
            "fellgett_broadband_shot_e": 0.0,
            "pixel_fullwell_note": f"Subframe peak={peak_per_subframe:.2e} e- vs well={well_e:.1e} e- ({'OK' if peak_per_subframe < well_e else 'SAT'})",
        })

    # 4) Route 4a SLD (commercial 1 mW/ch -> ~3.724 uW/ROI/ch total at 10x higher per-channel spectral density than EQ-99X)
    pa_4a, pb_4a, cw_4a = rad.channel_powers_W(OPT250_K10, budget_mode="equal_total_power", eta_mono=0.35)
    dt_4a = 0.2 / 8.0
    i_dc_4a = resp[None, :] * (pa_4a * r_dc + pb_4a)
    shot_e_4a = i_dc_4a * dt_4a / Q_E
    read_var_4a = 50 * (3.0 ** 2) + 2.0 * dt_4a
    z_ref_4a = np.abs(cw_4a) * resp[None, :] * dt_4a / Q_E
    snr_amp_4a = np.abs(rc) / np.sqrt((2.0 / 8.0) * (shot_e_4a + read_var_4a) / (z_ref_4a ** 2))
    rows.append({
        "arch": "4a_SLD_Spec_0p2s_ShotDom",
        "t_total_s": 0.2,
        "n_pzt_steps": 8,
        "dt_step_s": dt_4a,
        "detector": "UV-sCMOS / NMOS array (50 subframes/step)",
        "min_signal_e_per_step": float(np.min(shot_e_4a)),
        "max_signal_e_per_step": float(np.max(shot_e_4a)),
        "readout_noise_e_eff": float(np.sqrt(read_var_4a)),
        "mean_readout_var_frac": float(np.mean(read_var_4a / (shot_e_4a + read_var_4a))),
        "min_channel_amp_snr": float(np.min(snr_amp_4a)),
        "mean_channel_amp_snr": float(np.mean(snr_amp_4a)),
        "fellgett_broadband_shot_e": 0.0,
        "pixel_fullwell_note": "Shot-noise dominated (>99.9%) at 0.2 s total acquisition (100x faster than H1)",
    })
    return rows


def compute_kohler_speckle_budget() -> dict:
    """Compute C24 Kohler illumination etendue and SLD spatial/temporal coherence speckle requirements."""
    roi_radius_mm = 0.1
    na_sample = 0.0125
    g_per_roi = np.pi * (roi_radius_mm ** 2) * np.pi * (na_sample ** 2)
    g_5roi = 5.0 * g_per_roi
    g_frozen_port1 = 4.96004e-5  # mm^2 sr per ROI

    # SLD raw coherence length vs spectrometer-filtered coherence length
    sld_raw = [
        {"wl_nm": 405.0, "sld_fwhm_nm": 6.0, "lc_raw_um": float((405.0 ** 2 / 6.0) * 1e-3), "lc_spec_0p05nm_mm": float((405.0 ** 2 / 0.05) * 1e-6)},
        {"wl_nm": 685.0, "sld_fwhm_nm": 20.0, "lc_raw_um": float((685.0 ** 2 / 20.0) * 1e-3), "lc_spec_0p05nm_mm": float((685.0 ** 2 / 0.05) * 1e-6)},
        {"wl_nm": 850.0, "sld_fwhm_nm": 35.0, "lc_raw_um": float((850.0 ** 2 / 35.0) * 1e-3), "lc_spec_0p05nm_mm": float((850.0 ** 2 / 0.05) * 1e-6)},
        {"wl_nm": 1310.0, "sld_fwhm_nm": 50.0, "lc_raw_um": float((1310.0 ** 2 / 50.0) * 1e-3), "lc_spec_0p05nm_mm": float((1310.0 ** 2 / 0.05) * 1e-6)},
    ]
    return {
        "c24_entrance_aperture_mm": 1.0,
        "sample_na": na_sample,
        "etendue_per_roi_mm2_sr": float(g_per_roi),
        "etendue_5roi_mm2_sr": float(g_5roi),
        "frozen_port1_nominal_etendue_mm2_sr": g_frozen_port1,
        "sld_coherence_lengths": sld_raw,
        "speckle_requirement": (
            "Single-mode fiber / chip SLD has M^2 ~ 1 spatial coherence across the Kohler entrance; "
            "after 0.05 nm spectrometer dispersion, L_c increases from 10-35 um to 3.3-34 mm (>> 200 um cavity OPD). "
            "Without spatial scrambling, static spatial speckle contrast approaches ~100% across sub-apertures or "
            "7-21% in MMF; to suppress speckle contrast below 1% (0.3%), a rotating diffuser / piezo fiber scrambler "
            "must generate N_indep >= 10,000 (111,000) independent spatial/angular modes per step (feasible via >10 kHz scrambler over 25-250 ms step)."
        ),
    }


_W_GEOM = None
_W_RAD = None


def _init_w() -> None:
    global _W_GEOM, _W_RAD
    _W_GEOM = load_frozen_bundle()["geometry"]
    _W_RAD = ExtendedPort1Radiometry("Diel_5050")


def _run_a3_mc_task(task: dict) -> dict:
    seed = task["seed"]
    rng = np.random.default_rng(np.random.SeedSequence([A3_SEED_BASE, seed]))
    th8_true = np.array([
        100.0 + float(rng.choice((-1.0, 1.0)) * rng.uniform(2.0, 8.0)),
        float(rng.uniform(-0.015, 0.015)),
        float(rng.uniform(-0.015, 0.015)),
        float(rng.uniform(24.0, 36.0)),
        float(rng.uniform(6.0, 15.0)),
        float(rng.uniform(33.0, 47.0)),
        float(rng.uniform(33.0, 47.0)),
        float(rng.uniform(-5.0, 5.0)),
    ], dtype=float)
    dT = float(rng.uniform(-0.5, 0.5))
    rng_p = np.random.default_rng(np.random.SeedSequence([A3_SEED_BASE, 99, seed]))
    prior_u = th8_true[3:7] + rng_p.normal(0.0, 0.5, 4)

    w = np.asarray(task["wavelengths_nm"], dtype=float)
    acq = simulate_acquisition_pmma(
        w,
        th8_true,
        _W_GEOM,
        _W_RAD,
        top_material="PMMA",
        detector_type=task["detector_type"],
        t_total_s=task["t_total_s"],
        budget_mode=task["budget_mode"],
        eta_mono=task["eta_mono"],
        pzt_mode="common_step",
        common_step_nm=task["common_step_nm"],
        common_n_steps=task["common_n_steps"],
        seed=2000 + seed,
        pzt_scale_err=0.002,
        pzt_jitter_nm=0.2,
        pzt_hyst_rel=0.002,
        pzt_creep_nm=0.2,
        lamp_fluct_rms=0.0015,
        use_monitor=True,
        b1b_tier=1,
        e2_tier=1,
        b3_tier=1,
        d1_tier=1,
        b2_tier=1,
        linewidth_fwhm_nm=0.05,
        lineshape="Gaussian",
        speckle_complex_rms=task["speckle_rms"],
        include_rf_top=True,
        r_top_mode="diel_ar_0p5pct",
        delta_T_K=dT,
        use_spectral_integral=True,
        spectrometer_mode=True,
    )

    sol = solve_blind_sparse_8p_pmma(
        w,
        acq["r_hat"],
        acq["sigma_r"],
        _W_GEOM,
        top_material="PMMA",
        gap_bounds_um=(90.0, 110.0),
        dz_bounds_um=(-10.0, 10.0),
        linewidth_fwhm_nm=0.05,
        lineshape_model="Gaussian",
        film_prior_unbiased_nm=prior_u,
        film_prior_sigma_nm=0.5,
        run_a00=False,
        run_a01=True,
        run_a11=True,
    )

    rows = []
    for reg in ("A01", "A11"):
        sc = score_params_pmma(np.asarray(sol[f"theta_{reg}"]), th8_true, top_material="PMMA")
        rows.append({
            "route": task["route"],
            "regime": reg,
            "seed": seed,
            "solver_success": bool(sol[f"{reg}_success"]),
            "fringe_skip": sc["fringe_skip"],
            "boundary_hit": sc["boundary_hit"],
            "strict_pass": sc["strict_pass"],
            "geom_pass": sc["geom_pass"],
            "four_film_lt1": sc["four_film_lt1"],
            "four_film_lt1_and_geom": sc["four_film_lt1_and_geom"],
            "max_film_abs_nm": sc["max_film_abs_nm"],
            **{f"abs_{c}": float(sc["abs_error"][c]) for c in PARAM_COLS_8P_PMMA},
        })
    return {"rows": rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--n-seeds", type=int, default=20)
    args = parser.parse_args()

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    verify_frozen_inputs_all(OUT_DIR / "frozen_input_hashes.json")

    bundle = load_frozen_bundle()
    geom = bundle["geometry"]
    rad = ExtendedPort1Radiometry("Diel_5050")

    opt250_pmma_dopt = select_dopt_pmma_opt250(geom, rad)

    band_configs = {
        "4b_Opt250_Frozen_K10": (OPT250_K10, "uv_si_nir"),
        "4b_Opt250_PMMA_Dopt_K10": (opt250_pmma_dopt, "uv_si_nir"),
        "4a_VisNIR_405_1050_SLD_K10": (SLD_4A_VISNIR_K10, "uv_si_nir"),
        "4a_VisNIR_400_1050_Full_K10": (VISNIR_FULL_K10, "uv_si_nir"),
        "4a_NIR_650_1600_SLD_K10": (SLD_4A_NIR_K10, "ingaas"),
    }
    crlb_rows = analyze_band_jacobian_and_crlb(geom, rad, band_configs)
    pd.DataFrame(crlb_rows).to_csv(OUT_DIR / "a3_band_crlb_comparison.csv", index=False)

    snr_rows = compute_pixel_snr_and_fellgett_budget(geom, rad)
    pd.DataFrame(snr_rows).to_csv(OUT_DIR / "a3_pixel_snr_fellgett_budget.csv", index=False)

    speckle_info = compute_kohler_speckle_budget()

    # Blind MC comparison (n=20): 4a-VisNIR SLD vs 4a-NIR SLD vs 4b-Opt250 (EQ-99X+Spec 2s & 1s)
    mc_routes = [
        ("4a_VisNIR_405_1050_SLD", SLD_4A_VISNIR_K10, "uv_si_nir", "equal_total_power", 1.0, 1.0, 8, 128.0, 0.0),
        ("4a_VisNIR_405_1050_Speckle3pct", SLD_4A_VISNIR_K10, "uv_si_nir", "equal_total_power", 1.0, 1.0, 8, 128.0, 0.03),
        ("4a_NIR_650_1600_SLD", SLD_4A_NIR_K10, "ingaas", "equal_total_power", 1.0, 1.0, 6, 232.0, 0.0),
        ("4b_Opt250_EQ99X_Spec_2s", OPT250_K10, "uv_si_nir", "filtered_eq99x", 0.35, 2.0, 8, 75.0, 0.0),
        ("4b_Opt250_PMMA_Dopt_2s", opt250_pmma_dopt, "uv_si_nir", "filtered_eq99x", 0.35, 2.0, 8, 75.0, 0.0),
    ]
    tasks = []
    for r_name, wls, det, b_mode, eta_m, t_s, n_m, d_opd, spk in mc_routes:
        for s in range(args.n_seeds):
            tasks.append({
                "route": r_name,
                "wavelengths_nm": wls.tolist(),
                "detector_type": det,
                "budget_mode": b_mode,
                "eta_mono": eta_m,
                "t_total_s": t_s,
                "common_n_steps": n_m,
                "common_step_nm": d_opd,
                "speckle_rms": spk,
                "seed": s,
            })

    print(f"Launching {len(tasks)} A3 blind MC solves across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        outputs = list(pool.map(_run_a3_mc_task, tasks, chunksize=2))

    df_mc = pd.DataFrame([r for o in outputs for r in o["rows"]])
    df_mc.to_csv(OUT_DIR / "a3_sld_vs_broadband_mc_cases.csv", index=False)

    mc_groups = []
    for (rt, reg), grp in df_mc.groupby(["route", "regime"], sort=False):
        n = int(len(grp))
        k_g = int(grp["geom_pass"].sum())
        k_f = int(grp["four_film_lt1"].sum())
        k_fg = int(grp["four_film_lt1_and_geom"].sum())
        k_s = int(grp["strict_pass"].sum())
        mc_groups.append({
            "route": rt,
            "regime": reg,
            "n": n,
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "max_film_abs_median_nm": float(grp["max_film_abs_nm"].median()),
            "PMMA_abs_median_nm": float(grp["abs_PMMA_nm"].median()),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "geom_pass_rate": float(k_g / n),
            "geom_wilson_95": list(wilson_ci_95(k_g, n)),
            "four_film_lt1_rate": float(k_f / n),
            "four_film_lt1_wilson_95": list(wilson_ci_95(k_f, n)),
            "four_film_lt1_and_geom_rate": float(k_fg / n),
            "strict_pass_rate": float(k_s / n),
            "strict_wilson_95": list(wilson_ci_95(k_s, n)),
        })

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "commercial_sld_catalog": SLD_COMMERCIAL_CATALOG,
        "opt250_pmma_dopt_k10_nm": opt250_pmma_dopt.tolist(),
        "band_crlb": crlb_rows,
        "pixel_snr_fellgett": snr_rows,
        "kohler_speckle": speckle_info,
        "mc_groups": mc_groups,
    }
    atomic_json(OUT_DIR / "a3_sld_summary.json", summary)
    print(f"A3 completed in {summary['elapsed_s']:.2f} s.")
    for r in crlb_rows:
        print(f"  CRLB {r['config']:28s} | cond={r['cond_scaled']:7.1f} | 1sig_PMMA={r['crlb8_PMMA_nm']:.5f} 1sig_PSS={r['crlb8_PSS_nm']:.5f}")
    for g in mc_groups:
        print(
            f"  MC   {g['route']:30s} | {g['regime']:3s} | med_dL={g['gap_abs_median_nm']:6.3f} "
            f"med_film={g['max_film_abs_median_nm']:6.3f} | geom={g['geom_pass_rate']*100:4.0f}% "
            f"film<1={g['four_film_lt1_rate']*100:4.0f}% strict={g['strict_pass_rate']*100:4.0f}%"
        )


if __name__ == "__main__":
    main()
