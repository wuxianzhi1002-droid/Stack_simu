"""Patch P1 & P3 builder: generates all executable inputs/*.csv|json, verifies 405 nm/OD5
sub-400 nm UV budgets and 4D speckle PSD/separability, and emits protocol_stage_b_exec_v3.json.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from scipy.integrate import simpson
from scipy.special import expit, ndtr

from stage_b_config import (
    A01_MODEL_FLOOR,
    C_LIGHT,
    DRIFT_PIVOT_NM,
    DRIFT_SCALE_EDGE_NM,
    FRINGE_JUMP_NM,
    GATE_CENTER_GAP_NM,
    GATE_FILM_BOUND_MARGIN_NM,
    GATE_MAX_5ROI_NM,
    GATE_MAX_TILT_DEG,
    GEOM,
    H_PLANCK,
    HI,
    INPUTS_DIR,
    K_B,
    LO,
    MAX_DEMOD_COND,
    NA_SAMPLE,
    OUT,
    PARAM_NAMES,
    PRIOR_P2P0_SIGMA_NM,
    PUBLIC_CAL_CSVS,
    Q_E,
    ROI_AREA_M2,
    ROI_RADIUS_UM,
    ROOT,
    STRATA_SPEC_N48,
    V2_OUT,
    WALL_TIME_S,
    WAVELENGTHS,
    atomic_json,
    design_matrix,
    file_sha256,
    opd_nominal,
    pb,
    pre_registered_n24_ids,
    read_json,
    rel_posix,
    sha256_bytes,
    snapshot_frozen_inputs,
    stable_json_bytes,
    utc_now_iso,
    wilson_ci_95,
    write_csv,
)

# Physical source parameters (used ONLY here to populate tabulated CSV inputs and by observer)
EQ99X_SRC_CSV = ROOT / "wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv"
CW_SKU_CSV = V2_OUT / "cw_sku_evidence.csv"

LP_EDGE_NM = 405.0
LP_OD = 5.0
LP_SLOPE_NM = 0.45
LP_PASSBAND = 0.95
LP_BYPASS_ENGINEERING = 2.0e-5  # strictly < 3.7e-5 mechanical baffle spec
LP_PREFILTER_UV_STRAY = 1.0e-3

MODE_OFFSET_5A = np.array([-0.117, -0.059, -0.003, 0.054, 0.115], dtype=float)
MODE_WEIGHTS_5A = np.array([0.10, 0.19, 0.37, 0.22, 0.12], dtype=float)
AR_POWER = 0.005


def smooth_lp_405_od5(wave_nm: np.ndarray, edge_nm: float = LP_EDGE_NM, od: float = LP_OD) -> np.ndarray:
    """C^inf smooth physical 405 nm / OD 5 dielectric longpass transmittance."""
    w = np.asarray(wave_nm, dtype=float)
    stop = 10.0 ** (-od)
    return stop + (LP_PASSBAND - stop) * expit((w - edge_nm) / LP_SLOPE_NM)


def dichroic_path_transmission(centers_nm: np.ndarray, k: int, wave_nm: np.ndarray) -> np.ndarray:
    """Cascaded dichroic mirror combiner transmission for channel k."""
    c = np.asarray(centers_nm, dtype=float)
    w = np.asarray(wave_nm, dtype=float)
    edges = 0.5 * (c[1:] + c[:-1])
    scale = 0.02 * edges / (2.0 * np.log(9.0))
    t = np.ones_like(w, dtype=float)
    if k > 0:
        t = t * np.prod(0.97 * expit((w[..., None] - edges[:k]) / scale[:k]), axis=-1)
    if k < len(edges):
        t = t * (0.99 * expit((edges[k] - w) / scale[k]))
    return t


def analytical_4b_lsf(offset_nm: np.ndarray, pert: float = 0.0) -> np.ndarray:
    """Asymmetric pixel-box-convolved dual-Gaussian spectrometer LSF (L2 synthetic calibration)."""
    x = np.asarray(offset_nm, dtype=float)
    half = 0.055
    g = lambda t, s: (ndtr((t + half) / s) - ndtr((t - half) / s)) / (2.0 * half)
    second = 0.07 * (1.0 + 0.02 * pert)
    return (1.0 - second) * g(x, 0.074) + second * g(x - 0.072, 0.10)


def analytical_5a_spectrum(offset_nm: np.ndarray, pert: float = 0.0) -> np.ndarray:
    """Five-longitudinal-mode + 1.5% Lorentzian wing CW laser spectral density."""
    x = np.asarray(offset_nm, dtype=float)
    strengths = MODE_WEIGHTS_5A * (1.0 + 0.02 * pert * np.array([1.0, -1.0, 1.0, -1.0, 1.0]))
    strengths = strengths / strengths.sum()
    wings = 0.015
    gauss = np.exp(-0.5 * ((x[..., None] - MODE_OFFSET_5A) / 0.010) ** 2) / (np.sqrt(2.0 * np.pi) * 0.010)
    lorentz = 0.0035 / (np.pi * (x * x + 0.0035 ** 2))
    return (1.0 - wings) * np.sum(gauss * strengths, axis=-1) + wings * lorentz


def analytical_extinction_matrix(n_k: int, pert: float = 0.0) -> np.ndarray:
    """Channel finite-extinction crosstalk matrix (30 / 35 / 40 dB) for 5a."""
    i, j = np.indices((n_k, n_k))
    dist = np.abs(i - j)
    db = 30.0 + 5.0 * (dist % 3) + pert * 2.0 * np.where((i + j) % 2, 1.0, -1.0)
    mat = 10.0 ** (-db / 10.0)
    np.fill_diagonal(mat, 1.0)
    return mat


def analytical_coating(wave_nm: np.ndarray, pert: float = 0.0) -> np.ndarray:
    """Complex 3 mm RF window top-surface AR coating reflection coefficient."""
    w = np.asarray(wave_nm, dtype=float)
    r0 = -np.sqrt(AR_POWER)
    slope = (w - 405.0) / 500.0
    return r0 * (1.0 + 0.12 * (0.6 + (w - 650.0) / 500.0)) * (1.0 + 0.002 * pert) * np.exp(
        1j * (0.12 * slope + 0.002 * pert * slope)
    )


def _load_eq99x_radiance_w_m2_sr_nm(wave_nm: np.ndarray) -> np.ndarray:
    rows = list(csv.DictReader(EQ99X_SRC_CSV.open("r", encoding="utf-8-sig")))
    w_src = np.array([float(r["wavelength_nm"]) for r in rows], dtype=float)
    rad_src = np.array([float(r["approx_spectral_radiance_mW_mm2_sr_nm"]) for r in rows], dtype=float)
    w = np.asarray(wave_nm, dtype=float)
    val = np.interp(w, w_src, rad_src)
    # Smooth L2 continuum extension beyond digitized 800 nm endpoint (800->1100 nm)
    hi = w > w_src[-1]
    val = np.where(hi, rad_src[-1] * np.exp(-0.0006 * (w - w_src[-1])), val)
    return val * 1e3  # mW/(mm^2 sr nm) -> W/(m^2 sr nm)


def _planck_radiance_w_m2_sr_nm(wave_nm: np.ndarray, temp_k: float, emissivity: float = 0.42) -> np.ndarray:
    lam = np.asarray(wave_nm, dtype=float) * 1e-9
    b_lam = (2.0 * H_PLANCK * C_LIGHT ** 2 / lam ** 5) / np.expm1(H_PLANCK * C_LIGHT / (lam * K_B * temp_k))
    return emissivity * b_lam * 1e-9


def _xenon_arc_75w_radiance_w_m2_sr_nm(wave_nm: np.ndarray) -> np.ndarray:
    """Conventional 75 W short-arc Xe lamp spectral radiance (L2 literature proxy ~5x dimmer than EQ-99X)."""
    w = np.asarray(wave_nm, dtype=float)
    eq = _load_eq99x_radiance_w_m2_sr_nm(w)
    # Typical 75 W Xe arc ~18-24% of EQ-99X LDLS spectral brightness in Vis-NIR
    return eq * (0.18 + 0.05 * np.clip((w - 400.0) / 500.0, 0.0, 1.0))


def build_calibration_csv_tables() -> dict:
    """Write the 5 mandatory public calibration CSV tables (Patch P1)."""
    INPUTS_DIR.mkdir(parents=True, exist_ok=True)
    meta = {}

    # 1. filter_405nm_od5_table.csv (200-1100 nm, ultra-fine around 395-420 nm)
    w_lp = np.unique(
        np.concatenate(
            [
                np.linspace(200.0, 395.0, 391),
                np.linspace(395.0, 420.0, 2501),  # 0.01 nm step across transition edge
                np.linspace(420.0, 1100.0, 681),
            ]
        )
    )
    t_lp = smooth_lp_405_od5(w_lp)
    p_lp = INPUTS_DIR / "filter_405nm_od5_table.csv"
    write_csv(
        p_lp,
        [{"wavelength_nm": f"{x:.6f}", "transmittance": f"{y:.15e}"} for x, y in zip(w_lp, t_lp)],
    )
    meta[p_lp.name] = {
        "rows": len(w_lp),
        "domain_nm": [200.0, 1100.0],
        "edge_nm": LP_EDGE_NM,
        "stopband_od": LP_OD,
        "transition_slope_nm": LP_SLOPE_NM,
        "passband_transmittance": LP_PASSBAND,
        "sha256": file_sha256(p_lp),
        "source": "L2_unified_405nm_OD5_dielectric_longpass_table",
    }

    # 2. calibration_4b_lsf_table.csv (-0.95 to +0.95 nm, 3801 pts -> 0.0005 nm step)
    off_4b = np.linspace(-0.95, 0.95, 3801)
    lsf_4b = analytical_4b_lsf(off_4b, pert=0.0)
    p_4b = INPUTS_DIR / "calibration_4b_lsf_table.csv"
    write_csv(
        p_4b,
        [{"offset_nm": f"{x:.8f}", "lsf_density_per_nm": f"{y:.15e}"} for x, y in zip(off_4b, lsf_4b)],
    )
    meta[p_4b.name] = {
        "rows": len(off_4b),
        "offset_domain_nm": [-0.95, 0.95],
        "synthetic_calibration": True,
        "sha256": file_sha256(p_4b),
        "source": "L2_asymmetric_pixel_box_dual_gaussian_LSF_table",
    }

    # 3. calibration_5a_spectrum_table.csv (-6.0 to +6.0 nm, adaptive high-res grid around 5 modes & Lorentzian core)
    # Include channel-specific dichroic path transmission columns so solver never calls analytical path_transmission!
    off_5a = np.unique(
        np.concatenate(
            [
                np.linspace(-6.0, -1.5, 451),
                np.linspace(-1.5, -0.35, 576),
                np.linspace(-0.35, -0.04, 1551),
                np.linspace(-0.04, 0.04, 1601),  # 0.00005 nm step across 0.0035 nm Lorentzian peak!
                np.linspace(0.04, 0.35, 1551),
                np.linspace(0.35, 1.5, 576),
                np.linspace(1.5, 6.0, 451),
            ]
        )
    )
    s_base = analytical_5a_spectrum(off_5a, pert=0.0)
    w5a = WAVELENGTHS["5a_K8_margin"]
    w_same8 = WAVELENGTHS["same8"]
    t_5a_cols = {
        f"path_5a_nm_{int(c)}": dichroic_path_transmission(w5a, k, c + off_5a)
        for k, c in enumerate(w5a)
    }
    t_s8_cols = {
        f"path_same8_nm_{int(c)}": dichroic_path_transmission(w_same8, k, c + off_5a)
        for k, c in enumerate(w_same8)
    }
    rows_5a = []
    for idx, x in enumerate(off_5a):
        row = {"offset_nm": f"{x:.8f}", "source_density_per_nm": f"{s_base[idx]:.15e}"}
        for col, arr in t_5a_cols.items():
            row[col] = f"{arr[idx]:.15e}"
        for col, arr in t_s8_cols.items():
            row[col] = f"{arr[idx]:.15e}"
        rows_5a.append(row)
    p_5a = INPUTS_DIR / "calibration_5a_spectrum_table.csv"
    write_csv(p_5a, rows_5a)
    meta[p_5a.name] = {
        "rows": len(off_5a),
        "offset_domain_nm": [-6.0, 6.0],
        "includes_dichroic_path_columns": True,
        "synthetic_calibration": True,
        "sha256": file_sha256(p_5a),
        "source": "L2_5mode_Lorentzian_wing_and_dichroic_path_table",
    }

    # 4. calibration_5a_extinction_matrix.csv (8x8 target_k x source_k crosstalk matrix)
    ext_mat = analytical_extinction_matrix(len(w5a), pert=0.0)
    p_ext = INPUTS_DIR / "calibration_5a_extinction_matrix.csv"
    ext_rows = []
    for i, wt in enumerate(w5a):
        row = {"target_idx": i, "target_nm": f"{wt:.1f}"}
        for j, ws in enumerate(w5a):
            row[f"src_{j}_nm_{int(ws)}"] = f"{ext_mat[i, j]:.15e}"
        ext_rows.append(row)
    write_csv(p_ext, ext_rows)
    meta[p_ext.name] = {
        "shape": [len(w5a), len(w5a)],
        "crosstalk_db_pattern": "30/35/40 dB by channel distance mod 3",
        "synthetic_calibration": True,
        "sha256": file_sha256(p_ext),
        "source": "L2_5a_finite_extinction_crosstalk_table",
    }

    # 5. calibration_coating_table.csv (395-920 nm, 0.25 nm step -> 2101 pts)
    w_ar = np.linspace(395.0, 920.0, 2101)
    r_ar = analytical_coating(w_ar, pert=0.0)
    p_ar = INPUTS_DIR / "calibration_coating_table.csv"
    write_csv(
        p_ar,
        [
            {
                "wavelength_nm": f"{x:.6f}",
                "r_top_real": f"{z.real:.15e}",
                "r_top_imag": f"{z.imag:.15e}",
            }
            for x, z in zip(w_ar, r_ar)
        ],
    )
    meta[p_ar.name] = {
        "rows": len(w_ar),
        "domain_nm": [395.0, 920.0],
        "nominal_ar_power": AR_POWER,
        "synthetic_calibration": True,
        "sha256": file_sha256(p_ar),
        "source": "L2_RF_window_AR_coating_complex_reflection_table",
    }

    for fn in PUBLIC_CAL_CSVS:
        assert fn in meta, f"Missing required CSV table: {fn}"
    return meta


def build_hardware_and_radiometry_inputs() -> tuple[dict, dict]:
    """Generate complete executable L2 hardware, source, wall-time, and UV-budget inputs."""
    # Broadband source radiance table (200-1100 nm, 1 nm step)
    w_src = np.linspace(200.0, 1100.0, 901)
    L_eq99x = _load_eq99x_radiance_w_m2_sr_nm(w_src)
    L_xe75 = _xenon_arc_75w_radiance_w_m2_sr_nm(w_src)
    L_qth = _planck_radiance_w_m2_sr_nm(w_src, temp_k=3200.0, emissivity=0.42)
    p_src = INPUTS_DIR / "sources_4b_radiance_table.csv"
    write_csv(
        p_src,
        [
            {
                "wavelength_nm": f"{w:.3f}",
                "EQ99X_LDLS_W_m2_sr_nm": f"{a:.12e}",
                "Xenon_Arc_75W_W_m2_sr_nm": f"{b:.12e}",
                "Halogen_QTH_3200K_W_m2_sr_nm": f"{c:.12e}",
            }
            for w, a, b, c in zip(w_src, L_eq99x, L_xe75, L_qth)
        ],
    )

    # 4b spectrometer & interferometer hardware parameters
    omega_sample = float(np.pi * NA_SAMPLE ** 2)
    field_radius_um = 350.0  # Ø700 um Kohler field covering 5 ROIs at +/-250 um (+/-100 um radius)
    field_area_m2 = float(np.pi * (field_radius_um * 1e-6) ** 2)
    eta_illum_4b = 0.70 * 0.42 * 0.48  # Kohler relay * polarizer * 50/50 BS (before 405nm LP filter)
    t_lp_src = smooth_lp_405_od5(w_src)

    # Sample-plane irradiance for each 4b source (200-1100 nm integral)
    e_spec_eq = L_eq99x * omega_sample * eta_illum_4b * t_lp_src
    e_spec_xe = L_xe75 * omega_sample * eta_illum_4b * t_lp_src
    e_spec_qth = L_qth * omega_sample * eta_illum_4b * t_lp_src
    E_sample_eq99x = float(simpson(e_spec_eq, x=w_src))
    E_sample_xe75 = float(simpson(e_spec_xe, x=w_src))
    E_sample_qth = float(simpson(e_spec_qth, x=w_src))

    # 4b grating efficiency curve (1200 g/mm Vis-NIR blazed at 550 nm)
    w4b = WAVELENGTHS["4b_K10"]
    grating_eff_4b = 0.44 + 0.24 * np.exp(-0.5 * ((w4b - 560.0) / 190.0) ** 2)

    # 4b wall-time allocation (t_wall = 1.0 s, 6 parallel steps, burst sub-frames to stay <70% FWC)
    # Per PZT step: 8 ms PZT settle + 2 ms sync + N_sub*(t_sub_exp + t_sub_read)
    # With N_sub = 16 sub-frames for EQ-99X (t_sub_read = 2.0 ms -> 32 ms readout/step):
    # t_exp_4b_per_step = (1.0 / 6) - (0.008 + 0.002 + 16*0.002) = 0.166667 - 0.042 = 0.124667 s
    # For dimmer Xenon/Halogen: N_sub = 1 frame per step (t_read = 0.008 s), t_exp = 0.148667 s!
    hw_4b = {
        "architecture": "4b_K10_parallel_6step_grating_spectrometer",
        "wavelengths_nm": w4b.tolist(),
        "opd_steps_nm": opd_nominal(w4b, "4b")[0].tolist(),
        "wall_time_s": WALL_TIME_S,
        "n_pzt_steps": 6,
        "sample_NA": NA_SAMPLE,
        "sample_solid_angle_sr": omega_sample,
        "roi_radius_um": ROI_RADIUS_UM,
        "roi_area_m2": ROI_AREA_M2,
        "roi_etendue_m2_sr": float(ROI_AREA_M2 * omega_sample),
        "kohler_field_radius_um": field_radius_um,
        "kohler_field_area_m2": field_area_m2,
        "kohler_field_etendue_m2_sr": float(field_area_m2 * omega_sample),
        "eta_illum_pre_filter": eta_illum_4b,
        "filter_spec": "405nm_OD5_table",
        "return_optics_transmission": 0.48 * 0.75 * 0.85,  # return BS * relay * spectrograph camera
        "slit_width_um": 20.0,
        "slit_fwhm_nm": 0.20,
        "slit_coupling_transmission": 0.35,
        "grating_grooves_per_mm": 1200,
        "grating_efficiency_at_4b": grating_eff_4b.tolist(),
        "dispersion_nm_per_pixel": 0.05,
        "spectral_pixels_binned": 4,
        "spatial_pixels_binned_per_roi": 16,
        "effective_binned_pixels_per_roi_ch": 64,
        "pixel_full_well_capacity_e": 150000.0,
        "frame_binned_full_well_e": 9600000.0,
        "conversion_gain_e_per_adu": 2.3,
        "adc_bits": 16,
        "dark_current_e_per_pixel_s": 0.05,
        "read_noise_e_rms_per_pixel": 3.5,
        "t_pzt_settle_s": 0.008,
        "t_sync_overhead_s": 0.002,
        "source_profiles": {
            "EQ99X_LDLS": {
                "sample_plane_irradiance_W_m2": E_sample_eq99x,
                "sample_plane_exposure_J_m2": E_sample_eq99x * WALL_TIME_S,
                "n_subframes_per_pzt_step": 40,
                "t_readout_per_subframe_s": 0.0008,
                "t_readout_per_pzt_step_s": 0.032,
                "t_exp_per_pzt_step_s": float(WALL_TIME_S / 6.0 - 0.008 - 0.002 - 0.032),
                "total_exposure_s": float(6.0 * (WALL_TIME_S / 6.0 - 0.042)),
                "source_provenance": "L2_Energetiq_EQ99X_digitized_200_800nm_plus_smooth_800_1100nm_continuum",
            },
            "Xenon_Arc_75W": {
                "sample_plane_irradiance_W_m2": E_sample_xe75,
                "sample_plane_exposure_J_m2": E_sample_xe75 * WALL_TIME_S,
                "n_subframes_per_pzt_step": 10,
                "t_readout_per_subframe_s": 0.0008,
                "t_readout_per_pzt_step_s": 0.008,
                "t_exp_per_pzt_step_s": float(WALL_TIME_S / 6.0 - 0.008 - 0.002 - 0.008),
                "total_exposure_s": float(6.0 * (WALL_TIME_S / 6.0 - 0.018)),
                "source_provenance": "L2_conventional_75W_short_arc_Xe_lamp_radiance_proxy",
            },
            "Halogen_QTH_3200K": {
                "sample_plane_irradiance_W_m2": E_sample_qth,
                "sample_plane_exposure_J_m2": E_sample_qth * WALL_TIME_S,
                "n_subframes_per_pzt_step": 2,
                "t_readout_per_subframe_s": 0.004,
                "t_readout_per_pzt_step_s": 0.008,
                "t_exp_per_pzt_step_s": float(WALL_TIME_S / 6.0 - 0.008 - 0.002 - 0.008),
                "total_exposure_s": float(6.0 * (WALL_TIME_S / 6.0 - 0.018)),
                "source_provenance": "L2_Planck_3200K_emissivity_0p42_QTH_filament_radiance",
            },
        },
        "arm_power_split": {
            "sample_arm_fraction_of_incident": 0.48,
            "reference_arm_fraction_of_incident": 0.48,
            "visibility_overlap_factor": 0.96,
        },
    }
    p_hw4b = INPUTS_DIR / "hardware_4b_spectrometer.json"
    atomic_json(p_hw4b, hw_4b)

    # 5a_K8_margin hardware & CW catalog power balancing table (Track 1 matched to E_sample_eq99x)
    sku_rows = {
        int(float(r["design_center_nm"])): r
        for r in csv.DictReader(CW_SKU_CSV.open("r", encoding="utf-8-sig"))
        if r["excluded"].strip().lower() != "true"
    }
    w5a = WAVELENGTHS["5a_K8_margin"]
    rated_mW = np.array([float(sku_rows[int(w)]["output_mW_design_bin"]) for w in w5a], dtype=float)
    dm_eff_fs = np.array([float(dichroic_path_transmission(w5a, k, w5a[k])) for k in range(len(w5a))])
    t_lp_5a = smooth_lp_405_od5(w5a)

    # 5a illumination optics efficiency from combiner output to Kohler Ø700 um sample field:
    # Beam expander/homogenizer (0.65) * polarizer (0.85, linearly polarized LD) * 50/50 BS (0.48) * LP405 (0.95)
    eta_illum_5a_base = 0.65 * 0.85 * 0.48 * t_lp_5a
    eta_return_5a = 0.48 * 0.80  # return BS * relay onto 5-ROI photodiode array (no grating/slit loss!)

    # Frontend topologies for 5a (FS, F1, F3, F4)
    # Attenuation in silica MMF (2 m solarization-resistant UV-Vis fiber)
    atten_mmf_db = 2.0 * 0.25 * (300.0 / w5a) ** 2.5
    atten_smf_db = 2.0 * 0.15 * (400.0 / w5a) ** 3.5

    frontends_5a = {
        "FS": {
            "description": "Free-space 7-stage cascaded dichroic combiner baseline",
            "combiner_efficiency": dm_eff_fs.tolist(),
            "t_switch_s": 0.005,  # electronic LD enable/TTL modulation settle
            "t_blank_s": 0.002,
            "t_pzt_settle_s": 0.008,
            "t_tia_adc_s": 0.001,
            "t_overhead_s": 0.0005,
            "switch_repeatability_rel_rms": 0.0,
            "speckle_static_fraction": 0.85,
            "speckle_roi_corr_um": 120.0,
            "speckle_wl_corr_nm": 15.0,
            "speckle_frame_rho": 0.70,
            "speckle_tau_c_s": 0.40,
            "source_provenance": "L2_dichroic_cascade_module_b1_and_stage_a_v2",
        },
        "F1": {
            "description": "Dual-branch SM/PM fiber (413-515 nm + 638-905 nm) combined by 1 dichroic mirror",
            "combiner_efficiency": (
                0.55 * (10.0 ** (-atten_smf_db / 10.0)) * 0.96
            ).tolist(),
            "t_switch_s": 0.005,
            "t_blank_s": 0.002,
            "t_pzt_settle_s": 0.008,
            "t_tia_adc_s": 0.001,
            "t_overhead_s": 0.0005,
            "switch_repeatability_rel_rms": 0.001,  # 0.1% PM fiber connector stability
            "speckle_static_fraction": 0.90,
            "speckle_roi_corr_um": 120.0,
            "speckle_wl_corr_nm": 15.0,
            "speckle_frame_rho": 0.80,
            "speckle_tau_c_s": 0.60,
            "source_provenance": "L2_dual_branch_PM_fiber_plus_1DM_model",
        },
        "F3": {
            "description": "Active 1x8 MMF mechanical optical switch + piezo/mechanical mode scrambler",
            "combiner_efficiency": (
                10.0 ** (-(1.2 + atten_mmf_db) / 10.0)
            ).tolist(),
            "t_switch_s": 0.010,  # 10 ms mechanical switch per channel
            "t_blank_s": 0.002,
            "t_pzt_settle_s": 0.008,
            "t_tia_adc_s": 0.001,
            "t_overhead_s": 0.0005,
            "switch_repeatability_rel_rms": 0.0046,  # +/-0.02 dB = +/-0.46%
            "speckle_static_fraction": 0.45,
            "speckle_roi_corr_um": 80.0,
            "speckle_wl_corr_nm": 5.0,
            "speckle_frame_rho": 0.30,
            "speckle_tau_c_s": 0.04,
            "source_provenance": "L2_module_b1_MMF_1xN_mechanical_switch_repeatability_0p46pct",
        },
        "F4": {
            "description": "Passive 8x1 MMF combiner (1/8 splitting loss) + high-speed intra-exposure scrambler",
            "combiner_efficiency": (
                10.0 ** (-(10.0 * np.log10(len(w5a)) + 1.2 + atten_mmf_db) / 10.0)
            ).tolist(),
            "t_switch_s": 0.005,
            "t_blank_s": 0.002,
            "t_pzt_settle_s": 0.008,
            "t_tia_adc_s": 0.001,
            "t_overhead_s": 0.0005,
            "switch_repeatability_rel_rms": 0.001,
            "speckle_static_fraction": 0.25,
            "speckle_roi_corr_um": 65.0,
            "speckle_wl_corr_nm": 4.0,
            "speckle_frame_rho": 0.10,
            "speckle_tau_c_s": 0.01,
            "source_provenance": "L2_module_b1_MMF_passive_8x1_combiner_with_fast_scrambler",
        },
    }

    # Compute exact wall-time allocation & Track 1 sample-plane power balancing for each frontend
    target_field_power_avg_W = E_sample_eq99x * field_area_m2
    for fname, fcfg in frontends_5a.items():
        n_k = len(w5a)
        overhead_s = n_k * (fcfg["t_switch_s"] + fcfg["t_blank_s"]) + 4 * n_k * (
            fcfg["t_pzt_settle_s"] + fcfg["t_tia_adc_s"] + fcfg["t_overhead_s"]
        )
        t_exp_step = (WALL_TIME_S - overhead_s) / (4.0 * n_k)
        assert t_exp_step > 0.005, f"Insufficient exposure time for {fname}: {t_exp_step}"
        total_exp_s = 4.0 * n_k * t_exp_step
        slot_duty = 4.0 * t_exp_step / WALL_TIME_S  # fraction of t_wall each laser is on
        eff_total = np.asarray(fcfg["combiner_efficiency"], dtype=float) * eta_illum_5a_base
        max_sample_field_W = (rated_mW * 1e-3) * eff_total
        # Target equal time-averaged sample field power per channel = target_field_power_avg_W / n_k
        desired_inst_sample_W = np.full(n_k, (target_field_power_avg_W / n_k) / slot_duty, dtype=float)
        # Check whether catalog power caps any channel (e.g., 515 nm 10 mW on passive F4!)
        capped = desired_inst_sample_W > max_sample_field_W
        actual_inst_sample_W = np.minimum(desired_inst_sample_W, max_sample_field_W)
        # Water-filling rebalance across uncapped channels so total sample-plane irradiance matches Track 1
        # while faithfully preserving the hardware 10 mW ceiling on capped channels (e.g., 515 nm on F4).
        if np.any(capped):
            deficit_W = float(np.sum(desired_inst_sample_W - actual_inst_sample_W))
            uncapped = ~capped
            add_per_ch = deficit_W / float(np.count_nonzero(uncapped))
            actual_inst_sample_W[uncapped] += add_per_ch
            assert np.all(actual_inst_sample_W <= max_sample_field_W + 1e-15), f'{fname} exceeded catalog power after rebalance' 
        attenuation_factors = actual_inst_sample_W / max_sample_field_W
        actual_avg_E = float(np.sum(actual_inst_sample_W * slot_duty) / field_area_m2)
        fcfg.update(
            {
                "overhead_total_s": float(overhead_s),
                "t_exp_per_step_s": float(t_exp_step),
                "total_exposure_s": float(total_exp_s),
                "per_line_duty_cycle": float(slot_duty),
                "max_sample_field_power_mW": (max_sample_field_W * 1e3).tolist(),
                "desired_inst_sample_field_mW": (desired_inst_sample_W * 1e3).tolist(),
                "actual_inst_sample_field_mW": (actual_inst_sample_W * 1e3).tolist(),
                "attenuation_factors": attenuation_factors.tolist(),
                "catalog_power_capped_channels": [int(w5a[i]) for i in np.flatnonzero(capped)],
                "time_avg_sample_irradiance_W_m2": actual_avg_E,
                "track1_irradiance_rel_diff_vs_4b": float((actual_avg_E - E_sample_eq99x) / E_sample_eq99x),
            }
        )

    hw_5a = {
        "architecture": "5a_K8_margin_serial_4step_CW_combiner",
        "wavelengths_nm": w5a.tolist(),
        "sku_catalog": [
            {
                "wavelength_nm": float(w),
                "sku": sku_rows[int(w)]["sku"],
                "rated_power_mW": float(sku_rows[int(w)]["output_mW_design_bin"]),
                "min_nm": float(sku_rows[int(w)]["manufacturer_min_nm"]),
                "max_nm": float(sku_rows[int(w)]["manufacturer_max_nm"]),
            }
            for w in w5a
        ],
        "wall_time_s": WALL_TIME_S,
        "n_pzt_steps_per_line": 4,
        "total_steps": 4 * len(w5a),
        "sample_NA": NA_SAMPLE,
        "roi_radius_um": ROI_RADIUS_UM,
        "roi_area_m2": ROI_AREA_M2,
        "kohler_field_area_m2": field_area_m2,
        "eta_illum_after_combiner": eta_illum_5a_base.tolist(),
        "return_optics_transmission": eta_return_5a,
        "detector_model": "Hamamatsu_S1337_16BQ_Caliber_II_plus_24bit_TIA_ADC",
        "adc_bits": 24,
        "tia_temp_K": 298.15,
        "frontends": frontends_5a,
        "arm_power_split": {
            "sample_arm_fraction_of_incident": 0.48,
            "reference_arm_fraction_of_incident": 0.48,
            "visibility_overlap_factor": 0.96,
        },
    }
    p_hw5a = INPUTS_DIR / "hardware_5a_cw_frontends.json"
    atomic_json(p_hw5a, hw_5a)

    # Verify 405 nm / OD 5 sample-plane sub-400 nm UV budget (200-400 vs 200-1100 nm)
    w_uv = np.linspace(200.0, 1100.0, 90001)  # 0.01 nm step
    uv_mask = w_uv <= 400.0
    uv_check = {}
    for blue_shift in (0.0, -1.0):
        t_filt = smooth_lp_405_od5(w_uv, edge_nm=LP_EDGE_NM + blue_shift, od=LP_OD)
        # 4b EQ-99X full 200-1100 nm spectrum
        s4b = _load_eq99x_radiance_w_m2_sr_nm(w_uv)
        s4b = s4b / simpson(s4b, x=w_uv)
        s_uv_flat = np.where(uv_mask, 1.0, 0.0)
        s_uv_flat = s_uv_flat / simpson(s_uv_flat, x=w_uv)
        p_tot_4b = float(simpson(t_filt * s4b, x=w_uv))
        p_uv_4b = float(simpson((t_filt * s4b)[uv_mask], x=w_uv[uv_mask]))
        # Include pre-filter UV stray (1e-3, attenuated by filter) + mechanical bypass (2.0e-5 < 3.7e-5)
        p_inband_uv = float(simpson((t_filt * s_uv_flat)[uv_mask], x=w_uv[uv_mask]))
        f_4b = (p_uv_4b + LP_PREFILTER_UV_STRAY * p_inband_uv + LP_BYPASS_ENGINEERING) / (
            p_tot_4b + LP_PREFILTER_UV_STRAY * p_inband_uv + LP_BYPASS_ENGINEERING
        )

        # 5a_K8_margin worst-case (-5 nm center shift + multimode Lorentzian wings + crosstalk)
        ext = analytical_extinction_matrix(len(w5a), pert=0.0)
        slot_w = np.sum(ext * (1.0 / len(w5a)), axis=0)
        s5a_tot = np.zeros_like(w_uv)
        for k, c in enumerate(w5a):
            prof = analytical_5a_spectrum(w_uv - (c - 5.0), pert=0.0)
            prof = prof / simpson(prof, x=w_uv)
            s5a_tot += slot_w[k] * prof * dichroic_path_transmission(w5a, k, w_uv)
        p_tot_5a = float(simpson(t_filt * s5a_tot, x=w_uv))
        p_uv_5a = float(simpson((t_filt * s5a_tot)[uv_mask], x=w_uv[uv_mask]))
        f_5a = (p_uv_5a + LP_PREFILTER_UV_STRAY * p_inband_uv + LP_BYPASS_ENGINEERING) / (
            p_tot_5a + LP_PREFILTER_UV_STRAY * p_inband_uv + LP_BYPASS_ENGINEERING
        )

        uv_check[f"blue_shift_{blue_shift:+.0f}nm"] = {
            "4b_EQ99X_sub400_ratio": f_4b,
            "4b_pass_lt_1e4": bool(f_4b < 1e-4),
            "5a_K8_margin_worst_minus5nm_sub400_ratio": f_5a,
            "5a_pass_lt_1e4": bool(f_5a < 1e-4),
            "mechanical_bypass_modeled": LP_BYPASS_ENGINEERING,
            "mechanical_bypass_limit": 3.7e-5,
        }
        assert f_4b < 1e-4 and f_5a < 1e-4, f"405nm/OD5 UV budget failed: {uv_check}"

    uv_check["observation_integration_support_nm"] = [405.0, 905.0]
    uv_check["scope"] = "Sampled optical model hard support and separate nonzero engineering leakage budget, not absolute dose certification"
    p_uv = INPUTS_DIR / "uv_405nm_od5_verification.json"
    atomic_json(p_uv, uv_check)

    # 4D Speckle Correlation Kernels (ROI x Wavelength x Frame x Time) + PSD & Separability Verification
    coords_um = np.asarray(GEOM["centers_nm"], dtype=float) / 1000.0
    roi_dist = np.linalg.norm(coords_um[:, None, :] - coords_um[None, :, :], axis=-1)
    speckle_specs = {}
    speckle_factors = {}

    def _build_4d_kernel_audit(route: str, frontend: str, w_arr: np.ndarray, cfg: dict) -> dict:
        n_r = 5
        n_k = len(w_arr)
        n_m = 6 if route == "4b" else 4
        # Wall-time timestamps t_{k,m} within t_wall = 1.0 s
        if route == "4b":
            step_dt = WALL_TIME_S / n_m
            t_km = np.broadcast_to((np.arange(n_m) + 0.5) * step_dt, (n_k, n_m)).copy()
        else:
            slot_dt = WALL_TIME_S / n_k
            step_dt = slot_dt / n_m
            t_km = np.array(
                [[k * slot_dt + (m + 0.5) * step_dt for m in range(n_m)] for k in range(n_k)],
                dtype=float,
            )

        c_roi = np.exp(-roi_dist / cfg["speckle_roi_corr_um"])
        c_wl = np.exp(-0.5 * ((w_arr[:, None] - w_arr[None, :]) / cfg["speckle_wl_corr_nm"]) ** 2)
        m_idx = np.arange(n_m)
        c_frame = cfg["speckle_frame_rho"] ** np.abs(m_idx[:, None] - m_idx[None, :])

        # Build full (R*K*M, R*K*M) unit-variance correlation matrix
        # Index ordering: (r, k, m) flattened
        n_tot = n_r * n_k * n_m
        alpha_s = cfg["speckle_static_fraction"]
        # Static block: C_roi x C_wl x ones(M, M)
        c_static = np.kron(np.kron(c_roi, c_wl), np.ones((n_m, n_m), dtype=float))
        # Dynamic block: C_roi x (C_wl * C_frame * C_t(t_km, t_ln))
        t_flat = t_km.ravel()  # (K*M,)
        c_time_km = np.exp(-np.abs(t_flat[:, None] - t_flat[None, :]) / cfg["speckle_tau_c_s"])
        c_wl_frame = np.kron(c_wl, c_frame)
        c_dyn_km = c_wl_frame * c_time_km
        c_dyn = np.kron(c_roi, c_dyn_km)

        c_unit = alpha_s * c_static + (1.0 - alpha_s) * c_dyn
        c_unit = 0.5 * (c_unit + c_unit.T)
        factor = np.linalg.cholesky(c_unit)
        reconstruction = float(np.linalg.norm(factor @ factor.T - c_unit, "fro"))
        if reconstruction >= 1e-13:
            raise RuntimeError((route, frontend, reconstruction))
        speckle_factors[f"{route}__{frontend}__{n_k}"] = factor
        eigs = np.linalg.eigvalsh(c_unit)
        min_eig = float(eigs[0])
        if min_eig < -1e-12:
            raise RuntimeError(f"protocol_invalid_kernel: {route}/{frontend} min_eig={min_eig}")

        # Best separable Kronecker approximation (ROI x WL x Frame x mean_time) Frobenius relative residual
        c_t_frame = np.exp(-np.abs(m_idx[:, None] - m_idx[None, :]) * step_dt / cfg["speckle_tau_c_s"])
        c_sep_km = np.kron(c_wl, alpha_s * np.ones((n_m, n_m)) + (1.0 - alpha_s) * (c_frame * c_t_frame))
        c_sep = np.kron(c_roi, c_sep_km)
        frob_rel = float(np.linalg.norm(c_unit - c_sep, "fro") / np.linalg.norm(c_unit, "fro"))

        return {
            "route": route,
            "frontend": frontend,
            "matrix_dim": n_tot,
            "static_fraction": alpha_s,
            "roi_corr_um": cfg["speckle_roi_corr_um"],
            "wl_corr_nm": cfg["speckle_wl_corr_nm"],
            "frame_rho": cfg["speckle_frame_rho"],
            "tau_c_s": cfg["speckle_tau_c_s"],
            "min_eigenvalue_unit_var": min_eig,
            "max_eigenvalue_unit_var": float(eigs[-1]),
            "psd_verified": bool(min_eig >= -1e-12),
            "cholesky_reconstruction_frobenius_abs": reconstruction,
            "kronecker_separability_frob_rel_residual": frob_rel,
            "effective_independent_modes_proxy": float(n_tot / np.sum(c_unit ** 2) * n_tot),
        }

    # Audit 4b (broadband low-coherence residual speckle model for Tier-2 sensitivity)
    cfg_4b_sp = {
        "speckle_static_fraction": 0.40,
        "speckle_roi_corr_um": 90.0,
        "speckle_wl_corr_nm": 8.0,
        "speckle_frame_rho": 0.40,
        "speckle_tau_c_s": 0.25,
    }
    speckle_specs["4b_K10__broadband"] = _build_4d_kernel_audit("4b", "broadband", w4b, cfg_4b_sp)
    speckle_specs["4b_same8__broadband"] = _build_4d_kernel_audit("4b", "broadband", WAVELENGTHS["same8"], cfg_4b_sp)
    for fname, fcfg in frontends_5a.items():
        speckle_specs[f"5a_K8_margin__{fname}"] = _build_4d_kernel_audit("5a", fname, w5a, fcfg)

    p_sp = INPUTS_DIR / "speckle_4d_kernels.json"
    atomic_json(p_sp, speckle_specs)

    p_factors = INPUTS_DIR / "speckle_4d_factors.npz"
    np.savez_compressed(p_factors, **speckle_factors)
    extra_meta = {
        p_factors.name: {"sha256": file_sha256(p_factors), "source": "Frozen NumPy Cholesky factors"},
        p_src.name: {"sha256": file_sha256(p_src), "source": "L2_EQ99X_digitized_plus_Xe75W_and_3200K_QTH"},
        p_hw4b.name: {"sha256": file_sha256(p_hw4b), "source": "L2_4b_spectrometer_etendue_FWC_walltime"},
        p_hw5a.name: {"sha256": file_sha256(p_hw5a), "source": "L2_5a_CW_catalog_FS_F1_F3_F4_frontends"},
        p_uv.name: {"sha256": file_sha256(p_uv), "source": "L2_405nm_OD5_sample_plane_UV_budget_check"},
        p_sp.name: {"sha256": file_sha256(p_sp), "source": "L2_4D_speckle_correlation_kernels_PSD_audit"},
    }
    return extra_meta, {"hw_4b": hw_4b, "hw_5a": hw_5a, "uv_check": uv_check, "speckle": speckle_specs}


def build_protocol_exec_v3(
    inputs_manifest: dict,
    *,
    exploratory_n_m4_m5: int = 24,
    timing_benchmark: dict | None = None,
) -> dict:
    """Build executable Stage B protocol (Patch P3) resolving track-mismatch contradiction."""
    w48_0 = wilson_ci_95(0, 48)
    w48_44 = wilson_ci_95(44, 48)
    w48_40 = wilson_ci_95(40, 48)
    w24_0 = wilson_ci_95(0, 24)

    protocol = {
        "protocol_id": "visnir_stage_b_exec_v3_20261223",
        "protocol_version": "3.0-executable",
        "supersedes_freeze": "work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222/protocol_stage_b_frozen.json",
        "created_utc": utc_now_iso(),
        "scope_and_validation_level": {
            "validation_level": "L2_engineering_screening",
            "hardware_L3_certification_claimed": False,
            "critical_failure_5pct_upper_bound_claimed": False,
            "explicit_wilson_disclaimer": (
                f"At engineering screening sample size n=48, even 0/48 failures yields a two-sided "
                f"95% Wilson upper bound of {w48_0[1]*100:.4f}% (exact {w48_0[1]:.8f}). "
                f"Thresholds 44/48 ({w48_44[0]*100:.2f}% lower) and 40/48 ({w48_40[0]*100:.2f}% lower) "
                f"serve ONLY as engineering screening reference lines; <=5% critical-failure-rate "
                f"certification is explicitly NOT claimed."
            ),
        },
        "item41_patches_applied": {
            "P1_405nm_OD5_and_CSV_table_kernel": (
                "Legacy 400 nm filter completely removed; unified 405 nm / OD 5 table "
                "(inputs/filter_405nm_od5_table.csv, mechanical bypass 2.0e-5 < 3.7e-5) applied across "
                "all routes; solver strictly loads synthetic CSV calibration tables with separate numerical implementation and never calls "
                "observer analytical lineshape/extinction/coating functions."
            ),
            "P2_pre_obs_truth_commitment_4process": (
                "Four-process separation with UTC timestamp and SHA-256 chain: "
                "(1) gen_truth_vault.py -> private_truth_vault/ + truth_commitment_pre_obs.json "
                "written BEFORE observations; (2) observe_stage_b.py -> 15 named RNG substreams + "
                "6-field whitelist NPZs + observation_seal.json; (3) solve_stage_b.py -> independent "
                "SOLVER_MASTER_SEED + deny-by-default sys.addaudithook + fit_seal.json separating "
                "DE budget exhaustion and TRF acceptance; (4) score_stage_b.py -> verifies all seals "
                "and single-byte in-memory tamper rejection before opening private_truth_vault/."
            ),
            "P3_executable_protocol_and_denominator_consistency": (
                "Resolved prior protocol contradiction between track-mismatch exclusion vs denominator "
                "retention: ALL scheduled specimen IDs (n=48 confirmatory; n=48 or pre-registered "
                "proportional n=24 [8,6,5,5] exploratory) are strictly retained in the scheduled "
                "denominator. Track mismatch, fringe jump, bound hit, saturation, missing channel, "
                "fallback, or non-convergence are ALL recorded as failures with itemized counts."
            ),
        },
        "routes_and_stack": {
            "primary_comparison": ["4b_K10", "5a_K8_margin"],
            "same8_role": "algorithmic_control_only_not_5a_procurement_baseline",
            "wavelengths_nm": {k: v.tolist() for k, v in WAVELENGTHS.items()},
            "film_stack": "4-layer_PMMA_PSS_SOC_TiO2_on_Cu_Caliber_II_no_BARC",
            "barc_included": False,
            "parameter_names": list(PARAM_NAMES),
            "public_search_box": {
                name: [float(lo), float(hi)] for name, lo, hi in zip(PARAM_NAMES, LO, HI)
            },
            "roi_geometry": {
                "n_rois": 5,
                "centers_um": (np.asarray(GEOM["centers_nm"], dtype=float) / 1000.0).tolist(),
                "roi_radius_um": ROI_RADIUS_UM,
                "roi_area_m2": ROI_AREA_M2,
            },
        },
        "solver_protocols": {
            "A01_primary": {
                "prior_used": False,
                "statistical_covariance_formula": (
                    "Sigma_ik = (M_k^+ diag(var_frames_ik) (M_k^+)^T)_{[1:3,1:3]} / cal_e_ik^2; "
                    "sigma_r_ik = sqrt(0.5 * tr(Sigma_ik))"
                ),
                "model_error_floor": A01_MODEL_FLOOR,
                "effective_weight": "1.0 / hypot(sigma_r_ik, 0.01)",
                "calibration_source": "inputs/*.csv table interpolation + Gauss-Legendre/Chebyshev projection only",
            },
            "P2p0_secondary": {
                "prior_used": True,
                "prior_sigma_nm": PRIOR_P2P0_SIGMA_NM,
                "prior_source": "inputs/blind_prior_p2p0_public.json (pre-committed in truth_commitment_pre_obs.json)",
                "effective_data_weight": "1.0 / hypot(sigma_r_ik, 0.01)",
                "role": "exploratory_secondary_prior_assisted_protocol",
            },
        },
        "hard_gates_and_unified_denominator_rule": {
            "center_gap_abs_error_nm_lt": GATE_CENTER_GAP_NM,
            "max_biaxial_tilt_abs_error_deg_lt": GATE_MAX_TILT_DEG,
            "zero_film_bound_hit_margin_nm_gt": GATE_FILM_BOUND_MARGIN_NM,
            "max_5roi_outer_err_nm_le": GATE_MAX_5ROI_NM,
            "five_roi_equivalence_note": "max_5roi_err_nm <= 2.5 nm over all 5 ROIs is mathematically equivalent to outer 4 ROIs <= 2.5 nm when center |delta_L0| < 1.0 nm.",
            "trf_accepted_required": True,
            "max_demod_cond": MAX_DEMOD_COND,
            "fringe_jump_threshold_nm": FRINGE_JUMP_NM,
            "track1_irradiance_match_rel_tol": 0.01,
            "track2_same8_cov_trace_rel_tol": 0.005,
            "track2_cross_avg_roi_sum_inverse_cov_trace_rel_tol": 0.01,
            "track2_scale_solver": "Positive brentq, fix 5a TIA ranges at nominal electron-matched design point, full covariance with modeled detector and monitor frame variances",
            "tier0_c3_acceptance": {
                "abs_L0_nm_strict_lt": 0.5, "max_5ROI_nm_strict_lt": 1.0,
                "no_fringe_jump": True, "trf_accepted": True,
                "per_route_per_sign_geometry_required": [8, 8],
                "interior_joint_zero_film_boundary_required": [24, 24],
                "sensitivity_ids": ["01", "02"], "sensitivity_distance_nm": 0.15,
            },
            "unified_denominator_disposition": (
                "EVERY scheduled specimen ID is permanently retained in the scheduled denominator. "
                "Critical failures (track_mismatch, fringe_jump, film_bound_hit, saturation, "
                "missing_channel, demod_ill_conditioned, solver_fallback, trf_rejected, psd_violation) "
                "are NEVER excluded or replaced; every failure mode is counted individually and as a union."
            ),
            "joint_pass_formula": (
                "trf_accepted AND (not any_critical_failure) AND (|delta_L0_nm| < 1.0) AND "
                "(max(|delta_beta_x_deg|, |delta_beta_y_deg|) < 0.002) AND "
                "(min_film_margin_nm > 0.05) AND (max_5roi_err_nm <= 2.5)"
            ),
        },
        "sample_size_and_statistics": {
            "confirmatory_n": 48,
            "exploratory_m4_m5_n": int(exploratory_n_m4_m5),
            "exploratory_m6_n": 48,
            "exploratory_same8_track2_n": 24,
            "strata_n48": [
                {"name": name, "n_full": nf, "n_prereg_sub24": ns}
                for name, nf, ns in STRATA_SPEC_N48
            ],
            "preregistered_n24_ids": pre_registered_n24_ids(),
            "wilson_95_benchmarks": {
                "n48_0_of_48_failure": {"low_pct": w48_0[0] * 100, "high_pct": w48_0[1] * 100},
                "n48_44_of_48_ref_80pct": {"low_pct": w48_44[0] * 100, "high_pct": w48_44[1] * 100},
                "n48_40_of_48_ref_70pct": {"low_pct": w48_40[0] * 100, "high_pct": w48_40[1] * 100},
                "n24_0_of_24_failure": {"low_pct": w24_0[0] * 100, "high_pct": w24_0[1] * 100},
            },
            "primary_confirmatory_family": [
                "M1_Track1_Tier1_A01: 4b_K10 vs 5a_K8_margin joint pass rate paired difference (n=48)",
                "M2_Track1_Tier2_A01: 4b_K10 vs 5a_K8_margin joint pass rate paired difference (n=48)",
            ],
            "fwer_control": {"method": "Holm-Bonferroni", "alpha_fwer": 0.05},
            "paired_inference": {
                "exact_test": "exact_two_sided_McNemar",
                "bootstrap_B": 10000,
                "bootstrap_seed": 2026122299,
                "bootstrap_unit": "stratified_within_strata_specimen_ID",
            },
        },
        "perturbation_tiers_and_drift": {
            "drift_pivot_nm": DRIFT_PIVOT_NM,
            "drift_scale_edge_nm": list(DRIFT_SCALE_EDGE_NM),
            "drift_tiers_pm": [1.0, 2.0, 5.0],
            "drift_modes": [
                "additive_common",
                "axis_scale",
                "channel_independent_zero_mean",
                "joint",
            ],
            "Tier1_typical": {
                "b1b_tier": 1,
                "e2_tier": 1,
                "b3_tier": 1,
                "b3_mode": "common_air",
                "d1_tier": 1,
                "b2_tier": 1,
                "rf_delta_T_K_max": 0.15,
                "rf_delta_d_nm_max": 15.0,
                "pzt_scale_err": 0.002,
                "pzt_jitter_nm": 0.2,
                "pzt_hyst_rel": 0.002,
                "pzt_creep_nm": 0.2,
                "lamp_fluct_rms": 0.0015,
                "wl_drift_mode": "joint",
                "wl_drift_pm": 1.0,
                "calibration_residual_sigma": 1.0,
                "speckle_pct": 0.0,
            },
            "Tier2_joint_stress": {
                "b1b_tier": 2,
                "e2_tier": 2,
                "b3_tier": 2,
                "b3_mode": "independent",
                "d1_tier": 2,
                "b2_tier": 2,
                "rf_delta_T_K_max": 0.50,
                "rf_delta_d_nm_max": 50.0,
                "pzt_scale_err": 0.005,
                "pzt_jitter_nm": 0.5,
                "pzt_hyst_rel": 0.005,
                "pzt_creep_nm": 0.5,
                "lamp_fluct_rms": 0.0030,
                "wl_drift_mode": "joint",
                "wl_drift_pm": 2.0,
                "calibration_residual_sigma": 1.0,
                "speckle_pct": 1.0,
            },
        },
        "experiment_matrix": {
            "Tier0_precheck": {
                "role": "mandatory_pre_run_P1_closure_gate",
                "n": 8,
                "routes": ["4b_K10", "5a_K8_margin"],
                "scenarios": ["T0_C2_cal", "T0_C3_plus", "T0_C3_minus"],
            },
            "M1_Track1_Tier1": {
                "role": "primary_confirmatory_1",
                "track": "track1_irradiance_exposure",
                "n": 48,
                "routes": ["4b_K10", "5a_K8_margin"],
                "protocols": ["A01", "P2p0"],
            },
            "M2_Track1_Tier2": {
                "role": "primary_confirmatory_2",
                "track": "track1_irradiance_exposure",
                "n": 48,
                "routes": ["4b_K10", "5a_K8_margin"],
                "protocols": ["A01", "P2p0"],
            },
            "M3_Track2_Tier1": {
                "role": "exploratory_algorithmic_track2",
                "track": "track2_covariance",
                "n": 48,
                "routes": ["4b_K10", "5a_K8_margin"],
                "protocols": ["A01", "P2p0"],
                "same8_control": {
                    "role": "exploratory_same_wavelength_diagnostic_control",
                    "n": 24,
                    "routes": ["4b_same8", "5a_same8"],
                    "protocols": ["A01"],
                },
            },
            "M4_Wavelength_Drift_Redline": {
                "role": "exploratory_redline_sweep",
                "track": "track1_irradiance_exposure",
                "n": int(exploratory_n_m4_m5),
                "routes": ["4b_K10", "5a_K8_margin"],
                "modes": [
                    "additive_common",
                    "axis_scale",
                    "channel_independent_zero_mean",
                    "joint",
                ],
                "tiers_pm": [1.0, 2.0, 5.0],
                "protocols": ["A01"],
            },
            "M5_5a_Fiber_and_4D_Speckle": {
                "role": "exploratory_fiber_and_speckle_redline",
                "track": "track1_irradiance_exposure",
                "n": int(exploratory_n_m4_m5),
                "route": "5a_K8_margin",
                "frontends": ["FS", "F1", "F3", "F4"],
                "speckle_tiers_pct": [0.0, 1.0, 3.0],
                "protocols": ["A01"],
            },
            "M6_4b_Source_Comparison": {
                "role": "exploratory_4b_white_light_comparison",
                "track": "track1_irradiance_exposure_native_source",
                "n": 48,
                "route": "4b_K10",
                "sources": ["EQ99X_LDLS", "Xenon_Arc_75W", "Halogen_QTH_3200K"],
                "protocols": ["A01", "P2p0"],
            },
        },
        "inputs_manifest_sha256": inputs_manifest["manifest_self_sha256"],
        "timing_benchmark": timing_benchmark or {"status": "pending_tier0_benchmark"},
    }
    p_proto = OUT / "protocol_stage_b_exec_v3.json"
    atomic_json(p_proto, protocol)
    return protocol


def run_build(exploratory_n: int = 24, timing_benchmark: dict | None = None) -> dict:
    snapshot_frozen_inputs("before")
    cal_meta = build_calibration_csv_tables()
    extra_meta, details = build_hardware_and_radiometry_inputs()
    all_files = {**cal_meta, **extra_meta}
    manifest = {
        "created_utc": utc_now_iso(),
        "directory": rel_posix(INPUTS_DIR),
        "file_count": len(all_files),
        "files": all_files,
    }
    manifest["manifest_self_sha256"] = sha256_bytes(stable_json_bytes(manifest))
    atomic_json(INPUTS_DIR / "inputs_manifest.json", manifest)
    proto = build_protocol_exec_v3(
        manifest, exploratory_n_m4_m5=exploratory_n, timing_benchmark=timing_benchmark
    )
    print(
        f"Built {len(all_files)} input files & protocol_stage_b_exec_v3.json "
        f"(exploratory_n={exploratory_n})",
        flush=True,
    )
    print("UV 405nm/OD5 check:", details["uv_check"], flush=True)
    for fname, fcfg in details["hw_5a"]["frontends"].items():
        print(
            f"  5a {fname}: t_exp_step={fcfg['t_exp_per_step_s']*1e3:.2f} ms, "
            f"E_avg={fcfg['time_avg_sample_irradiance_W_m2']:.2f} W/m^2 "
            f"(rel={fcfg['track1_irradiance_rel_diff_vs_4b']:+.2e}), "
            f"capped={fcfg['catalog_power_capped_channels']}",
            flush=True,
        )
    for k, v in details["speckle"].items():
        print(
            f"  Speckle {k}: dim={v['matrix_dim']}, min_eig={v['min_eigenvalue_unit_var']:.3e}, "
            f"sep_frob={v['kronecker_separability_frob_rel_residual']:.4f}",
            flush=True,
        )
    from stage_b_config import seal_code_and_inputs
    seal_code_and_inputs()
    print("executed_count=1 skipped_count=0", flush=True)
    return manifest


if __name__ == "__main__":
    n_exp = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    run_build(exploratory_n=n_exp)
