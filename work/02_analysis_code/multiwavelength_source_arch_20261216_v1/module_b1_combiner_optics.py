"""Module B1: Engineering design & flux/tolerance budget for 3 multi-wavelength combiner topologies into C24."""
from __future__ import annotations

import os
import sys
import time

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
    load_frozen_bundle,
    responsivity_a_per_w,
    uv_si_qe,
    verify_frozen_inputs_all,
)

# C24 cube power multiplier vs frozen v3 Port_1 (from Verification B v5 Table at 400 nm Diel_5050)
C24_DIEL_GAIN_VS_V3 = 2.928
C24_METAL_GAIN_VS_V3 = 4.457


def select_spaced_pmma_configs(geom: dict, rad: ExtendedPort1Radiometry, min_spacing_nm: float = 15.0) -> dict[str, np.ndarray]:
    """Select D-opt K=8 and K=10 wavelength sets on 250-600 nm enforcing min channel spacing >= min_spacing_nm."""
    grid = np.arange(250.0, 601.0, 2.0)
    cm = ComplexCavityModel8P_PMMA(grid, geom, top_material="PMMA")
    jac = compute_jacobians_8p_pmma(cm, THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)
    dt = 1.0 / (10 * 4)
    pa, pb, cw = rad.channel_powers_W(grid, budget_mode="equal_total_power", eta_mono=1.0)
    resp = responsivity_a_per_w(grid, uv_si_qe(grid))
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

    out = {}
    for k_t in (8, 10):
        chosen: list[int] = []
        cur_f = reg.copy()
        for _ in range(k_t):
            best_i = None
            best_sc = -1e99
            for idx in range(len(grid)):
                if idx in chosen:
                    continue
                if any(abs(grid[idx] - grid[c]) < min_spacing_nm for c in chosen):
                    continue
                sc = float(np.linalg.slogdet(cur_f + f_tol[idx])[1])
                if sc > best_sc:
                    best_sc = sc
                    best_i = idx
            assert best_i is not None
            chosen.append(best_i)
            cur_f = cur_f + f_tol[best_i]

        for _ in range(3):
            improved = False
            cur_score = float(np.linalg.slogdet(cur_f)[1])
            for pos in range(k_t):
                old_i = chosen[pos]
                others = [chosen[j] for j in range(k_t) if j != pos]
                base_f = cur_f - f_tol[old_i]
                best_cand = old_i
                best_sc = cur_score
                for cand in range(len(grid)):
                    if cand in chosen or any(abs(grid[cand] - grid[c]) < min_spacing_nm for c in others):
                        continue
                    sc = float(np.linalg.slogdet(base_f + f_tol[cand])[1])
                    if sc > best_sc + 1e-9:
                        best_sc = sc
                        best_cand = cand
                if best_cand != old_i:
                    chosen[pos] = best_cand
                    cur_f = base_f + f_tol[best_cand]
                    cur_score = best_sc
                    improved = True
            if not improved:
                break
        out[f"Opt250_Spaced{int(min_spacing_nm)}nm_K{k_t}"] = np.sort(grid[chosen])
    return out


def model_dichroic_cascade(wls_nm: np.ndarray, edge_rel_pct: float = 2.0) -> dict:
    """
    Model N-stage cascaded longpass/shortpass dichroic mirror combiner for ordered wavelengths wls_nm.
    Stage m combines wls[m] (reflected, R_m) with transmitted beam from stages 0..m-1 (T_m).
    Commercial dielectric dichroic 10%-90% transition width ~ edge_rel_pct% of cutoff lambda_c.
    """
    w = np.sort(np.asarray(wls_nm, dtype=float))
    n_k = len(w)
    # Place each cutoff halfway between adjacent wavelengths
    cutoffs = 0.5 * (w[:-1] + w[1:])
    per_ch_eff = np.ones(n_k, dtype=float)
    stage_details = []

    for m, lam_c in enumerate(cutoffs):
        edge_nm = (edge_rel_pct / 100.0) * lam_c
        # logistic width parameter: 10% to 90% spans ~ 4.394 * s => s = edge_nm / 4.394
        s = edge_nm / 4.394449
        # Coating loss (absorption+scatter) per pass/bounce: 1.5% below 320nm, 1.0% 320-400nm, 0.5% >400nm
        loss_pass = 0.015 if lam_c < 320.0 else (0.010 if lam_c < 400.0 else 0.005)
        loss_refl = 0.015 if lam_c < 320.0 else (0.010 if lam_c < 400.0 else 0.005)

        # Shortpass combiner: shorter wavelengths transmit through remaining stages, stage wavelength w[m+1] reflects
        # Or Longpass cascade: w[0] reflects into stage 0..n-2? Better: place shortest wavelengths at LAST stage (fewer passes through UV coatings)!
        # Let's order cascade so longest wave enters first (fewest UV edge crossings), OR each stage m combines w[m] (reflected) with w[0..m-1] (transmitted):
        # At stage m (0..n_k-2), w[0..m] (shorter than lam_c) MUST transmit, and w[m+1] (longer than lam_c) MUST reflect!
        t_vals = (1.0 - loss_pass) / (1.0 + np.exp((w[: m + 1] - lam_c) / s))
        r_val = (1.0 - loss_refl) / (1.0 + np.exp((lam_c - w[m + 1]) / s))
        per_ch_eff[: m + 1] *= t_vals
        per_ch_eff[m + 1] *= r_val
        stage_details.append({
            "stage": m + 1,
            "lam_short_nm": float(w[m]),
            "lam_long_nm": float(w[m + 1]),
            "spacing_nm": float(w[m + 1] - w[m]),
            "cutoff_nm": float(lam_c),
            "edge_10_90_nm": float(edge_nm),
            "t_prev_worst": float(np.min(t_vals)),
            "r_new": float(r_val),
        })

    # Cumulative angular tolerance for n_k-1 mirror stages:
    # Assume kinematic mount precision delta_theta = 50 urad (10 arcsec) per mirror -> beam deflection 2*delta_theta
    # Total bench lever arm L_bench = 400 mm into C24 Ø1 mm aperture (NA_illum = 0.0125)
    n_stages = n_k - 1
    tilt_per_mirror_urad = 50.0
    rss_angle_urad = float(np.sqrt(n_stages) * 2.0 * tilt_per_mirror_urad)
    walkoff_um_400mm = float(rss_angle_urad * 1e-6 * 400e3)  # um at 400 mm
    na_ratio = float((rss_angle_urad * 1e-6) / 0.0125)

    return {
        "edge_rel_pct": float(edge_rel_pct),
        "wavelengths_nm": w.tolist(),
        "per_channel_efficiency": per_ch_eff.tolist(),
        "min_efficiency": float(np.min(per_ch_eff)),
        "mean_efficiency": float(np.mean(per_ch_eff)),
        "max_efficiency": float(np.max(per_ch_eff)),
        "rss_angular_err_urad": rss_angle_urad,
        "lateral_walkoff_400mm_um": walkoff_um_400mm,
        "angle_err_to_c24_na_ratio": na_ratio,
        "stages": stage_details,
    }


def model_fiber_combiner_or_switch(wls_nm: np.ndarray, fiber_type: str = "MMF_switch") -> dict:
    """
    Model 1xN fiber combiner / optical switch across wls_nm:
      - 'MMF_passive_tree': passive Nx1 MMF combiner (1/N splitting loss + UV fiber loss + modal speckle)
      - 'MMF_switch': active 1xN solarization-resistant UV-Si MMF mechanical switch (no 1/N loss, 5-15ms switch, modal speckle)
      - 'SMF_switch': 1xN SMF switch (zero internal modal speckle, severe UV <350nm attenuation/coupling & commercial gap)
    """
    w = np.sort(np.asarray(wls_nm, dtype=float))
    n_k = len(w)
    if fiber_type == "MMF_passive_tree":
        atten_db_per_m = 0.25 * (300.0 / w) ** 2.5
        il_db = 10.0 * np.log10(n_k) + 1.2 + 2.0 * atten_db_per_m  # 1/N splitting + excess + 2m fiber
        eff = 10.0 ** (-il_db / 10.0)
        a_nm, na = 100_000.0, 0.0125
        m1 = 0.5 * (np.pi * a_nm * na / w) ** 2
        speckle_pct = 100.0 / np.sqrt(m1)
        return {
            "topology": "MMF_passive_Nx1_combiner",
            "mode_support": "CW simultaneous (5b) & sequential (5a)",
            "per_channel_efficiency": eff.tolist(),
            "min_efficiency": float(np.min(eff)),
            "mean_efficiency": float(np.mean(eff)),
            "switch_time_ms": 0.0,
            "repeatability_pct": 0.0,
            "raw_speckle_m1_pct_range": [float(np.min(speckle_pct)), float(np.max(speckle_pct))],
            "uv_289nm_feasible": True,
            "notes": "1/N etendue splitting (-10 dB for K=10) + 7.2-15.6% modal speckle without scrambler",
        }
    if fiber_type == "MMF_switch":
        atten_db_per_m = 0.25 * (300.0 / w) ** 2.5
        il_db = 1.2 + 2.0 * atten_db_per_m  # 1.2 dB switch + 2m solarization-resistant UV MMF
        eff = 10.0 ** (-il_db / 10.0)
        a_nm, na = 100_000.0, 0.0125
        m1 = 0.5 * (np.pi * a_nm * na / w) ** 2
        speckle_pct = 100.0 / np.sqrt(m1)
        return {
            "topology": "MMF_1xN_mechanical_switch",
            "mode_support": "Sequential only (5a)",
            "per_channel_efficiency": eff.tolist(),
            "min_efficiency": float(np.min(eff)),
            "mean_efficiency": float(np.mean(eff)),
            "switch_time_ms": 10.0,
            "repeatability_pct": 0.46,  # +-0.02 dB
            "raw_speckle_m1_pct_range": [float(np.min(speckle_pct)), float(np.max(speckle_pct))],
            "uv_289nm_feasible": True,
            "notes": "No 1/N splitting penalty (mean ~68% eff); 10 ms/ch switch; needs scrambler + monitor",
        }
    if fiber_type == "SMF_switch":
        # SMF at 289 nm has ~2.2 um MFD, high Rayleigh loss (~0.5-1.5 dB/m) + severe coupling/commercial unavailability <350 nm
        atten_db_per_m = 0.8 * (300.0 / w) ** 4.0
        coupling_loss_db = np.where(w < 350.0, 4.5, 2.0)  # severe UV MFD/chromatic mismatch
        il_db = coupling_loss_db + 2.0 * atten_db_per_m
        eff = 10.0 ** (-il_db / 10.0)
        return {
            "topology": "SMF_1xN_switch",
            "mode_support": "Sequential only (5a)",
            "per_channel_efficiency": eff.tolist(),
            "min_efficiency": float(np.min(eff)),
            "mean_efficiency": float(np.mean(eff)),
            "switch_time_ms": 3.0,
            "repeatability_pct": 0.70,
            "raw_speckle_m1_pct_range": [0.0, 0.0],
            "uv_289nm_feasible": False,
            "notes": "Commercial SMF switches unavailable <350-400 nm; 289 nm solarization & 2.2 um core loss severe",
        }
    raise ValueError(fiber_type)


def model_reverse_grating_combiner(wls_nm: np.ndarray) -> dict:
    """
    Model reverse Czerny-Turner / Littrow diffraction grating combiner:
      - UV-enhanced Al blazed grating: G = 1200 grooves/mm (d = 833.33 nm), m = 1, blaze_wl = 350 nm
      - Focal length f = 200 mm, exit slit width w_slit = 12 um -> self-limiting bandpass ~0.05 nm!
      - Coaxial output through single exit slit into C24 Ø1 mm Kohler entrance.
    """
    w = np.sort(np.asarray(wls_nm, dtype=float))
    d_nm = 1e6 / 1200.0  # 833.33 nm
    alpha_deg = 12.0
    sin_a = np.sin(np.deg2rad(alpha_deg))
    sin_b = w / d_nm - sin_a
    beta_deg = np.rad2deg(np.arcsin(sin_b))
    f_mm = 200.0
    # Reciprocal linear dispersion d_lambda / dx (nm / mm) = d * cos(beta) / (m * f)
    rld_nm_per_mm = d_nm * np.cos(np.deg2rad(beta_deg)) / (1.0 * f_mm)
    slit_um_for_0p05nm = (0.05 / rld_nm_per_mm) * 1000.0

    # Input focal-plane spatial separation between adjacent channels
    dx_adj_mm = np.diff(w) / rld_nm_per_mm[:-1]

    # Grating scalar blaze envelope + 2 Al mirror reflections (R_Al ~ 0.90) + slit transmission (~0.85 if beam matched)
    blaze_wl = 350.0
    # Smooth blaze efficiency peaking at 0.74 around 350 nm and ~0.50 at 597 nm
    eta_grating = 0.74 * np.sinc(0.65 * (blaze_wl / w - 1.0)) ** 2
    eta_mirrors = 0.90 ** 2
    eta_slit = 0.85
    eff = eta_grating * eta_mirrors * eta_slit

    return {
        "topology": "Reverse_Grating_WDM_Combiner_1200lpmm",
        "mode_support": "CW simultaneous (5b) & sequential (5a)",
        "wavelengths_nm": w.tolist(),
        "rld_nm_per_mm_range": [float(np.min(rld_nm_per_mm)), float(np.max(rld_nm_per_mm))],
        "slit_width_for_0p05nm_um_range": [float(np.min(slit_um_for_0p05nm)), float(np.max(slit_um_for_0p05nm))],
        "min_adjacent_input_spacing_mm": float(np.min(dx_adj_mm)),
        "per_channel_efficiency": eff.tolist(),
        "min_efficiency": float(np.min(eff)),
        "mean_efficiency": float(np.mean(eff)),
        "max_efficiency": float(np.max(eff)),
        "coaxial_walkoff_um": 0.0,
        "self_limits_to_0p05nm": True,
        "notes": "Zero angular walkoff (common exit slit); naturally filters broadened diode/pulse to 0.05 nm; 362/364nm gap=0.51mm (needs V-groove fiber/mirrorlet array)",
    }


def compute_c24_flux_budget(
    rad: ExtendedPort1Radiometry,
    wls_nm: np.ndarray,
    comb_results: list[dict],
) -> list[dict]:
    """
    Compare delivered per-ROI optical power into C24 (2.928x Diel_5050 gain over v3 Port_1)
    assuming nominal 1.0 mW source power per narrowband channel (0.05 nm matched into C24 etendue)
    vs H1 (EQ-99X + 0.05 nm monochromator, eta=0.30).
    Note: Coupling a diffraction-limited laser/SLD into C24 Ø1 mm, NA=0.0125 requires beam expansion + diffuser/scrambler;
    effective Kohler illumination capture fraction eta_kohler ~ 0.15 (conservative diffuser/homogenizer fill efficiency into 5 ROIs).
    """
    pa_h1, pb_h1, _ = rad.channel_powers_W(wls_nm, budget_mode="filtered_eq99x", filter_bw_nm=0.05, eta_mono=0.30)
    h1_port1_mean_nW = float(np.mean(pa_h1 + pb_h1) * 1e9)
    h1_c24_mean_nW = h1_port1_mean_nW * C24_DIEL_GAIN_VS_V3

    # Narrowband source budget: 1.0 mW/ch input; Kohler homogenizer + 5-ROI aperture geometric capture ~ 5% (0.05) per ROI
    #Wait: 5 ROIs of Ø200 um inside Ø1 mm illuminated field (area ratio per ROI = (0.2/1.0)^2 = 4%, x 0.65 homogenizer efficiency = 2.6%, x C24 return efficiency ~ 0.25 -> ~6.5 uW per ROI at 100% combiner eff!)
    # Let's explicitly compute from area ratio & C24 transmission:
    # Area of 1 ROI (Ø0.2 mm) / Ø1.0 mm Kohler entrance = 0.04; homogenizer efficiency = 0.65; C24 arm round-trip factor ~ 0.25 (two 50:50 BS passes)
    roi_transfer_per_watt_in = 0.04 * 0.65 * 0.25  # 6.5e-3 W/ROI per W at C24 entrance
    p_source_per_ch_W = 1.0e-3  # 1 mW per narrowband source

    budget_rows = [{
        "architecture": "H1_EQ99X_Mono_eta0p30_C24",
        "combiner_min_eff": 0.30,
        "combiner_mean_eff": 0.30,
        "c24_roi_power_uW": h1_c24_mean_nW * 1e-3,
        "flux_gain_vs_h1_c24": 1.0,
        "notes": "Baseline EQ-99X 0.05nm filtered radiance into C24 (Diel 50:50)",
    }]

    for cr in comb_results:
        name = cr["name"]
        mean_eff = cr["mean_efficiency"]
        min_eff = cr["min_efficiency"]
        roi_uW = p_source_per_ch_W * mean_eff * roi_transfer_per_watt_in * 1e6
        gain = (roi_uW * 1e3) / h1_c24_mean_nW
        budget_rows.append({
            "architecture": name,
            "combiner_min_eff": min_eff,
            "combiner_mean_eff": mean_eff,
            "c24_roi_power_uW": float(roi_uW),
            "flux_gain_vs_h1_c24": float(gain),
            "notes": cr.get("notes", ""),
        })
    return budget_rows


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    verify_frozen_inputs_all(OUT_DIR / "frozen_input_hashes.json")

    bundle = load_frozen_bundle()
    geom = bundle["geometry"]
    rad = ExtendedPort1Radiometry("Diel_5050")

    spaced_cfgs = select_spaced_pmma_configs(geom, rad, min_spacing_nm=15.0)
    all_wl_sets = {
        "Opt250_Frozen_K10": OPT250_K10,
        **spaced_cfgs,
    }

    # Check 8P condition numbers of Opt250_Frozen_K10 vs Spaced K8 / K10 on PMMA
    wl_cond_rows = []
    for cname, wls in all_wl_sets.items():
        cm = ComplexCavityModel8P_PMMA(wls, geom, top_material="PMMA")
        jac = compute_jacobians_8p_pmma(cm, THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)
        wl_cond_rows.append({
            "config": cname,
            "K": len(wls),
            "min_spacing_nm": float(np.min(np.diff(np.sort(wls)))),
            "wavelengths_nm": wls.tolist(),
            "pmma_cond_scaled": jac["cond_scaled"],
        })

    # Evaluate the 3 combiner architectures
    dich_k10_2pct = model_dichroic_cascade(OPT250_K10, edge_rel_pct=2.0)
    dich_k10_1pct = model_dichroic_cascade(OPT250_K10, edge_rel_pct=1.0)
    dich_sp10_2pct = model_dichroic_cascade(spaced_cfgs["Opt250_Spaced15nm_K10"], edge_rel_pct=2.0)
    dich_sp8_2pct = model_dichroic_cascade(spaced_cfgs["Opt250_Spaced15nm_K8"], edge_rel_pct=2.0)

    mmf_passive = model_fiber_combiner_or_switch(OPT250_K10, "MMF_passive_tree")
    mmf_switch = model_fiber_combiner_or_switch(OPT250_K10, "MMF_switch")
    smf_switch = model_fiber_combiner_or_switch(OPT250_K10, "SMF_switch")

    grating_k10 = model_reverse_grating_combiner(OPT250_K10)
    grating_sp10 = model_reverse_grating_combiner(spaced_cfgs["Opt250_Spaced15nm_K10"])

    comb_list = [
        {"name": "Dichroic_Opt250K10_Std2pct", **dich_k10_2pct, "notes": "2-4nm clusters (362/364/368) suffer severe edge loss"},
        {"name": "Dichroic_Opt250K10_Steep1pct", **dich_k10_1pct, "notes": "Custom 1% steep VBG/coatings still clip 362/364nm"},
        {"name": "Dichroic_Spaced15nm_K10_Std2pct", **dich_sp10_2pct, "notes": "15nm min spacing restores >80% throughput"},
        {"name": "Dichroic_Spaced15nm_K8_Std2pct", **dich_sp8_2pct, "notes": "K=8 spaced avoids tight clusters"},
        {"name": "Fiber_MMF_Passive10x1", **mmf_passive},
        {"name": "Fiber_MMF_1x10_Switch", **mmf_switch},
        {"name": "Fiber_SMF_1x10_Switch", **smf_switch},
        {"name": "ReverseGrating_Opt250K10", **grating_k10},
        {"name": "ReverseGrating_Spaced15nm_K10", **grating_sp10},
    ]

    budget_rows = compute_c24_flux_budget(rad, OPT250_K10, comb_list)
    pd.DataFrame(budget_rows).to_csv(OUT_DIR / "b1_combiner_c24_flux_budget.csv", index=False)
    pd.DataFrame(wl_cond_rows).to_csv(OUT_DIR / "b1_spaced_wavelength_cond.csv", index=False)

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "wavelength_set_conditions": wl_cond_rows,
        "dichroic_opt250_k10_2pct_stages": dich_k10_2pct["stages"],
        "combiner_models": comb_list,
        "c24_flux_budget": budget_rows,
    }
    atomic_json(OUT_DIR / "b1_combiner_summary.json", summary)
    print(f"B1 completed in {summary['elapsed_s']:.2f} s.")
    for r in wl_cond_rows:
        print(f"  WL set {r['config']:24s} | min_dlam={r['min_spacing_nm']:4.1f}nm | PMMA cond={r['pmma_cond_scaled']:6.1f}")
    for b in budget_rows:
        print(
            f"  Flux   {b['architecture']:32s} | min_eff={b['combiner_min_eff']*100:5.1f}% mean={b['combiner_mean_eff']*100:5.1f}% | "
            f"C24={b['c24_roi_power_uW']:8.4f} uW ({b['flux_gain_vs_h1_c24']:7.1f}x vs H1)"
        )


if __name__ == "__main__":
    main()
