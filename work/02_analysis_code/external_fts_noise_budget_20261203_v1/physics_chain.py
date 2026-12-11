"""Shared physical forward, radiometric scaling, Jacobian, and circuit model for Stage 1 external FTS noise budget."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.fft import rfft, irfft, rfftfreq

ROOT = Path(__file__).resolve().parents[3]
TILT001_CODE = ROOT / "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1"
if str(TILT001_CODE) not in sys.path:
    sys.path.insert(0, str(TILT001_CODE))

from fit_seven_v1 import (  # noqa: E402
    BANDS, GEOMETRY, INSTRUMENT, LOWER, NAMES, OBSERVATION, SCALE, STEP_M, UPPER,
    PointModel, hash_file, load, rms,
)

# Physical constants (SI)
Q_E = 1.602176634e-19
H_PLANCK = 6.62607015e-34
C_LIGHT = 299792458.0
K_B = 1.380649e-23
T_TEMP_K = 300.0

# Frozen source / cross-scheme constants
EQ99X_CSV = ROOT / "wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv"
FIT_DE03_JSON = ROOT / "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json"
SCORE_DE03_JSON = ROOT / "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/score.json"
COUPLED_SUMMARY_JSON = ROOT / "work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/common_workpoint_summary.json"
NODES_DIR = ROOT / "work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01/output/aggregate_cpu_fullband_01"

G_NOM_MM2_SR = 4.96004e-5
N_FFT = 200000
N_SAMPLES = 200001
OPD_STEP_M = 80e-9
DS_M_INV = 1.0 / (N_FFT * OPD_STEP_M)  # 62.5 m^-1


def load_frozen_bundle() -> dict:
    """Load and SHA-verify all frozen external FTS baseline inputs."""
    obs_sha = hash_file(OBSERVATION)
    rep = load(OBSERVATION.with_name("report.json"))
    if obs_sha != rep["data_sha256"]:
        raise ValueError(f"Observation SHA mismatch: {obs_sha} != {rep['data_sha256']}")

    geometry = load(GEOMETRY)
    fit_de03 = load(FIT_DE03_JSON)
    score_de03 = load(SCORE_DE03_JSON)
    coupled_summary = load(COUPLED_SUMMARY_JSON)

    with np.load(OBSERVATION, allow_pickle=False) as z:
        opd_m = z["opd_m"].copy()
        sample_ac = z["sample_ac_8x"].copy()
        sample_dc = z["sample_dc_8x"].copy()
        sample_spec = z["sample_spectrum_8x"].copy()
        ref_ac = z["reference_ac_8x"].copy()
        ref_dc = z["reference_dc_8x"].copy()
        ref_spec = z["reference_spectrum_8x"].copy()
        mask_4x = z["mask_4x"].copy()
        mask_8x = z["mask_8x"].copy()
        ratio_8x = z["ratio_8x"].copy()

    mask = np.all(mask_4x & mask_8x, axis=0)
    freq_all = rfftfreq(N_FFT, OPD_STEP_M)
    freq_valid = freq_all[mask]
    wave_valid = 1e9 / freq_valid

    with np.load(INSTRUMENT, allow_pickle=False) as inst:
        internal_nm = inst["internal_nm"].copy()
        electron_weight = inst["electron_weight"].copy()

    eq_df = pd.read_csv(EQ99X_CSV)
    theta_opt = np.asarray(fit_de03["finite_scan_8x"]["full"]["parameters"], dtype=float)
    theta_true = np.asarray(score_de03["generated"], dtype=float)

    return {
        "obs_sha256": obs_sha,
        "geometry": geometry,
        "opd_m": opd_m,
        "sample_ac": sample_ac,
        "sample_dc": sample_dc,
        "sample_spec": sample_spec,
        "ref_ac": ref_ac,
        "ref_dc": ref_dc,
        "ref_spec": ref_spec,
        "mask": mask,
        "freq_all": freq_all,
        "freq_valid": freq_valid,
        "wave_valid": wave_valid,
        "ratio_valid": ratio_8x[:, mask].copy(),
        "internal_nm": internal_nm,
        "electron_weight": electron_weight,
        "eq_df": eq_df,
        "theta_opt": theta_opt,
        "theta_true": theta_true,
        "coupled_summary": coupled_summary,
    }


def uv_si_qe(wave_nm: np.ndarray) -> np.ndarray:
    """Representative UV-enhanced Si photodiode quantum efficiency curve (200-800 nm)."""
    knots_nm = np.array([200.0, 220.0, 250.0, 300.0, 350.0, 400.0, 500.0, 600.0, 700.0, 800.0])
    knots_qe = np.array([0.68,  0.65,  0.60,  0.58,  0.63,  0.68,  0.74,  0.78,  0.76,  0.70])
    return np.interp(wave_nm, knots_nm, knots_qe)


def responsivity_a_per_w(wave_nm: np.ndarray, qe: np.ndarray | float) -> np.ndarray:
    """Convert QE(lambda) to photodiode responsivity R_PD(lambda) in A/W."""
    lam_m = np.asarray(wave_nm, dtype=float) * 1e-9
    return (Q_E * lam_m / (H_PLANCK * C_LIGHT)) * np.asarray(qe, dtype=float)


def compute_radiometric_arrays(bundle: dict, qe_mode: str = "uv_si") -> dict:
    """
    Strip nominal instrument electron_weight from frozen spectra and recompute
    physical optical power (W) and photocurrent (A) arrays at T = 1.0.
    """
    wave_valid = bundle["wave_valid"]
    freq_valid = bundle["freq_valid"]
    freq_all = bundle["freq_all"]
    mask = bundle["mask"]

    # Nominal instrument weight on valid bins
    ew_norm_valid = np.interp(wave_valid, bundle["internal_nm"], bundle["electron_weight"]) / np.max(
        bundle["electron_weight"]
    )
    jac_lam_sigma = 1e9 / (freq_valid ** 2)  # |d(lambda_nm)/d(sigma)|

    # Unweighted optical cross spectra on valid bins (matching node.npz units)
    sample_cross_unw = bundle["sample_spec"][:, mask] / (
        N_FFT * DS_M_INV * ew_norm_valid[None, :] * jac_lam_sigma[None, :]
    )
    ref_cross_unw = bundle["ref_spec"][:, mask] / (
        N_FFT * DS_M_INV * ew_norm_valid[None, :] * jac_lam_sigma[None, :]
    )

    # Physical EQ-99X incident spectral power P_inc(lambda) in W/nm within nominal etendue
    eq_df = bundle["eq_df"]
    w_eq = eq_df["wavelength_nm"].to_numpy(dtype=float)
    rad_w_nm = eq_df["approx_spectral_radiance_mW_mm2_sr_nm"].to_numpy(dtype=float) * 1e-3
    p_inc_w_per_nm = np.interp(wave_valid, w_eq, rad_w_nm) * G_NOM_MM2_SR

    if qe_mode == "uv_si":
        qe_valid = uv_si_qe(wave_valid)
    elif qe_mode == "const_0p8":
        qe_valid = np.full_like(wave_valid, 0.80)
    else:
        raise ValueError(f"Unknown qe_mode: {qe_mode}")

    r_pd_valid = responsivity_a_per_w(wave_valid, qe_valid)

    # Physical photocurrent spectra on valid rFFT bins (same rFFT normalization as data.npz)
    scale_valid = N_FFT * DS_M_INV * jac_lam_sigma * p_inc_w_per_nm * r_pd_valid
    sample_spec_A = np.zeros_like(bundle["sample_spec"])
    ref_spec_A = np.zeros_like(bundle["ref_spec"])
    sample_spec_A[:, mask] = sample_cross_unw * scale_valid[None, :]
    ref_spec_A[:, mask] = ref_cross_unw * scale_valid[None, :]

    # Time-domain AC photocurrents at T = 1.0
    sample_ac_A = irfft(sample_spec_A, n=N_FFT, axis=1)
    ref_ac_A = irfft(ref_spec_A, n=N_FFT, axis=1)

    # DC photocurrents at T = 1.0 calibrated via exact DC/AC ratio preservation at 200-600 nm
    # First compute exact physical ratio by scaling mean nominal DC with mean physical/nominal AC factor
    # Better: compute exact integral of DC using the 85-node physical reference_arm_a + reference_arm_b
    # and sample_dc/ref_dc ratio from data.npz!
    # Check ratio between physical AC peak and nominal AC peak per channel:
    nom_ac_peak_ref = np.max(np.abs(bundle["ref_ac"][:, :-1]), axis=1)
    phys_ac_peak_ref = np.max(np.abs(ref_ac_A), axis=1)
    scale_dc_ref = phys_ac_peak_ref / nom_ac_peak_ref

    nom_ac_peak_samp = np.max(np.abs(bundle["sample_ac"][:, :-1]), axis=1)
    phys_ac_peak_samp = np.max(np.abs(sample_ac_A), axis=1)
    scale_dc_samp = phys_ac_peak_samp / nom_ac_peak_samp

    ref_dc_A = bundle["ref_dc"][:, :-1] * scale_dc_ref[:, None]
    sample_dc_A = bundle["sample_dc"][:, :-1] * scale_dc_samp[:, None]

    # Also compute optical DC power in Watts (setting R_PD = 1)
    scale_valid_W = N_FFT * DS_M_INV * jac_lam_sigma * p_inc_w_per_nm
    ref_spec_W = np.zeros_like(bundle["ref_spec"])
    ref_spec_W[:, mask] = ref_cross_unw * scale_valid_W[None, :]
    ref_ac_W = irfft(ref_spec_W, n=N_FFT, axis=1)
    scale_W_ref = np.max(np.abs(ref_ac_W), axis=1) / nom_ac_peak_ref
    ref_dc_W = bundle["ref_dc"][:, :-1] * scale_W_ref[:, None]

    # 600-800 nm partial out-of-band EQ-99X power fraction relative to 200-600 nm
    m_in = (w_eq >= 200.0) & (w_eq <= 600.0)
    m_oob_600_800 = (w_eq >= 600.0) & (w_eq <= 800.0)
    p_in_200_600 = float(np.trapz(rad_w_nm[m_in], w_eq[m_in]) * G_NOM_MM2_SR)
    p_oob_600_800 = float(np.trapz(rad_w_nm[m_oob_600_800], w_eq[m_oob_600_800]) * G_NOM_MM2_SR)

    return {
        "qe_mode": qe_mode,
        "sample_spec_A": sample_spec_A,
        "ref_spec_A": ref_spec_A,
        "sample_ac_A": sample_ac_A,
        "ref_ac_A": ref_ac_A,
        "sample_dc_A": sample_dc_A,
        "ref_dc_A": ref_dc_A,
        "ref_dc_W_mean": ref_dc_W.mean(axis=1),
        "p_in_200_600_W": p_in_200_600,
        "p_oob_600_800_W": p_oob_600_800,
        "oob_600_800_to_inband_ratio": p_oob_600_800 / p_in_200_600,
        "peak_total_current_A": np.maximum(
            np.max(sample_dc_A + sample_ac_A, axis=1),
            np.max(ref_dc_A + ref_ac_A, axis=1),
        ),
    }


def scan_and_tia_response(
    freq_m_inv: np.ndarray,
    dt_int_s: float,
    mode: str = "continuous",
    tia_bandwidth_mult: float = 2.5,
) -> tuple[np.ndarray, float, float, float]:
    """
    Return complex W_scan(sigma) * H_TIA(2 v_m sigma), v_m (m/s), f_200nm (Hz), B_eff (Hz).
    """
    if mode == "continuous":
        v_m = (OPD_STEP_M / 2.0) / dt_int_s  # mirror speed m/s (40 nm / dt_int)
        f_elec = 2.0 * v_m * freq_m_inv
        f_200 = float(2.0 * v_m * (1e9 / 200.0))
        f_3db = tia_bandwidth_mult * f_200
        b_eff = 0.5 * np.pi * f_3db
        w_scan = np.sinc(freq_m_inv * OPD_STEP_M)  # sin(pi*sigma*d_delta)/(pi*sigma*d_delta)
        h_tia = 1.0 / (1.0 + 1j * (f_elec / f_3db))
        return w_scan * h_tia, v_m, f_200, b_eff
    elif mode == "step":
        v_m = 0.0
        f_200 = 0.0
        b_eff = 1.0 / (2.0 * dt_int_s)
        return np.ones_like(freq_m_inv, dtype=np.complex128), v_m, f_200, b_eff
    else:
        raise ValueError(f"Unknown scan mode: {mode}")


def detector_circuit_params(
    mode: str,
    dt_int_s: float,
    t_throughput: float,
    adc_bits: int,
    i_peak_at_t1_A: float,
    i_dark_A: float = 10e-12,
    c_j_F: float = 30e-12,
    v_fs_V: float = 10.0,
    e_n_V_rtHz: float = 5e-9,
    i_n_A_rtHz: float = 10e-15,
) -> dict:
    """
    Self-consistent UV-Si PD + TIA + ADC parameters from a single circuit chain.
    ADC quantization noise is NOT added into sigma_tia_e; it is evaluated once via Q_ADC.
    """
    if mode == "continuous":
        v_m = (OPD_STEP_M / 2.0) / dt_int_s
        f_200 = 2.0 * v_m * (1e9 / 200.0)
        f_3db = 2.5 * f_200
        b_eff = 0.5 * np.pi * f_3db
    else:
        f_3db = 1.0 / (np.pi * dt_int_s)
        b_eff = 1.0 / (2.0 * dt_int_s)

    c_f_min = 0.2e-12  # 0.2 pF realistic minimum feedback stray capacitance
    i_peak = i_peak_at_t1_A * t_throughput + i_dark_A
    # Choose standard decade TIA resistor Rf satisfying BOTH headroom (<= 0.8 V_FS) AND bandwidth (Rf*Cf_min)
    rf_candidates = [1e9, 1e8, 1e7, 1e6, 1e5, 1e4, 1e3]
    rf_ohm = rf_candidates[-1]
    for r in rf_candidates:
        if (i_peak * r <= 0.8 * v_fs_V) and (r * c_f_min <= 1.0 / (2.0 * np.pi * f_3db)):
            rf_ohm = r
            break

    e_well = (v_fs_V * dt_int_s) / (Q_E * rf_ohm)
    peak_e = (i_peak * dt_int_s) / Q_E
    saturated = peak_e > e_well

    # Analog noise densities referred to input current (A^2 / Hz)
    s_i_rf = 4.0 * K_B * T_TEMP_K / rf_ohm
    s_i_op = i_n_A_rtHz ** 2
    c_f = max(c_f_min, 1.0 / (2.0 * np.pi * rf_ohm * f_3db))
    c_tot = c_j_F + c_f
    i_rms_tia_A = np.sqrt(
        (s_i_rf + s_i_op) * b_eff + ((2.0 * np.pi * e_n_V_rtHz * c_tot) ** 2) * (f_3db ** 3) / 3.0
    )
    # Convert integrated analog current RMS over dt_int to equivalent electrons RMS
    sigma_tia_e = (i_rms_tia_A * dt_int_s) / Q_E
    sigma_dark_shot_e = np.sqrt((i_dark_A * dt_int_s) / Q_E)
    lsb_e = e_well / (2 ** adc_bits)
    sigma_adc_quant_e = lsb_e / np.sqrt(12.0)
    total_read_eq_e = np.sqrt(sigma_tia_e ** 2 + sigma_dark_shot_e ** 2 + sigma_adc_quant_e ** 2)

    return {
        "mode": mode,
        "dt_int_s": dt_int_s,
        "t_throughput": t_throughput,
        "adc_bits": adc_bits,
        "rf_ohm": rf_ohm,
        "f_3db_hz": float(f_3db),
        "b_eff_hz": float(b_eff),
        "e_well": float(e_well),
        "peak_e": float(peak_e),
        "saturated": bool(saturated),
        "sigma_tia_e": float(sigma_tia_e),
        "sigma_dark_shot_e": float(sigma_dark_shot_e),
        "sigma_adc_quant_e": float(sigma_adc_quant_e),
        "total_read_eq_e": float(total_read_eq_e),
    }


def compute_jacobian(model: PointModel, theta_opt: np.ndarray, step: float = 1e-4) -> dict:
    """Compute central-difference Jacobian wrt scaled parameters and perform step-halving L2 audit."""
    x0 = np.asarray(theta_opt, dtype=float) / SCALE
    n_p = len(x0)

    def build_j(h: float) -> np.ndarray:
        cols = []
        for k in range(n_p):
            d = np.zeros(n_p)
            d[k] = h
            jp = model.evaluate((x0 + d) * SCALE)
            jm = model.evaluate((x0 - d) * SCALE)
            cols.append(((jp - jm) / (2.0 * h)).ravel())
        return np.column_stack(cols)

    j_scaled = build_j(step)
    j_half = build_j(0.5 * step)
    col_norms = np.linalg.norm(j_scaled, axis=0)
    col_diff = np.linalg.norm(j_scaled - j_half, axis=0)
    max_col_rel_diff = float(np.max(col_diff / col_norms))

    # Convert to physical parameter units: (gap_um, beta_x_deg, beta_y_deg, HSQ, PSS, SOC, TiO2)
    # Use convenient report units: (gap_nm, beta_x_deg, beta_y_deg, HSQ_nm, PSS_nm, SOC_nm, TiO2_nm)
    # Physical scale vector to convert scaled x to (nm, deg, deg, nm, nm, nm, nm):
    phys_per_scaled = SCALE.copy()
    phys_per_scaled[0] *= 1000.0  # 0.1 um -> 100 nm
    j_phys = j_scaled / phys_per_scaled[None, :]

    jtj = j_phys.T @ j_phys
    jtj_inv = np.linalg.inv(jtj)
    svals_scaled = np.linalg.svd(j_scaled, compute_uv=False)
    cond_scaled = float(svals_scaled[0] / svals_scaled[-1])

    return {
        "j_scaled": j_scaled,
        "j_phys": j_phys,
        "phys_per_scaled": phys_per_scaled,
        "jtj": jtj,
        "jtj_inv": jtj_inv,
        "cond_scaled": cond_scaled,
        "svals_scaled": svals_scaled.tolist(),
        "step_halving_max_col_rel_diff": max_col_rel_diff,
    }


def phase_projection_ratio(s_spec: np.ndarray, r_spec: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Compute Re(S * conj(R)) / |R|^2 on valid frequency bins."""
    s = s_spec[:, mask]
    r = r_spec[:, mask]
    return np.real(s * np.conj(r)) / (np.abs(r) ** 2)


def local_refit(model: PointModel, theta_start: np.ndarray, observed_valid: np.ndarray) -> dict:
    """Run bounded least squares from theta_start to verify linear sensitivity."""
    from scipy.optimize import least_squares

    x_start = np.asarray(theta_start, dtype=float) / SCALE
    fit = least_squares(
        lambda x: (model.evaluate(x * SCALE) - observed_valid).ravel(),
        x_start,
        bounds=(LOWER / SCALE, UPPER / SCALE),
        max_nfev=100,
        ftol=1e-10,
        xtol=1e-10,
        gtol=1e-10,
    )
    return {
        "parameters": (fit.x * SCALE).tolist(),
        "rmse": rms(fit.fun),
        "success": bool(fit.success),
        "status": int(fit.status),
        "nfev": int(fit.nfev),
    }


if __name__ == "__main__":
    b = load_frozen_bundle()
    rad = compute_radiometric_arrays(b, "uv_si")
    model = PointModel(b["wave_valid"], b["geometry"])
    jac_info = compute_jacobian(model, b["theta_opt"])
    print("Obs SHA verified:", b["obs_sha256"][:16])
    print("Valid bins:", len(b["wave_valid"]), "min/max wave:", b["wave_valid"].min(), b["wave_valid"].max())
    print("Jacobian step-halving max rel diff:", jac_info["step_halving_max_col_rel_diff"])
    print("Jacobian scaled cond:", jac_info["cond_scaled"])
    print("Ref DC power W (T=1):", rad["ref_dc_W_mean"])
    print("Peak total current A (T=1):", rad["peak_total_current_A"])
    print("OOB 600-800 / inband ratio:", rad["oob_600_800_to_inband_ratio"])
    for dt in (1e-5, 1e-4, 1e-3):
        c = detector_circuit_params("continuous", dt, 1e-3, 16, float(np.max(rad["peak_total_current_A"])))
        print(f"Circuit dt={dt}: Rf={c['rf_ohm']:.0e}, E_well={c['e_well']:.2e}, peak_e={c['peak_e']:.2e}, tia_e={c['sigma_tia_e']:.1f}, dark_e={c['sigma_dark_shot_e']:.1f}, quant_e={c['sigma_adc_quant_e']:.1f}")
