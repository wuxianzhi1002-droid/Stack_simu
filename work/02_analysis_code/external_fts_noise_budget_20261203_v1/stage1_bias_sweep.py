"""Stage 1 Step 0 (Zero-Injection DC Control) and Step 1 (All 24 Table 3-1 Bias Sweeps + Unit Sensitivities + ZPD 3-Estimator)."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import time

import numpy as np
from scipy.fft import rfft, irfft
from scipy.interpolate import CubicSpline
from scipy.special import j1

from physics_chain import (
    N_FFT, PointModel, compute_jacobian,
    load_frozen_bundle, local_refit, phase_projection_ratio,
)

OUT_DIR = Path(__file__).resolve().parents[3] / "work/04_results_and_datasets/external_fts_noise_budget_20261203_v1"

PARAM_COLS = ["gap_nm", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm"]


def theta_to_report_units(theta: np.ndarray) -> np.ndarray:
    out = np.asarray(theta, dtype=float).copy()
    out[0] *= 1000.0  # um -> nm
    return out


def c79_refractive_index(wave_nm: np.ndarray) -> np.ndarray:
    """Sellmeier index of Corning 7980 / C79-80 fused silica matching fit_seven_v1.py."""
    u = (wave_nm / 1000.0) ** 2
    terms = (
        (0.683740494, 0.004603528690),
        (0.420323613, 0.01339688560),
        (0.585027480, 64.49327320),
    )
    return np.sqrt(1.0 + sum(b * u / (u - c) for b, c in terms))


def air_refractive_index_uv(wave_nm: np.ndarray, delta_T_K: float = 0.0, delta_P_Pa: float = 0.0) -> np.ndarray:
    """
    Peck & Reeder (1972) UV-extended dry air refractivity (valid down to 185-230 nm),
    plus Edlen-type temperature/pressure scaling from standard dry air (288.15 K, 101325 Pa).
    """
    sig_um = 1000.0 / wave_nm  # um^-1
    n_minus_1_std = (
        5791817.0 / (238.0185 - sig_um ** 2)
        + 167909.0 / (57.362 - sig_um ** 2)
    ) * 1e-8
    T_K = 288.15 + delta_T_K
    P_Pa = 101325.0 + delta_P_Pa
    scale = (P_Pa / 101325.0) * (288.15 / T_K)
    return 1.0 + n_minus_1_std * scale


def remove_dc_polyfit(total_sig: np.ndarray, opd_sub: np.ndarray, deg: int) -> np.ndarray:
    """Estimate and subtract polynomial slow DC background of degree `deg` along OPD."""
    if deg == 0:
        return total_sig - np.mean(total_sig, axis=1, keepdims=True)
    x = opd_sub / np.max(np.abs(opd_sub))
    V = np.vander(x, deg + 1)
    coeffs, _, _, _ = np.linalg.lstsq(V, total_sig.T, rcond=None)
    bg = (V @ coeffs).T
    return total_sig - bg


def run_step0_zero_injection(bundle: dict, model: PointModel, jtj_inv: np.ndarray, j_phys: np.ndarray) -> dict:
    """Compare raw DC-subtracted FFT ratio against frozen direct-AC FFT ratio_8x."""
    opd_sub = bundle["opd_m"][:-1]
    s_tot = (bundle["sample_dc"] + bundle["sample_ac"])[:, :-1]
    r_tot = (bundle["ref_dc"] + bundle["ref_ac"])[:, :-1]
    mask = bundle["mask"]
    rho_ref = bundle["ratio_valid"]

    point_base = local_refit(model, bundle["theta_opt"], rho_ref)
    theta_p0 = theta_to_report_units(np.asarray(point_base["parameters"]))

    results = {
        "baseline_point_fit_at_ratio_8x": point_base["parameters"],
        "baseline_point_fit_rmse": point_base["rmse"],
        "methods": {},
    }
    for deg in (0, 2, 4, 8):
        s_ac_est = remove_dc_polyfit(s_tot, opd_sub, deg)
        r_ac_est = remove_dc_polyfit(r_tot, opd_sub, deg)
        s_spec = rfft(s_ac_est, axis=1)
        r_spec = rfft(r_ac_est, axis=1)
        rho_est = phase_projection_ratio(s_spec, r_spec, mask)
        drho = rho_est - rho_ref
        dtheta_lin = jtj_inv @ (j_phys.T @ drho.ravel())
        refit = local_refit(model, point_base["parameters"], rho_est)
        dtheta_refit = theta_to_report_units(np.asarray(refit["parameters"])) - theta_p0
        results["methods"][f"poly_deg_{deg}"] = {
            "spectral_drho_rms": float(np.sqrt(np.mean(drho ** 2))),
            "spectral_drho_max_abs": float(np.max(np.abs(drho))),
            "dc_est_max_abs_diff_sample": float(np.max(np.abs((s_tot - s_ac_est) - bundle["sample_dc"][:, :-1]))),
            "dc_est_max_abs_diff_ref": float(np.max(np.abs((r_tot - r_ac_est) - bundle["ref_dc"][:, :-1]))),
            "dtheta_lin": dict(zip(PARAM_COLS, dtheta_lin.tolist())),
            "dtheta_refit": dict(zip(PARAM_COLS, dtheta_refit.tolist())),
        }
    return results


def eval_point_film_n_k(model: PointModel, wave: np.ndarray, params: np.ndarray, rel_dn: float = 0.0, rel_dk: float = 0.0, abs_dk: float = 0.0) -> np.ndarray:
    """Evaluate 13-path PointModel with perturbed film n (real) and k (imag)."""
    from fit_seven_v1 import BUNDLE, extract
    mats = extract(BUNDLE / "frozen/interfaces.py", ("indices", "silica_n", "rt"), {"np": np})
    n_arr = mats["indices"](wave).copy()
    n_arr[0] = c79_refractive_index(wave)
    n_real = n_arr.real.copy()
    n_imag = n_arr.imag.copy()
    n_real[1:] *= (1.0 + rel_dn)
    n_imag[1:] = n_imag[1:] * (1.0 + rel_dk) + abs_dk
    n_pert = n_real + 1j * n_imag

    q = n_pert / np.sqrt(1.0 - (model.transverse / n_pert) ** 2 + 0j)
    r0 = (q[0] - q[1]) / (q[0] + q[1])
    tt = 4.0 * q[0] * q[1] / ((q[0] + q[1]) ** 2)
    reflect = mats["rt"](wave, n_pert[1:], tuple(params[3:]), model.transverse)[0]
    paths = [r0, *(tt * reflect * (-r0 * reflect) ** i for i in range(12))]
    dc = sum(np.abs(p) ** 2 for p in paths)
    terms = [2.0 * sum(paths[j + m] * paths[j].conj() for j in range(13 - m)) for m in range(1, 13)]

    slope = np.tan(np.deg2rad(params[1:3]))
    local = 1000.0 * params[0] + model.centers @ slope
    radius = model.radius_nm * np.linalg.norm(slope)
    phase = np.exp(1j * local[:, None] * model.q)
    phase_m = phase.copy()
    y = np.broadcast_to(dc, phase.shape).copy()
    for m, coeff in enumerate(terms, 1):
        z = m * model.q * radius
        avg = np.ones_like(z)
        np.divide(2.0 * j1(z), z, out=avg, where=np.abs(z) > 1e-14)
        y += (coeff * avg * phase_m).real
        phase_m *= phase
    return y


def eval_point_with_custom_layers_and_centers(
    model: PointModel,
    params: np.ndarray,
    centers_nm: np.ndarray | None = None,
    film_offsets_per_roi: np.ndarray | None = None,
    n_air_ratio: np.ndarray | None = None,
    rf_ghost_power_ratio: float = 0.0,
    rf_temp_k: float = 0.0,
    vib_sigma_L_nm: float = 0.0,
    vib_sigma_beta_deg: float = 0.0,
    drift_L_nm: float = 0.0,
    drift_beta_deg: float = 0.0,
) -> np.ndarray:
    """Flexible PointModel evaluator for B2, B3, B4, B5, D1 systematic perturbations."""
    centers = model.centers if centers_nm is None else centers_nm
    slope = np.tan(np.deg2rad(params[1:3]))
    local = 1000.0 * params[0] + centers @ slope
    if drift_L_nm != 0.0:
        local = local + 0.5 * drift_L_nm
    if drift_beta_deg != 0.0:
        d_slope = np.tan(np.deg2rad(np.array([0.5 * drift_beta_deg, 0.5 * drift_beta_deg])))
        local = local + centers @ d_slope

    radius = model.radius_nm * np.linalg.norm(slope)
    q_eff = model.q if n_air_ratio is None else (model.q * n_air_ratio)

    if vib_sigma_beta_deg != 0.0:
        sig_slope = np.tan(np.deg2rad(vib_sigma_beta_deg))
        local_sig_nm = np.sqrt(vib_sigma_L_nm ** 2 + (centers[:, 0] * sig_slope) ** 2 + (centers[:, 1] * sig_slope) ** 2)
    else:
        local_sig_nm = np.full(centers.shape[0], vib_sigma_L_nm)

    n_c79 = c79_refractive_index(model.wave) + 1.0e-5 * rf_temp_k
    d_rf_nm = 3.0e6 * (1.0 + 0.55e-6 * rf_temp_k)
    r_ghost = np.sqrt(rf_ghost_power_ratio) * np.exp(1j * 4.0 * np.pi * n_c79 * d_rf_nm / model.wave)

    y = np.zeros((centers.shape[0], len(model.wave)), dtype=float)
    from fit_seven_v1 import BUNDLE, extract
    mats = extract(BUNDLE / "frozen/interfaces.py", ("rt",), {"np": np})

    for roi in range(centers.shape[0]):
        film = tuple(params[3:] + (0.0 if film_offsets_per_roi is None else film_offsets_per_roi[roi]))
        reflect = mats["rt"](model.wave, model.n[1:], film, model.transverse)[0]
        if rf_temp_k != 0.0:
            n_mod = model.n.copy()
            n_mod[0] = n_c79
            q0 = n_mod[0] / np.sqrt(1.0 - (model.transverse / n_mod[0]) ** 2 + 0j)
            q1 = n_mod[1] / np.sqrt(1.0 - (model.transverse / n_mod[1]) ** 2 + 0j)
            r0 = (q0 - q1) / (q0 + q1)
            tt = 4.0 * q0 * q1 / ((q0 + q1) ** 2)
        else:
            r0 = model.r0
            tt = model.tt

        paths = [r0, *(tt * reflect * (-r0 * reflect) ** i for i in range(12))]
        if rf_ghost_power_ratio > 0.0:
            paths[0] = paths[0] + r_ghost

        dc = sum(np.abs(p) ** 2 for p in paths)
        terms = [2.0 * sum(paths[j + m] * paths[j].conj() for j in range(13 - m)) for m in range(1, 13)]
        phase = np.exp(1j * local[roi] * q_eff)
        phase_m = phase.copy()
        y_roi = dc.copy()
        for m, coeff in enumerate(terms, 1):
            z = m * q_eff * radius
            avg = np.ones_like(z)
            np.divide(2.0 * j1(z), z, out=avg, where=np.abs(z) > 1e-14)
            vib_att = np.exp(-0.5 * ((m * q_eff * local_sig_nm[roi]) ** 2))
            y_roi += (coeff * avg * vib_att * phase_m).real
            phase_m *= phase
        y[roi] = y_roi
    return y


def zpd_three_estimators(s_spec: np.ndarray, r_spec: np.ndarray, mask: np.ndarray, freq_valid: np.ndarray, ds_m_inv: float) -> dict:
    """Evaluate real_proj, mag_ratio, and direct linear-phase/Mertz phase correction."""
    s = s_spec[:, mask]
    r = r_spec[:, mask]
    real_proj = np.real(s * np.conj(r)) / (np.abs(r) ** 2)
    mag_ratio = np.abs(s) / np.abs(r)

    cross = s * np.conj(r)
    step_prod = cross[:, 1:] * np.conj(cross[:, :-1])
    mean_step = np.sum(step_prod, axis=1)
    d_phi = np.angle(mean_step)
    delta_hat_m = -d_phi / (2.0 * np.pi * ds_m_inv)
    s_corr = s * np.exp(+1j * 2.0 * np.pi * freq_valid[None, :] * delta_hat_m[:, None])
    phase_corr = np.real(s_corr * np.conj(r)) / (np.abs(r) ** 2)

    return {
        "real_proj": real_proj,
        "mag_ratio": mag_ratio,
        "phase_corr": phase_corr,
        "delta_hat_nm": (delta_hat_m * 1e9).tolist(),
    }


def run_step1_bias_sweep(bundle: dict, model: PointModel, jac_info: dict) -> dict:
    """Run all 24 Table 3-1 items + common-cause scenario + ZPD 3-estimator comparison."""
    wave = bundle["wave_valid"]
    freq = bundle["freq_valid"]
    mask = bundle["mask"]
    opd_sub = bundle["opd_m"][:-1]
    ds_m_inv = 1.0 / (N_FFT * 80e-9)
    theta_opt = bundle["theta_opt"]
    theta_opt_rep = theta_to_report_units(theta_opt)
    jtj_inv = jac_info["jtj_inv"]
    j_phys = jac_info["j_phys"]

    rho_model_base = model.evaluate(theta_opt)
    s_ac_base = bundle["sample_ac"][:, :-1]
    s_tot_base = (bundle["sample_dc"] + bundle["sample_ac"])[:, :-1]
    r_tot_base = (bundle["ref_dc"] + bundle["ref_ac"])[:, :-1]
    s_spec_base = bundle["sample_spec"]
    r_spec_base = bundle["ref_spec"]
    rho_data_base = bundle["ratio_valid"]

    w_eq = bundle["eq_df"]["wavelength_nm"].to_numpy(float)
    rad_eq = bundle["eq_df"]["approx_spectral_radiance_mW_mm2_sr_nm"].to_numpy(float)

    rows = []
    unit_rows = []

    def record_case(
        item_id: str,
        subsystem: str,
        name: str,
        tier: str,
        pert_value_str: str,
        unit_str: str,
        drho: np.ndarray,
        unit_denom: float | None = None,
        note: str = "",
        do_refit: bool = True,
    ):
        dtheta_lin = jtj_inv @ (j_phys.T @ drho.ravel())
        if do_refit:
            refit = local_refit(model, theta_opt, rho_model_base + drho)
            dtheta_refit = theta_to_report_units(np.asarray(refit["parameters"])) - theta_opt_rep
        else:
            dtheta_refit = dtheta_lin.copy()

        row = {
            "item_id": item_id,
            "subsystem": subsystem,
            "name": name,
            "tier": tier,
            "perturbation": pert_value_str,
            "unit": unit_str,
            "drho_rms": float(np.sqrt(np.mean(drho ** 2))),
            "drho_max_abs": float(np.max(np.abs(drho))),
            "note": note,
        }
        for k, col in enumerate(PARAM_COLS):
            row[f"lin_{col}"] = float(dtheta_lin[k])
            row[f"refit_{col}"] = float(dtheta_refit[k])
        rows.append(row)

        if tier == "medium" and unit_denom is not None and unit_denom > 0:
            urow = {"item_id": item_id, "subsystem": subsystem, "name": name, "per_unit": unit_str}
            for k, col in enumerate(PARAM_COLS):
                urow[f"sens_{col}_per_unit"] = float(dtheta_refit[k] / unit_denom)
            unit_rows.append(urow)

    def drho_from_ac(s_ac_mod: np.ndarray) -> np.ndarray:
        s_sp = rfft(s_ac_mod, axis=1)
        return phase_projection_ratio(s_sp, r_spec_base, mask) - rho_data_base

    # A1: High-freq source fluctuation (stochastic, 1-sigma evaluated in random covariance)
    for tier, val in [("low", 0.0005), ("medium", 0.0015), ("high", 0.0050)]:
        record_case("A1", "Source", "High-freq source fluctuation", tier, f"{val}", "rel_rms", np.zeros_like(rho_data_base), note="Stochastic term; 1-sigma evaluated in random covariance", do_refit=False)

    # A2a: Source center shift between scans
    for tier, val in [("low", 0.005), ("medium", 0.020), ("high", 0.100)]:
        w0 = np.interp(wave, w_eq, rad_eq)
        w1 = np.interp(wave - val, w_eq, rad_eq)
        gain = w1 / w0
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= gain[None, :]
        s_ac_mod = irfft(s_mod, n=N_FFT, axis=1)
        drho = phase_projection_ratio(rfft(s_ac_mod, axis=1), r_spec_base, mask) - rho_data_base
        record_case("A2a", "Source", "Source center shift (between scans)", tier, f"{val}", "nm", drho, unit_denom=val)

    # A2b: Source spectral shape distortion between scans
    for tier, val in [("low", 0.001), ("medium", 0.003), ("high", 0.010)]:
        shape = 1.0 + val * np.sin(np.pi * (wave - 200.0) / 400.0)
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= shape[None, :]
        drho = phase_projection_ratio(s_mod, r_spec_base, mask) - rho_data_base
        record_case("A2b", "Source", "Source spectral shape distortion", tier, f"{val}", "rel_peak", drho, unit_denom=val)

    # A3: In-scan linear source power drift (isolated relative to deg-4 DC control)
    t_norm = np.linspace(-0.5, 0.5, N_FFT)[None, :]
    s_ac_0 = remove_dc_polyfit(s_tot_base, opd_sub, 4)
    r_ac_0 = remove_dc_polyfit(r_tot_base, opd_sub, 4)
    rho_0 = phase_projection_ratio(rfft(s_ac_0, axis=1), rfft(r_ac_0, axis=1), mask)
    r_spec_0 = rfft(r_ac_0, axis=1)
    for tier, val in [("low", 0.001), ("medium", 0.003), ("high", 0.010)]:
        s_tot_mod = s_tot_base * (1.0 + val * t_norm)
        s_ac_est = remove_dc_polyfit(s_tot_mod, opd_sub, 4)
        rho_est = phase_projection_ratio(rfft(s_ac_est, axis=1), r_spec_0, mask)
        record_case("A3", "Source", "In-scan linear source power drift", tier, f"{val}", "rel_drift", rho_est - rho_0, unit_denom=val)

    # B1a: Film refractive index n relative perturbation
    for tier, val in [("low", 0.0002), ("medium", 0.0005), ("high", 0.0020)]:
        y_pert = eval_point_film_n_k(model, wave, theta_opt, rel_dn=val)
        record_case("B1a", "Sample/Film", "Film refractive index n perturbation", tier, f"{val}", "rel_dn", y_pert - rho_model_base, unit_denom=val)

    # B1b: Film extinction coefficient k perturbation (rel + abs dk)
    for tier, (rel_k, abs_k) in [("low", (0.005, 1e-4)), ("medium", (0.010, 3e-4)), ("high", (0.050, 1e-3))]:
        y_pert = eval_point_film_n_k(model, wave, theta_opt, rel_dk=rel_k, abs_dk=abs_k)
        record_case("B1b", "Sample/Film", "Film extinction k (rel + abs dk)", tier, f"{rel_k} / {abs_k}", "rel_dk", y_pert - rho_model_base, unit_denom=rel_k)

    # B2a: Sample cavity drift + vibration
    for tier, (dl, vl) in [("low", (0.2, 0.1)), ("medium", (0.5, 0.3)), ("high", (2.0, 1.0))]:
        y_pert = eval_point_with_custom_layers_and_centers(model, theta_opt, drift_L_nm=dl, vib_sigma_L_nm=vl)
        record_case("B2a", "Sample/Cavity", "In-scan cavity drift + vibration", tier, f"{dl} / {vl}", "nm", y_pert - rho_model_base, unit_denom=dl)

    # B2b: Sample tilt drift + vibration (per-axis independent)
    for tier, (db, vb) in [("low", (2e-4, 1e-4)), ("medium", (5e-4, 3e-4)), ("high", (2e-3, 1e-3))]:
        y_pert = eval_point_with_custom_layers_and_centers(model, theta_opt, drift_beta_deg=db, vib_sigma_beta_deg=vb)
        record_case("B2b", "Sample/Cavity", "In-scan per-axis tilt drift + vib", tier, f"{db} / {vb}", "deg", y_pert - rho_model_base, unit_denom=db)

    # B3: Cavity air refractive index residual
    n_air_std = air_refractive_index_uv(wave, 0.0, 0.0)
    for tier, ppm in [("low", 1.0), ("medium", 3.0), ("high", 10.0)]:
        n_ratio = (n_air_std + ppm * 1e-6) / n_air_std
        y_pert = eval_point_with_custom_layers_and_centers(model, theta_opt, n_air_ratio=n_ratio)
        record_case("B3", "Sample/Cavity", "Cavity air refractive index residual", tier, f"{ppm}", "ppm", y_pert - rho_model_base, unit_denom=ppm)

    # B4: 5-ROI spatial film thickness gradient (correlated X-axis gradient across 4 layers)
    x_norm = model.centers[:, 0] / 250_000.0
    for tier, grad_nm in [("low", 0.05), ("medium", 0.15), ("high", 0.50)]:
        offsets = np.outer(x_norm, np.full(4, grad_nm))
        y_pert = eval_point_with_custom_layers_and_centers(model, theta_opt, film_offsets_per_roi=offsets)
        record_case("B4", "Sample/Film", "5-ROI correlated film thickness gradient", tier, f"{grad_nm}", "nm_edge", y_pert - rho_model_base, unit_denom=grad_nm)

    # B5: 3 mm RF window coherent ghost + thermal dispersion
    for tier, (g_p, dT) in [("low", (1e-5, 0.2)), ("medium", (5e-5, 0.5)), ("high", (2e-4, 2.0))]:
        y_pert = eval_point_with_custom_layers_and_centers(model, theta_opt, rf_ghost_power_ratio=g_p, rf_temp_k=dT)
        record_case("B5", "RF Window", "3 mm RF window coherent ghost + dT", tier, f"{g_p} / {dT} K", "power_ratio", y_pert - rho_model_base, unit_denom=g_p)

    # C1: OPD linear scale error (ppm)
    for tier, ppm in [("low", 2.0), ("medium", 5.0), ("high", 15.0)]:
        eps = ppm * 1e-6
        m_scaled = PointModel(wave * (1.0 + eps), bundle["geometry"])
        y_pert = m_scaled.evaluate(theta_opt)
        record_case("C1", "External FTS", "OPD linear scale error", tier, f"{ppm}", "ppm", y_pert - rho_model_base, unit_denom=ppm)

    # C2a: OPD random jitter (Debye-Waller mean envelope attenuation)
    for tier, sig_nm in [("low", 0.5), ("medium", 1.5), ("high", 4.0)]:
        sig_m = sig_nm * 1e-9
        dw = np.exp(-2.0 * (np.pi * freq * sig_m) ** 2)
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= dw[None, :]
        drho = phase_projection_ratio(s_mod, r_spec_base, mask) - rho_data_base
        record_case("C2a", "External FTS", "OPD random step jitter (DW envelope)", tier, f"{sig_nm}", "nm_rms", drho, unit_denom=sig_nm, note="Mean Debye-Waller attenuation; random noise in covariance")

    # C2b: OPD periodic guideway error (100 um period)
    for tier, a_nm in [("low", 0.5), ("medium", 1.5), ("high", 5.0)]:
        a_m = a_nm * 1e-9
        delta_opd = a_m * np.sin(2.0 * np.pi * opd_sub / 100e-6)
        s_ac_per = np.empty_like(s_ac_base)
        for ch in range(5):
            cs = CubicSpline(opd_sub, s_ac_base[ch])
            s_ac_per[ch] = cs(np.clip(opd_sub + delta_opd, opd_sub[0], opd_sub[-1]))
        drho = drho_from_ac(s_ac_per)
        record_case("C2b", "External FTS", "OPD periodic guideway error (100 um)", tier, f"{a_nm}", "nm_peak", drho, unit_denom=a_nm)

    # C3: Moving-mirror dynamic tilt across +/-4 mm stroke (6 mm beam aperture)
    d_beam_m = 6.0e-3
    for tier, urad in [("low", 2.0), ("medium", 5.0), ("high", 15.0)]:
        th_rad = urad * 1e-6
        z_tilt = 2.0 * np.pi * freq * d_beam_m * (th_rad * 0.5)
        m_tilt = np.ones_like(z_tilt)
        np.divide(2.0 * j1(z_tilt), z_tilt, out=m_tilt, where=np.abs(z_tilt) > 1e-12)
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= m_tilt[None, :]
        drho = phase_projection_ratio(s_mod, r_spec_base, mask) - rho_data_base
        record_case("C3", "External FTS", "Moving-mirror dynamic tilt (6 mm beam)", tier, f"{urad}", "urad", drho, unit_denom=urad)

    # C4a: 45-deg BS vs compensator thickness mismatch (uncalibrated differential)
    n_c79 = c79_refractive_index(wave)
    sin_th = np.sin(np.deg2rad(45.0))
    cos_45_glass = np.sqrt(1.0 - (sin_th / n_c79) ** 2)
    for tier, dd_um in [("low", 0.5), ("medium", 1.5), ("high", 5.0)]:
        opd_glass_m = 2.0 * (dd_um * 1e-6) * (n_c79 / cos_45_glass - 1.0 / np.cos(np.deg2rad(45.0)))
        phi_bs = 2.0 * np.pi * freq * opd_glass_m
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= np.exp(1j * phi_bs[None, :])
        drho = phase_projection_ratio(s_mod, r_spec_base, mask) - rho_data_base
        record_case("C4a", "External FTS", "45-deg BS/comp thickness mismatch (uncal)", tier, f"{dd_um}", "um", drho, unit_denom=dd_um, note="Cancels if identical in sample and ref scans")

    # C4b: Compensator installation tilt mismatch (uncalibrated differential)
    for tier, dalpha_deg in [("low", 0.02), ("medium", 0.05), ("high", 0.15)]:
        th_new = np.deg2rad(45.0 + dalpha_deg)
        th_nom = np.deg2rad(45.0)
        cos_g_new = np.sqrt(1.0 - (np.sin(th_new) / n_c79) ** 2)
        cos_g_nom = np.sqrt(1.0 - (np.sin(th_nom) / n_c79) ** 2)
        opd_tilt_m = 2.0 * 3.0e-3 * n_c79 * (1.0 / cos_g_new - 1.0 / cos_g_nom)
        phi_tilt = 2.0 * np.pi * freq * opd_tilt_m
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= np.exp(1j * phi_tilt[None, :])
        drho = phase_projection_ratio(s_mod, r_spec_base, mask) - rho_data_base
        record_case("C4b", "External FTS", "Compensator tilt mismatch (uncal)", tier, f"{dalpha_deg}", "deg", drho, unit_denom=dalpha_deg)

    # C4c: BS coating polarization phase + coherent BS ghost
    for tier, (phi_pol, g_bs) in [("low", (0.01, 1e-4)), ("medium", (0.03, 5e-4)), ("high", (0.10, 2e-3))]:
        phi_tot = phi_pol * (400.0 / wave) + np.sqrt(g_bs) * np.sin(4.0 * np.pi * n_c79 * 3.0e-3 / (wave * 1e-9))
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= np.exp(1j * phi_tot[None, :])
        drho = phase_projection_ratio(s_mod, r_spec_base, mask) - rho_data_base
        record_case("C4c", "External FTS", "BS coating pol phase + ghost", tier, f"{phi_pol} rad / {g_bs}", "rad", drho, unit_denom=phi_pol)

    # C5: ZPD sub-step offset sweep across {0, 0.5, 1, 2, 5, 10, 30} nm with 3-estimator comparison
    zpd_rows = []
    mag_base = np.abs(s_spec_base[:, mask]) / np.abs(r_spec_base[:, mask])
    for dz_nm in (0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0):
        dz_m = dz_nm * 1e-9
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= np.exp(-1j * 2.0 * np.pi * freq[None, :] * dz_m)
        est = zpd_three_estimators(s_mod, r_spec_base, mask, freq, ds_m_inv)
        for est_name in ("real_proj", "mag_ratio", "phase_corr"):
            base = mag_base if est_name == "mag_ratio" else rho_data_base
            drho_z = est[est_name] - base
            dtheta_lin = jtj_inv @ (j_phys.T @ drho_z.ravel())
            refit = local_refit(model, theta_opt, rho_model_base + drho_z)
            dtheta_ref = theta_to_report_units(np.asarray(refit["parameters"])) - theta_opt_rep
            zpd_rows.append({
                "dzpd_nm": dz_nm,
                "estimator": est_name,
                "delta_hat_mean_nm": float(np.mean(est["delta_hat_nm"])),
                "drho_rms": float(np.sqrt(np.mean(drho_z ** 2))),
                **{f"lin_{c}": float(dtheta_lin[k]) for k, c in enumerate(PARAM_COLS)},
                **{f"refit_{c}": float(dtheta_ref[k]) for k, c in enumerate(PARAM_COLS)},
            })
        if dz_nm in (2.0, 5.0, 30.0):
            tier = {2.0: "low", 5.0: "medium", 30.0: "high"}[dz_nm]
            drho_rp = zpd_three_estimators(s_mod, r_spec_base, mask, freq, ds_m_inv)["real_proj"] - rho_data_base
            record_case("C5", "External FTS", "ZPD sub-step offset (real_proj)", tier, f"{dz_nm}", "nm", drho_rp, unit_denom=dz_nm, note="10 and 30 nm are stress cases")

    # D1: 5-ROI array registration mapped to sample plane
    c_nom = model.centers.copy()
    for tier, (sh_um, sc, rot_deg) in [("low", (1.0, 0.001, 0.1)), ("medium", (3.0, 0.003, 0.3)), ("high", (10.0, 0.010, 1.0))]:
        th_r = np.deg2rad(rot_deg)
        R_mat = np.array([[np.cos(th_r), -np.sin(th_r)], [np.sin(th_r), np.cos(th_r)]])
        c_mod = (1.0 + sc) * (c_nom @ R_mat.T) + np.array([sh_um * 1000.0, -0.5 * sh_um * 1000.0])
        y_pert = eval_point_with_custom_layers_and_centers(model, theta_opt, centers_nm=c_mod)
        record_case("D1", "Backend/Fiber", "5-ROI registration (shift+scale+rot)", tier, f"{sh_um}um/{sc}/{rot_deg}deg", "scale_rel", y_pert - rho_model_base, unit_denom=sc)

    # D2a: 5x5 fiber crosstalk matrix
    for tier, xtalk in [("low", 0.001), ("medium", 0.003), ("high", 0.010)]:
        M = np.eye(5)
        for i_r in range(1, 5):
            M[0, i_r] = xtalk
            M[i_r, 0] = xtalk
        M /= M.sum(axis=1, keepdims=True)
        s_xt = np.einsum("ij,jk->ik", M, s_spec_base[:, mask])
        r_xt = np.einsum("ij,jk->ik", M, r_spec_base[:, mask])
        rho_xt = np.real(s_xt * np.conj(r_xt)) / (np.abs(r_xt) ** 2)
        record_case("D2a", "Backend/Fiber", "5-ROI optical crosstalk", tier, f"{xtalk}", "off_diag", rho_xt - rho_data_base, unit_denom=xtalk)

    # D2b: Multimode fiber slow transmission differential drift
    for tier, drift in [("low", 0.0005), ("medium", 0.0015), ("high", 0.0050)]:
        ch_pat = np.array([1.0, -1.0, 0.5, -0.5, 0.2]) * drift
        s_mod = s_spec_base.copy()
        s_mod[:, mask] *= (1.0 + ch_pat[:, None])
        drho = phase_projection_ratio(s_mod, r_spec_base, mask) - rho_data_base
        record_case("D2b", "Backend/Fiber", "Multimode fiber transmission drift", tier, f"{drift}", "rel_drift", drho, unit_denom=drift)

    # D3: Out-of-band light leakage (modulated sidelobe component)
    for tier, f_oob in [("low", 0.001), ("medium", 0.005), ("high", 0.020)]:
        s_ac_oob = s_ac_base + f_oob * 1e-4 * np.cos(2.0 * np.pi * (1e9 / 610.0) * opd_sub)[None, :] * np.max(np.abs(s_ac_base))
        drho = drho_from_ac(s_ac_oob)
        record_case("D3", "Filter/Stray", "Modulated OOB sidelobe leakage", tier, f"{f_oob}", "oob_frac", drho, unit_denom=f_oob, note="Unmodulated OOB DC shot noise evaluated in covariance module")

    # E2: Real reference mirror smooth reflectivity residual
    for tier, eps_r in [("low", 0.002), ("medium", 0.005), ("high", 0.015)]:
        u = (wave - 400.0) / 200.0
        r_mirror_amp = 1.0 - eps_r * (0.6 * (1.0 - u) + 0.4 * u * u)
        r_mod = r_spec_base.copy()
        r_mod[:, mask] *= r_mirror_amp[None, :]
        drho = phase_projection_ratio(s_spec_base, r_mod, mask) - rho_data_base
        record_case("E2", "Reference", "Real reference mirror reflectivity error", tier, f"{eps_r}", "rel_refl", drho, unit_denom=eps_r)

    # Common-cause environmental scenario: dT + dP simultaneously driving B3, C1 (uncomp air), B5
    for tier, (dT, dP) in [("low", (0.2, 100.0)), ("medium", (0.5, 300.0)), ("high", (2.0, 1000.0))]:
        n_air_new = air_refractive_index_uv(wave, dT, dP)
        n_ratio = n_air_new / n_air_std
        y_b35 = eval_point_with_custom_layers_and_centers(model, theta_opt, n_air_ratio=n_ratio, rf_temp_k=dT)
        n633_std = float(air_refractive_index_uv(np.array([633.0]), 0.0, 0.0)[0])
        n633_new = float(air_refractive_index_uv(np.array([633.0]), dT, dP)[0])
        eps_c1 = (n633_new - n633_std) / n633_std
        y_comb = PointModel(wave * (1.0 + eps_c1), bundle["geometry"]).evaluate(theta_opt) + (y_b35 - rho_model_base)
        record_case("ENV_COMMON", "Common-Cause", "Shared dT + dP (B3+C1+B5)", tier, f"{dT} K / {dP} Pa", "K", y_comb - rho_model_base, unit_denom=dT)

    return {
        "bias_rows": rows,
        "unit_rows": unit_rows,
        "zpd_rows": zpd_rows,
    }


def main():
    started = time.perf_counter()
    bundle = load_frozen_bundle()
    model = PointModel(bundle["wave_valid"], bundle["geometry"])
    jac_info = compute_jacobian(model, bundle["theta_opt"])

    step0 = run_step0_zero_injection(bundle, model, jac_info["jtj_inv"], jac_info["j_phys"])
    (OUT_DIR / "stage1_zero_injection.json").write_text(json.dumps(step0, indent=2) + "\n", encoding="utf-8")
    print("Saved stage1_zero_injection.json")

    step1 = run_step1_bias_sweep(bundle, model, jac_info)
    (OUT_DIR / "stage1_bias_sweep.json").write_text(
        json.dumps({"elapsed_s": time.perf_counter() - started, **step1}, indent=2) + "\n",
        encoding="utf-8",
    )

    for fname, key in [
        ("stage1_bias_sweep.csv", "bias_rows"),
        ("stage1_unit_sensitivity.csv", "unit_rows"),
        ("stage1_zpd_estimators.csv", "zpd_rows"),
    ]:
        data_rows = step1[key]
        if data_rows:
            with (OUT_DIR / fname).open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(data_rows[0].keys()))
                writer.writeheader()
                writer.writerows(data_rows)
    print(f"Saved Step 1 CSVs/JSONs ({len(step1['bias_rows'])} bias rows, {len(step1['zpd_rows'])} ZPD rows) in {time.perf_counter()-started:.2f}s")


if __name__ == "__main__":
    main()
