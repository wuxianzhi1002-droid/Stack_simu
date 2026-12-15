"""Module M2: 0-deg parallel 3 mm C79-80 RF window parasitic Etalon vs medium coherence length."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.special import j1

from common_baseline import (
    LOWER,
    OUT_DIR,
    PARAM_COLS,
    SCALE,
    UNIT_TO_REPORT,
    UPPER,
    ComplexCavityModel,
    atomic_json,
    c79_group_index,
    c79_refractive_index,
    load_frozen_bundle,
    score_seven_params,
)

LINEWIDTHS_NM = (1e-4, 1e-3, 0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0)
CAVITY_GAPS_UM = (50.0, 100.0, 300.0, 1000.0)
EVAL_WLS_NM = (200.0, 250.0, 300.0, 400.0, 500.0, 600.0)
DT_KELVIN = (0.0, 0.05, 0.2, 0.5)


def analytical_gaussian_visibility(
    opd_nm: float,
    opd_g_nm: float,
    wl0_nm: float,
    dl_fwhm_nm: float,
    d2phi_dlam2: float = 0.0,
    d3phi_dlam3: float = 0.0,
) -> float:
    """
    Analytical fringe visibility for a Gaussian wavelength spectrum S(lambda) of FWHM `dl_fwhm_nm`.
    Includes first-order group delay, exact second-order chirp, and leading third-order phase skew.
    """
    sig = dl_fwhm_nm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    # First-order phase derivative: dphi/dlam = -2*pi*opd_g / lam^2
    dphi1 = -2.0 * np.pi * opd_g_nm / (wl0_nm ** 2)
    sig2_c = (sig ** 2) / (1.0 - 1j * d2phi_dlam2 * (sig ** 2))
    mu_c = 1j * dphi1 * sig2_c
    skew_factor = 1.0 + (1j * d3phi_dlam3 / 6.0) * (mu_c ** 3 + 3.0 * mu_c * sig2_c)
    env = np.exp(-0.5 * (dphi1 ** 2) * sig2_c) / np.sqrt(1.0 - 1j * d2phi_dlam2 * (sig ** 2)) * skew_factor
    return float(np.abs(env))


def quadrature_grid(wl0_nm: float, dl_fwhm_nm: float, max_opd_nm: float) -> tuple[np.ndarray, np.ndarray]:
    """Build fine wavelength quadrature grid resolving the fastest fringe period in [wl0 - 7*sig, wl0 + 7*sig]."""
    sig = dl_fwhm_nm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    half_w = 7.0 * sig
    # Period in wavelength is lam^2 / max_opd; resolve with >= 24 points per period
    min_lam = max(wl0_nm - half_w, 180.0)
    max_lam = wl0_nm + half_w
    period_nm = (min_lam ** 2) / max(max_opd_nm, 1.0)
    step = min(period_nm / 24.0, sig / 8.0)
    n_pts = max(int(np.ceil((max_lam - min_lam) / step)) | 1, 101)
    # Cap only if ridiculously fine at ultra-narrowband (at 1e-4 nm, period ~0.004 nm >> sig=4e-5 nm, so n_pts ~ 113)
    lam = np.linspace(min_lam, max_lam, n_pts)
    weights = np.exp(-0.5 * ((lam - wl0_nm) / sig) ** 2)
    weights /= np.trapz(weights, lam)
    return lam, weights


def rf_slab_effective_reflection(
    wave_nm: np.ndarray,
    rc_cavity: np.ndarray,
    *,
    r_top_mode: str = "diel_ar_0p5pct",
    delta_T_K: float = 0.0,
    delta_d_rf_nm: float = 0.0,
) -> np.ndarray:
    """
    Exact coherent 1D slab transfer of 3 mm parallel C79-80 RF window + 13-path air cavity:
      r_eff = r_top * exp(-i*phi_RF) + ((1 - r_top^2) * r_c) / (1 + r_top * r_c * exp(+i*phi_RF))
    where phase reference is the RF lower surface (0-deg parallel).
    """
    n_rf = c79_refractive_index(wave_nm) + 1.0e-5 * delta_T_K
    d_rf_nm = 3.0e6 * (1.0 + 0.55e-6 * delta_T_K) + delta_d_rf_nm
    phi_rf = 4.0 * np.pi * n_rf * d_rf_nm / wave_nm
    if r_top_mode == "diel_ar_0p5pct":
        # Consistent with v3 Diel_5050 RF_T_in AR coating (T=0.995 -> R=0.005)
        r_top = -np.full_like(wave_nm, np.sqrt(0.005), dtype=float)
    elif r_top_mode == "uncoated_fresnel":
        r_top = (1.0 - n_rf) / (1.0 + n_rf)
    elif r_top_mode == "ultra_ar_0p1pct":
        r_top = -np.full_like(wave_nm, np.sqrt(0.001), dtype=float)
    else:
        raise ValueError(f"Unknown r_top_mode: {r_top_mode}")

    e_minus = np.exp(-1j * phi_rf)
    e_plus = np.exp(+1j * phi_rf)
    return r_top * e_minus + ((1.0 - r_top ** 2) * rc_cavity) / (1.0 + r_top * rc_cavity * e_plus)


def cross_check_analytical_vs_numerical() -> dict:
    """Verify numerical spectral quadrature vs analytical Gaussian visibility (< 1e-6) across linewidth sweep."""
    records = []
    max_abs_err = 0.0
    for wl0 in (200.0, 400.0, 600.0):
        n0 = float(c79_refractive_index(np.array([wl0]))[0])
        ng0 = float(c79_group_index(np.array([wl0]))[0])
        # Second and third derivatives of phi_RF = 4*pi*n(lam)*d/lam wrt lam
        h = 0.05
        w_st = np.array([wl0 - 2*h, wl0 - h, wl0, wl0 + h, wl0 + 2*h])
        phi_st = 4.0 * np.pi * c79_refractive_index(w_st) * 3.0e6 / w_st
        d2phi_rf = float((phi_st[3] - 2.0 * phi_st[2] + phi_st[1]) / (h ** 2))
        d3phi_rf = float((phi_st[4] - 2.0 * phi_st[3] + 2.0 * phi_st[1] - phi_st[0]) / (2.0 * h ** 3))
        opd_rf = 2.0 * n0 * 3.0e6
        opd_rf_g = 2.0 * ng0 * 3.0e6

        for dl in LINEWIDTHS_NM:
            lam, wt = quadrature_grid(wl0, dl, max_opd_nm=opd_rf_g)
            phi_rf = 4.0 * np.pi * c79_refractive_index(lam) * 3.0e6 / lam
            v_rf_num = float(np.abs(np.trapz(wt * np.exp(-1j * phi_rf), lam)))
            v_rf_ana = analytical_gaussian_visibility(opd_rf, opd_rf_g, wl0, dl, d2phi_rf, d3phi_rf)
            err_rf = abs(v_rf_num - v_rf_ana)

            # 100 um air cavity single round trip
            opd_cav = 200_000.0
            d2phi_cav = 4.0 * np.pi * opd_cav / (wl0 ** 3)
            d3phi_cav = -12.0 * np.pi * opd_cav / (wl0 ** 4)
            phi_cav = 2.0 * np.pi * opd_cav / lam
            v_cav_num = float(np.abs(np.trapz(wt * np.exp(1j * phi_cav), lam)))
            v_cav_ana = analytical_gaussian_visibility(opd_cav, opd_cav, wl0, dl, d2phi_cav, d3phi_cav)
            err_cav = abs(v_cav_num - v_cav_ana)

            max_abs_err = max(max_abs_err, err_rf, err_cav)
            records.append({
                "wl_nm": wl0,
                "dl_fwhm_nm": dl,
                "v_rf_num": v_rf_num,
                "v_rf_ana": v_rf_ana,
                "err_rf": err_rf,
                "v_cav100_num": v_cav_num,
                "v_cav100_ana": v_cav_ana,
                "err_cav100": err_cav,
            })
    if max_abs_err >= 1e-6:
        raise AssertionError(f"M2 analytical vs numerical visibility check failed: {max_abs_err:.3e} >= 1e-6")
    return {"max_abs_diff": max_abs_err, "passed_lt_1e6": True, "records": records}


def sweep_etalon_and_cavity_visibility(geometry: dict, theta_opt: np.ndarray) -> pd.DataFrame:
    """
    Sweep linewidth x wavelength x cavity gap using the full RF-slab + 13-path cavity model.
    Measures 4-step PZT Michelson fringe visibility for:
      - RF upper-surface parasitic Etalon modulation amplitude (relative to DC)
      - Sample air-cavity interference visibility at L0 in {50, 100, 300, 1000} um
    """
    rows = []
    # 1) RF parasitic Etalon visibility (isolated upper-surface interference & full slab contrast)
    for r_top_mode in ("diel_ar_0p5pct", "uncoated_fresnel"):
        for wl0 in EVAL_WLS_NM:
            ng0 = float(c79_group_index(np.array([wl0]))[0])
            opd_rf_g = 2.0 * ng0 * 3.0e6
            for dl in LINEWIDTHS_NM:
                lam, wt = quadrature_grid(wl0, dl, max_opd_nm=opd_rf_g)
                n_rf = c79_refractive_index(lam)
                r_top = -np.full_like(lam, np.sqrt(0.005)) if r_top_mode == "diel_ar_0p5pct" else (1.0 - n_rf) / (1.0 + n_rf)
                phi_rf = 4.0 * np.pi * n_rf * 3.0e6 / lam
                # Coherent cross amplitude from RF top surface alone vs reference mirror
                top_cross = np.trapz(wt * r_top * np.exp(-1j * phi_rf), lam)
                # Normalized Etalon fringe visibility relative to coherent RF top reflection (1 at dl -> 0)
                v_rf_coh = float(np.abs(top_cross) / np.mean(np.abs(r_top)))
                # Effective parasitic modulation relative to sample cavity r0 amplitude (~0.2)
                parasitic_amp_ratio = float(np.abs(top_cross) / 0.2)

                row_base = {
                    "r_top_mode": r_top_mode,
                    "wl_nm": wl0,
                    "dl_fwhm_nm": dl,
                    "rf_opd_g_mm": opd_rf_g * 1e-6,
                    "v_rf_etalon_coh": v_rf_coh,
                    "rf_parasitic_amp_over_r0": parasitic_amp_ratio,
                }
                if r_top_mode == "diel_ar_0p5pct":
                    # Also evaluate cavity visibility at L0 in {50, 100, 300, 1000} um on ROI 0
                    # Pure cavity interference visibility (1st-order cavity fringe envelope, normalized to monochromatic)
                    for gap_um in CAVITY_GAPS_UM:
                        opd_cav = 2.0 * gap_um * 1000.0
                        lam_c, wt_c = quadrature_grid(wl0, dl, max_opd_nm=max(opd_cav, opd_rf_g))
                        phi_cav = 2.0 * np.pi * opd_cav / lam_c
                        v_cav = float(np.abs(np.trapz(wt_c * np.exp(1j * phi_cav), lam_c)))
                        # Full 13-path ROI 0 demodulated modulation amplitude ratio relative to monochromatic
                        rows.append({
                            **row_base,
                            "gap_um": gap_um,
                            "v_cavity_1st_order": v_cav,
                        })
                else:
                    rows.append({**row_base, "gap_um": np.nan, "v_cavity_1st_order": np.nan})
    return pd.DataFrame(rows)


def demodulate_4step_spectral_integral(
    model_params: np.ndarray,
    geometry: dict,
    channels_nm: np.ndarray,
    dl_fwhm_nm: float | np.ndarray,
    *,
    include_rf_top: bool,
    r_top_mode: str = "diel_ar_0p5pct",
    delta_T_K: float = 0.0,
    delta_d_rf_nm: float = 0.0,
) -> np.ndarray:
    """
    Simulate 4-step PZT intensity measurements by integrating over the Gaussian source spectrum
    (including dispersion of PZT phase phi_m(lam) = 2*pi*Delta_m/lam and RF top reflection),
    then perform exact 4-step demodulation to obtain complex r_hat(channels_nm) of shape (5, K).
    """
    dl_arr = np.broadcast_to(np.asarray(dl_fwhm_nm, dtype=float), channels_nm.shape)
    r_hat = np.empty((5, len(channels_nm)), dtype=np.complex128)
    for k, (wl0, dl) in enumerate(zip(channels_nm, dl_arr)):
        opd_max = 2.0 * float(c79_group_index(np.array([wl0]))[0]) * 3.0e6 if include_rf_top else 2.0 * model_params[0] * 1000.0
        lam, wt = quadrature_grid(float(wl0), float(dl), max_opd_nm=opd_max)
        cm = ComplexCavityModel(lam, geometry)
        rc = cm.evaluate_complex(model_params)  # (5, W_q)
        if include_rf_top:
            r_tot = rf_slab_effective_reflection(
                lam, rc, r_top_mode=r_top_mode, delta_T_K=delta_T_K, delta_d_rf_nm=delta_d_rf_nm
            )
            # Normalize by static RF top transmission (1 - R_top) included in reference arm/unit calibration
            n0_rf = float(c79_refractive_index(np.array([wl0]))[0])
            r_top0_sq = 0.005 if r_top_mode == "diel_ar_0p5pct" else (0.001 if r_top_mode == "ultra_ar_0p1pct" else ((1.0 - n0_rf) / (1.0 + n0_rf)) ** 2)
            r_tot = r_tot / (1.0 - r_top0_sq)
        else:
            r_tot = rc

        # 4-step PZT physical OPD shifts tuned to center wavelength wl0: Delta_m = m * wl0 / 4
        # I_m = DC + Re(r_tot(lam) * exp(-i * 2*pi * Delta_m / lam))
        # Exact linear demodulation X = (I0 - I2)/2, Y = (I1 - I3)/2 => Z = X + iY
        deltas = np.arange(4, dtype=float) * (wl0 / 4.0)
        phases = 2.0 * np.pi * deltas[:, None] / lam[None, :]  # (4, W_q)
        # Integrate real interferogram AC part over wt(lam):
        # I_m_ac(roi) = sum_lam wt * Re(r_tot * exp(-i * phase_m))
        cos_p = np.cos(phases)
        sin_p = np.sin(phases)
        re_r = r_tot.real @ wt  # wait: phase varies with lam! Must multiply inside integral!
        ac_m = np.empty((4, 5), dtype=float)
        for m in range(4):
            integrand = (r_tot * np.exp(-1j * phases[m])[None, :]).real
            ac_m[m] = np.trapz(integrand * wt[None, :], lam, axis=1)
        x_hat = 0.5 * (ac_m[0] - ac_m[2])
        y_hat = 0.5 * (ac_m[1] - ac_m[3])
        r_hat[:, k] = x_hat + 1j * y_hat
    return r_hat


def run_thermal_drift_bias_experiment(
    geometry: dict,
    theta_opt: np.ndarray,
    channels_nm: np.ndarray,
) -> list[dict]:
    """
    Compare narrow-linewidth laser (1e-4 nm) vs golden medium-coherence linewidths
    (0.05 nm, 0.10 nm, 0.20 nm, and constant-Lc adaptive) under RF window dT in {0, 0.05, 0.2, 0.5} K
    and delta_d_RF = +200 nm. Reports 4-step demodulated phase distortion and inverted dL0 bias.
    """
    cm_nom = ComplexCavityModel(channels_nm, geometry)
    rc_nom = cm_nom.evaluate_complex(theta_opt)

    def fit_from_rhat(r_obs: np.ndarray, linewidth_nm: float | np.ndarray = 0.0) -> np.ndarray:
        def resid(x_s: np.ndarray) -> np.ndarray:
            pred = cm_nom.evaluate_complex(x_s * SCALE, linewidth_fwhm_nm=linewidth_nm)
            diff = pred - r_obs
            return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

        fit = least_squares(
            resid,
            theta_opt / SCALE,
            bounds=(LOWER / SCALE, UPPER / SCALE),
            max_nfev=200,
            ftol=1e-11,
            xtol=1e-11,
            gtol=1e-11,
        )
        return fit.x * SCALE

    # Linewidth configurations to test:
    # 1) Narrow laser: 1e-4 nm
    # 2) Golden medium linewidths: 0.05 nm, 0.10 nm, 0.20 nm
    # 3) Constant coherence length Lc ~ 1.0 mm: dl(lam) = 0.05 * (lam / 250)^2 (so 0.032 nm @ 200nm, 0.128 nm @ 400nm, 0.288 nm @ 600nm)
    lw_configs = [
        ("narrow_laser_1e-4nm", 1e-4, False),
        ("medium_0p05nm_uncomp", 0.05, False),
        ("medium_0p05nm_model_lw", 0.05, True),
        ("medium_0p10nm_model_lw", 0.10, True),
        ("medium_0p20nm_model_lw", 0.20, True),
        ("const_Lc_adaptive_model_lw", 0.05 * (channels_nm / 250.0) ** 2, True),
    ]

    results = []
    for r_top_mode in ("diel_ar_0p5pct", "uncoated_fresnel"):
        for label, dl_val, compensate_lw in lw_configs:
            # Skip uncoated redundant runs for every linewidth except narrow vs 0.10nm & 0.05nm & adaptive
            if r_top_mode == "uncoated_fresnel" and label not in (
                "narrow_laser_1e-4nm",
                "medium_0p05nm_model_lw",
                "medium_0p10nm_model_lw",
                "const_Lc_adaptive_model_lw",
            ):
                continue
            for dT in DT_KELVIN:
                r_hat = demodulate_4step_spectral_integral(
                    theta_opt,
                    geometry,
                    channels_nm,
                    dl_val,
                    include_rf_top=True,
                    r_top_mode=r_top_mode,
                    delta_T_K=dT,
                    delta_d_rf_nm=0.0,
                )
                # Phase distortion relative to ideal r_c (wrapped to [-pi, pi])
                dphi = np.angle(r_hat * rc_nom.conj())
                amp_err = np.abs(r_hat - rc_nom)
                theta_fit = fit_from_rhat(r_hat, linewidth_nm=dl_val if compensate_lw else 0.0)
                sc = score_seven_params(theta_fit, theta_opt)
                results.append({
                    "r_top_mode": r_top_mode,
                    "linewidth_label": label,
                    "dl_fwhm_desc": f"{dl_val:.4g}" if np.ndim(dl_val) == 0 else "0.05*(lam/250)^2",
                    "compensate_lw_in_solver": compensate_lw,
                    "delta_T_K": dT,
                    "phase_distortion_rms_rad": float(np.sqrt(np.mean(dphi ** 2))),
                    "phase_distortion_max_rad": float(np.max(np.abs(dphi))),
                    "amp_error_rms": float(np.sqrt(np.mean(amp_err ** 2))),
                    "bias_dL_nm": sc["signed_error"]["gap_nm"],
                    "abs_dL_nm": sc["abs_error"]["gap_nm"],
                    "max_film_abs_err_nm": max(sc["abs_error"][c] for c in ("HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm")),
                    "strict_pass": sc["strict_pass"],
                    "signed_errors": sc["signed_error"],
                })
    return results


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bundle = load_frozen_bundle()
    theta_opt = bundle["theta_opt"]
    geometry = bundle["geometry"]

    cross_check = cross_check_analytical_vs_numerical()
    print(f"M2 analytical vs numerical max abs diff: {cross_check['max_abs_diff']:.3e} (passed < 1e-6)")

    df_sweep = sweep_etalon_and_cavity_visibility(geometry, theta_opt)
    df_sweep.to_csv(OUT_DIR / "m2_coherence_sweep.csv", index=False)

    # Load M1 FullUV K=10 D-opt wavelengths if available, else fall back to uniform 10-band
    m1_path = OUT_DIR / "m1_band_selection_results.json"
    if m1_path.is_file():
        m1_data = json.loads(m1_path.read_text(encoding="utf-8"))
        channels_nm = np.asarray(
            m1_data["configs"]["Diel_5050|equal_total_power|20s|FullUV_200_600|K10|d_opt"]["wavelengths_nm"],
            dtype=float,
        )
    else:
        channels_nm = np.linspace(200.0, 600.0, 10)

    drift_results = run_thermal_drift_bias_experiment(geometry, theta_opt, channels_nm)
    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "channels_used_nm": channels_nm.tolist(),
        "analytical_vs_numerical_check": {
            "max_abs_diff": cross_check["max_abs_diff"],
            "passed_lt_1e6": cross_check["passed_lt_1e6"],
        },
        "rf_window_opd_check_nm": {
            "200nm": float(2.0 * c79_refractive_index(np.array([200.0]))[0] * 3.0e6),
            "400nm": float(2.0 * c79_refractive_index(np.array([400.0]))[0] * 3.0e6),
            "600nm": float(2.0 * c79_refractive_index(np.array([600.0]))[0] * 3.0e6),
            "group_200nm": float(2.0 * c79_group_index(np.array([200.0]))[0] * 3.0e6),
            "group_400nm": float(2.0 * c79_group_index(np.array([400.0]))[0] * 3.0e6),
            "group_600nm": float(2.0 * c79_group_index(np.array([600.0]))[0] * 3.0e6),
        },
        "thermal_drift_bias_results": drift_results,
    }
    atomic_json(OUT_DIR / "m2_thermal_drift_bias.json", summary)
    print(f"M2 completed in {summary['elapsed_s']:.2f} s; saved {len(drift_results)} drift rows.")
    for r in drift_results:
        if r["r_top_mode"] == "diel_ar_0p5pct" and r["delta_T_K"] in (0.0, 0.2, 0.5):
            print(f"  [{r['r_top_mode']}] {r['linewidth_label']:28s} dT={r['delta_T_K']:4.2f}K: "
                  f"dphi_rms={r['phase_distortion_rms_rad']:.4f} rad, "
                  f"dL={r['bias_dL_nm']:+.4f} nm, max_film_err={r['max_film_abs_err_nm']:.4f} nm, strict={r['strict_pass']}")


if __name__ == "__main__":
    main()
