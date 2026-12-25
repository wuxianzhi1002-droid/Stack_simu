"""Shared PMMA physical baseline, Sultanova dispersion, frozen input guard, and 8P blind solver."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
from scipy.optimize import differential_evolution, least_squares
from scipy.signal import find_peaks
from scipy.special import j1
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parents[3]
CODE_DIR = Path(__file__).resolve().parent
OUT_DIR = ROOT / "work/04_results_and_datasets" / CODE_DIR.name

V1_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v1"
V2_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v2"
V3_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3"
V4_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4"
V4_OUT = ROOT / "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4"
V5_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5"
V5_OUT = ROOT / "work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5"
VIS400_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1"
VIS400_OUT = ROOT / "work/04_results_and_datasets/sparse_wavelength_vis400_k8_20261216_v1"

for _p in (V4_CODE, V3_CODE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import common_baseline_v4 as v4_cb  # noqa: E402
from common_baseline_v4 import (  # noqa: E402, F401
    BOUNDARY_TOL_NM,
    FRINGE_SKIP_NM,
    LEGACY_LIMITS_7P,
    LOWER,
    LOWER_8P,
    Q_E,
    SCALE,
    SCALE_8P,
    STRICT_LIMITS_7P,
    STRICT_LIMITS_8P,
    UNIT_TO_REPORT_7P,
    UNIT_TO_REPORT_8P,
    UPPER,
    UPPER_8P,
    ComplexCavityModel8P,
    Port1Radiometry,
    atomic_bytes,
    atomic_json,
    c79_group_index,
    c79_refractive_index,
    coherence_envelope,
    detector_circuit_params,
    file_sha256,
    get_v3_target_configs,
    load_frozen_bundle,
    responsivity_a_per_w,
    rf_slab_effective_reflection,
    uv_si_qe,
    validate_contract,
    wilson_ci_95,
)
from lineshape_and_forward_v3 import (  # noqa: E402, F401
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

PARAM_COLS_7P_PMMA = ("gap_nm", "beta_x_deg", "beta_y_deg", "PMMA_nm", "PSS_nm", "SOC_nm", "TiO2_nm")
PARAM_COLS_8P_PMMA = (*PARAM_COLS_7P_PMMA, "dz_arm_nm")

# Nominal 100 um PMMA stack: [L0_um, beta_x_deg, beta_y_deg, PMMA_nm, PSS_nm, SOC_nm, TiO2_nm, dz_arm_um]
THETA_NOMINAL_PMMA_7P = np.array([100.0, 0.008, 0.006, 30.0, 10.0, 40.0, 40.0], dtype=float)
THETA_NOMINAL_PMMA_8P = np.array([100.0, 0.008, 0.006, 30.0, 10.0, 40.0, 40.0, 0.0], dtype=float)

# Frozen Opt250 10 wavelengths (nm)
OPT250_K10 = np.array([289.0, 298.0, 302.0, 362.0, 364.0, 368.0, 473.0, 488.0, 532.0, 597.0], dtype=float)


def pmma_sultanova_index(wave_nm: np.ndarray) -> np.ndarray:
    """
    PMMA refractive index from Sultanova, Kasarova & Nikolov (2009):
        n^2(lambda_um) = 1 + 1.1819 * lambda_um^2 / (lambda_um^2 - 0.011313)
        k(lambda) = 0 for lambda >= 250 nm.
    """
    w = np.asarray(wave_nm, dtype=float)
    if np.any(w < 250.0):
        raise ValueError(f"PMMA Sultanova dispersion valid for lambda >= 250 nm, got min={float(np.min(w))}")
    lam_um2 = (w / 1000.0) ** 2
    n2 = 1.0 + (1.1819 * lam_um2) / (lam_um2 - 0.011313)
    return np.sqrt(n2).astype(np.complex128)


def extended_si_ingas_qe(wave_nm: np.ndarray, detector_type: str = "uv_si_nir") -> np.ndarray:
    """
    Extended QE curve:
      - 'uv_si_nir': UV-enhanced Si up to 1050 nm (identical to uv_si_qe on 200-800 nm, roll-off 800-1050 nm)
      - 'ingaas': InGaAs photodiode for 700-1650 nm
    """
    w = np.asarray(wave_nm, dtype=float)
    if detector_type == "uv_si_nir":
        knots_nm = np.array([200.0, 220.0, 250.0, 300.0, 350.0, 400.0, 500.0, 600.0, 700.0, 800.0, 900.0, 1000.0, 1050.0, 1100.0])
        knots_qe = np.array([0.68,  0.65,  0.60,  0.58,  0.63,  0.68,  0.74,  0.78,  0.76,  0.70,  0.55,  0.28,   0.12,   0.02])
        return np.interp(w, knots_nm, knots_qe)
    if detector_type == "ingaas":
        knots_nm = np.array([650.0, 700.0, 800.0, 900.0, 1000.0, 1200.0, 1400.0, 1550.0, 1600.0, 1700.0])
        knots_qe = np.array([0.10,  0.20,  0.45,  0.72,  0.80,   0.85,   0.85,   0.82,   0.78,   0.25])
        return np.interp(w, knots_nm, knots_qe)
    raise ValueError(f"Unknown detector_type: {detector_type}")


class ComplexCavityModel8P_PMMA(ComplexCavityModel8P):
    """
    8-parameter 13-path p-polarized TMM cavity model supporting PMMA (Sultanova 2009)
    or frozen HSQ control as top film layer (n[2]).
    """

    def __init__(
        self,
        wave_nm: np.ndarray,
        geometry: dict,
        centers_nm: np.ndarray | None = None,
        *,
        top_material: str = "PMMA",
    ):
        super().__init__(wave_nm, geometry, centers_nm=centers_nm)
        self.top_material = top_material
        if top_material == "PMMA":
            self.n[2] = pmma_sultanova_index(self.wave)
        elif top_material == "HSQ":
            pass
        else:
            raise ValueError(f"Unknown top_material: {top_material}")


class ExtendedPort1Radiometry:
    """
    Wraps frozen Port1Radiometry ('Diel_5050') on 200-600 nm without modification,
    and provides an explicitly labeled equal-total-power / band-extended radiometry adapter
    for Vis-NIR (400-1050 nm) and NIR (700-1600 nm) architectural comparisons.
    """

    def __init__(self, scenario: str = "Diel_5050"):
        self.frozen_rad = Port1Radiometry(scenario)
        self.mean_total_dc_uW = self.frozen_rad.mean_total_dc_uW  # 3.724418 uW/ROI

    def channel_powers_W(
        self,
        wave_nm: np.ndarray,
        *,
        budget_mode: str = "equal_total_power",
        filter_bw_nm: float = 0.05,
        eta_mono: float = 1.0,
        power_mult: float = 1.0,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        w = np.asarray(wave_nm, dtype=float)
        if np.all((w >= 200.0) & (w <= 600.0)):
            pa, pb, c = self.frozen_rad.channel_powers_W(
                w, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm, eta_mono=eta_mono
            )
            return pa * power_mult, pb * power_mult, c * power_mult

        if budget_mode != "equal_total_power":
            raise ValueError("Outside 200-600 nm only equal_total_power architectural budget is defined.")
        # Smooth spectral arm ratio extrapolated from frozen 400-600 nm Diel_5050 Port_1 (mean P_A/P_B ~ 0.48/0.52, |C|/2sqrt(PaPb) ~ 0.99)
        w_clip = np.clip(w, 200.0, 600.0)
        pa_ref, pb_ref, c_ref = self.frozen_rad.channel_powers_W(
            w_clip, budget_mode="equal_total_power", filter_bw_nm=filter_bw_nm, eta_mono=1.0
        )
        # Re-normalize total DC sum per ROI to mean_total_dc_uW * eta_mono * power_mult
        raw_mean_W = float(np.mean(pa_ref + pb_ref))
        target_mean_W = self.mean_total_dc_uW * 1e-6 * eta_mono * power_mult
        scale = target_mean_W / max(raw_mean_W, 1e-30)
        return pa_ref * scale, pb_ref * scale, c_ref * scale


def frozen_input_paths_all() -> list[Path]:
    """Collect all read-only frozen upstream paths (v1-v5 + vis400_k8) to guarantee zero modification."""
    paths = list(v4_cb.frozen_input_paths_v4())
    extra_dirs = (
        V4_CODE,
        V5_CODE,
        VIS400_CODE,
    )
    for d in extra_dirs:
        if d.is_dir():
            for p in sorted(d.iterdir()):
                if p.is_file() and p.suffix in (".py", ".md", ".json"):
                    paths.append(p)
    extra_files = [
        V4_OUT / "frozen_input_hashes.json",
        V4_OUT / "manifest_sha256.json",
        V4_OUT / "m1_blind_summary.json",
        V4_OUT / "m2_pzt_redlines_summary.json",
        V4_OUT / "m3_optiland_schemeB_summary.json",
        ROOT / "wiki/04_Experiments/Sparse_Wavelength_L3Precheck_BlindAndOptiland_20261214_v4.md",
        V5_OUT / "manifest_sha256.json",
        V5_OUT / "frozen_input_hashes.json",
        ROOT / "wiki/04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md",
        VIS400_OUT / "manifest_sha256.json",
        VIS400_OUT / "frozen_input_hashes.json",
        ROOT / "wiki/04_Experiments/Sparse_Wavelength_Vis400_600_K8_20261216_v1.md",
        ROOT / "wiki/03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118.md",
    ]
    for p in extra_files:
        if p.is_file():
            paths.append(p)

    seen: set[Path] = set()
    unique: list[Path] = []
    for p in paths:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            unique.append(p)
    return unique


def snapshot_frozen_inputs_all(out_path: Path | None = None) -> dict[str, str]:
    validate_contract()
    digests = {p.relative_to(ROOT).as_posix(): file_sha256(p) for p in frozen_input_paths_all()}
    if out_path is not None:
        atomic_json(out_path, digests)
    return digests


def verify_frozen_inputs_all(snapshot_path: Path) -> tuple[bool, int]:
    expected = json.loads(snapshot_path.read_text(encoding="utf-8"))
    actual = snapshot_frozen_inputs_all(None)
    if expected != actual:
        diffs = [k for k in set(expected) | set(actual) if expected.get(k) != actual.get(k)]
        raise RuntimeError(f"Frozen input SHA-256 mismatch on {len(diffs)} files: {diffs[:10]}")
    return True, len(actual)


def score_params_pmma(
    theta_est: np.ndarray,
    theta_ref: np.ndarray,
    gap_bounds_um: tuple[float, float] = (90.0, 110.0),
    dz_bounds_um: tuple[float, float] = (-10.0, 10.0),
    top_material: str = "PMMA",
) -> dict:
    """Score 8 parameters with strict (<0.5 nm films), four-film (<1.0 nm), and geom (<1 nm, <0.002 deg) gates."""
    est_raw = np.asarray(theta_est, dtype=float)
    ref_raw = np.asarray(theta_ref, dtype=float)
    est7 = est_raw[:7]
    ref7 = ref_raw[:7]

    err7 = (est7 - ref7) * UNIT_TO_REPORT_7P
    abs7 = np.abs(err7)
    on_bound_film = (np.abs(est7[3:7] - LOWER[3:]) <= BOUNDARY_TOL_NM) | (
        np.abs(est7[3:7] - UPPER[3:]) <= BOUNDARY_TOL_NM
    )
    gap_bound_hit = bool(
        (abs(float(est7[0]) - gap_bounds_um[0]) <= 1e-4)
        or (abs(float(est7[0]) - gap_bounds_um[1]) <= 1e-4)
    )
    fringe_skip = bool(abs7[0] > FRINGE_SKIP_NM)
    strict_pass = bool((not on_bound_film.any()) and (not fringe_skip) and np.all(abs7 < STRICT_LIMITS_7P))
    geom_pass = bool((not fringe_skip) and (abs7[0] < STRICT_LIMITS_7P[0]) and np.all(abs7[1:3] < STRICT_LIMITS_7P[1:3]))
    four_film_lt1 = bool((not on_bound_film.any()) and np.all(abs7[3:7] < 1.0))
    four_film_lt1_and_geom = bool(four_film_lt1 and geom_pass)
    legacy_pass = bool((not on_bound_film.any()) and (not fringe_skip) and np.all(abs7 < LEGACY_LIMITS_7P))

    cols7 = PARAM_COLS_7P_PMMA if top_material == "PMMA" else ("gap_nm", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm")
    signed_dict = dict(zip(cols7, err7.tolist()))
    abs_dict = dict(zip(cols7, abs7.tolist()))

    dz_bound_hit = False
    if len(est_raw) == 8 or len(ref_raw) == 8:
        est_dz = float(est_raw[7]) if len(est_raw) == 8 else 0.0
        ref_dz = float(ref_raw[7]) if len(ref_raw) == 8 else 0.0
        dz_err_nm = (est_dz - ref_dz) * 1000.0
        signed_dict["dz_arm_nm"] = dz_err_nm
        abs_dict["dz_arm_nm"] = abs(dz_err_nm)
        if len(est_raw) == 8:
            dz_bound_hit = bool(
                (abs(est_dz - dz_bounds_um[0]) <= 1e-4) or (abs(est_dz - dz_bounds_um[1]) <= 1e-4)
            )

    return {
        "signed_error": signed_dict,
        "abs_error": abs_dict,
        "max_film_abs_nm": float(np.max(abs7[3:7])),
        "boundary_hit": bool(on_bound_film.any()),
        "gap_bound_hit": gap_bound_hit,
        "dz_arm_bound_hit": dz_bound_hit,
        f"film_bound_{top_material}": bool(on_bound_film[0]),
        "film_bound_PSS": bool(on_bound_film[1]),
        "film_bound_SOC": bool(on_bound_film[2]),
        "film_bound_TiO2": bool(on_bound_film[3]),
        "fringe_skip": fringe_skip,
        "strict_pass": strict_pass,
        "geom_pass": geom_pass,
        "four_film_lt1": four_film_lt1,
        "four_film_lt1_and_geom": four_film_lt1_and_geom,
        "legacy_pass": legacy_pass,
    }


def simulate_acquisition_pmma(
    wave_nm: np.ndarray,
    theta_true: np.ndarray,
    geometry: dict,
    rad: ExtendedPort1Radiometry,
    *,
    top_material: str = "PMMA",
    detector_type: str = "uv_si_nir",
    t_total_s: float = 1.0,
    budget_mode: str = "equal_total_power",
    filter_bw_nm: float = 0.05,
    eta_mono: float = 1.0,
    power_mult: float = 1.0,
    pzt_mode: str = "per_channel_4step",
    common_step_nm: float = 75.0,
    common_n_steps: int = 8,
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
    spectrometer_mode: bool = False,
    spec_read_noise_e: float = 5.0,
    spec_full_well_e: float = 5.0e7,
    spec_n_frames_avg: int | None = None,
) -> dict:
    """
    First-principles M-step PZT physical acquisition simulator on the PMMA (or HSQ control) stack.
    Supports both sequential per-channel 4-step PD and simultaneous spectrometer common-step PZT.
    """
    rng = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, seed]))
    w_nom = np.asarray(wave_nm, dtype=float)
    wl_off = np.broadcast_to(np.asarray(wl_offset_nm, dtype=float), w_nom.shape)
    w_true = w_nom + wl_off
    n_k = len(w_nom)

    p_true = np.asarray(theta_true, dtype=float)
    p_true8 = np.append(p_true, 0.0) if p_true.shape[0] == 7 else p_true.copy()

    if pzt_mode == "per_channel_4step":
        n_m = 4
        opd_nom_nm = np.outer(w_nom / 4.0, np.arange(n_m, dtype=float))
        dt_step = t_total_s / (n_k * n_m)
    elif pzt_mode == "common_step":
        n_m = int(common_n_steps)
        opd_nom_nm = np.broadcast_to(float(common_step_nm) * np.arange(n_m, dtype=float), (n_k, n_m)).copy()
        dt_step = t_total_s / n_m
    else:
        raise ValueError(f"Unknown pzt_mode: {pzt_mode}")

    scale_e = dt_step / Q_E
    _, _, c_nom_w = rad.channel_powers_W(
        w_nom, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm, eta_mono=eta_mono, power_mult=power_mult
    )
    resp_nom = responsivity_a_per_w(w_nom, extended_si_ingas_qe(w_nom, detector_type))
    z_ref_nom_e = c_nom_w * resp_nom[None, :] * scale_e

    if np.all(wl_off == 0.0):
        pa_w, pb_w, c_true_w = rad.channel_powers_W(
            w_nom, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm, eta_mono=eta_mono, power_mult=power_mult
        )
        resp_true = resp_nom
    else:
        pa_w, pb_w, c_true_w = rad.channel_powers_W(
            w_true, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm, eta_mono=eta_mono, power_mult=power_mult
        )
        resp_true = responsivity_a_per_w(w_true, extended_si_ingas_qe(w_true, detector_type))
    z_ref_true_e = c_true_w * resp_true[None, :] * scale_e

    cm_nom = ComplexCavityModel8P_PMMA(w_nom, geometry, top_material=top_material)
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
        if pzt_mode == "common_step":
            jitter_m = rng.normal(0.0, pzt_jitter_nm, n_m)
            opd_true_nm = opd_true_nm * (1.0 + scale_sign * pzt_scale_err) + jitter_m[None, :]
        else:
            opd_true_nm = opd_true_nm * (1.0 + scale_sign * pzt_scale_err) + rng.normal(
                0.0, pzt_jitter_nm, opd_nom_nm.shape
            )

    if not zero_noise and pzt_hyst_rel != 0.0:
        u_m = np.arange(n_m, dtype=float) / max(n_m - 1, 1)
        opd_max_nm = opd_nom_nm[:, -1:]
        opd_true_nm = opd_true_nm + 4.0 * float(pzt_hyst_rel) * (u_m * (1.0 - u_m))[None, :] * opd_max_nm
    if not zero_noise and pzt_creep_nm != 0.0:
        m_idx = np.arange(n_m, dtype=float)
        opd_true_nm = opd_true_nm + (float(pzt_creep_nm) * np.log1p(m_idx))[None, :]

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

    if use_spectral_integral:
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

            cm_q = ComplexCavityModel8P_PMMA(lam, geometry, centers_nm=centers_nm, top_material=top_material)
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
        rc_clean = cm_nom.evaluate_complex(p_true8, linewidth_fwhm_nm=dl_arr, lineshape=lineshape)
        dc_clean = cm_nom.evaluate_dc(p_true8[:7])
        phi_true = 2.0 * np.pi * opd_true_nm / w_true[:, None]
        z_true_e = z_ref_true_e * (rc_clean / loss[None, :]) * speckle_factor
        dc_mean_e = (pa_w * dc_clean * (np.abs(speckle_factor) ** 2) + pb_eff) * resp_true[None, :] * scale_e
        frames_e = dc_mean_e[:, :, None] + (z_true_e[:, :, None] * np.exp(-1j * phi_true[None, :, :])).real

    if not zero_noise and lamp_fluct_rms > 0.0:
        if pzt_mode == "common_step":
            gray_m = rng.normal(0.0, lamp_fluct_rms, (1, n_m))
            color_m = rng.normal(0.0, MONITOR["color_rms_to_gray_rms"] * lamp_fluct_rms, (1, n_m))
            gray = np.broadcast_to(gray_m, (n_k, n_m)).copy()
            color = np.broadcast_to(color_m, (n_k, n_m)).copy()
        else:
            gray = rng.normal(0.0, lamp_fluct_rms, (n_k, n_m))
            color = rng.normal(0.0, MONITOR["color_rms_to_gray_rms"] * lamp_fluct_rms, (n_k, n_m))
        color_w = ((w_true - 400.0) / 200.0)[:, None]
        frames_e = frames_e * np.maximum(1.0 + gray[None, :, :] + color[None, :, :] * color_w[None, :, :], 0.05)

    sat_count = 0
    if spectrometer_mode:
        dark_e = 2.0 * dt_step  # 2 e-/px/s cooled CCD/CMOS dark current
        peak_e_obs = float(np.max(frames_e)) + dark_e
        n_sub = (
            max(1, int(np.ceil(peak_e_obs / (0.8 * float(spec_full_well_e)))))
            if spec_n_frames_avg is None
            else int(spec_n_frames_avg)
        )
        read_var_e2 = float(n_sub) * (float(spec_read_noise_e) ** 2)
        total_full_well = float(n_sub) * float(spec_full_well_e)
        lsb_sub = float(spec_full_well_e) / (2 ** 16)
        lsb = lsb_sub
        quant_var_e2 = float(n_sub) * (lsb_sub ** 2) / 12.0
        circuit = {
            "mode": "spectrometer_array",
            "dt_step_s": dt_step,
            "n_subframes": n_sub,
            "rf_ohm": 0.0,
            "sigma_tia_e": float(np.sqrt(read_var_e2)),
            "sigma_adc_quant_e": float(np.sqrt(quant_var_e2)),
            "e_well": total_full_well,
            "peak_e": float(np.max(frames_e)),
            "saturated": bool(np.max(frames_e) > total_full_well),
        }
        if circuit["saturated"]:
            raise RuntimeError(f"Spectrometer pixel saturated: {circuit}")
        if not zero_noise and enable_shot_read_noise:
            mean_e = np.maximum(frames_e, 0.0) + dark_e
            analog = rng.poisson(mean_e) + rng.normal(0.0, circuit["sigma_tia_e"], frames_e.shape)
            sat_count = int(np.count_nonzero(analog >= total_full_well))
            frames_e = np.clip(np.rint(analog / lsb_sub), 0, n_sub * (2 ** 16 - 1)) * lsb_sub - dark_e
    else:
        i_peak_A = float(np.max(frames_e) / scale_e * 1.15)
        circuit = detector_circuit_params("step", dt_step, 1.0, 24, max(i_peak_A, 1e-12))
        if circuit["saturated"]:
            raise RuntimeError(f"Detector saturated: {circuit}")
        dark_e = 10e-12 * scale_e
        lsb = circuit["e_well"] / (2 ** 24)
        quant_var_e2 = (lsb ** 2) / 12.0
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
    var_step_e2 = dc_est_e + dark_e + circuit["sigma_tia_e"] ** 2 + quant_var_e2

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
        "opd_true_nm": opd_true_nm,
        "rc_true_clean_8p": cm_nom.evaluate_complex(p_true8, linewidth_fwhm_nm=dl_arr, lineshape=lineshape),
    }


def _eval_axis_pair_sweep(
    model: ComplexCavityModel8P_PMMA,
    paths: list[np.ndarray],
    gap_um: float,
    dz_um: float,
    betas_deg: np.ndarray,
    centers_axis_nm: np.ndarray,
    dl_arr: np.ndarray,
    lineshape_model: str,
) -> np.ndarray:
    slopes = np.tan(np.deg2rad(betas_deg))
    local = 1000.0 * gap_um + slopes[:, None] * centers_axis_nm[None, :]
    rad = model.radius_nm * np.abs(slopes)
    ref_phase = np.exp(-1j * (1000.0 * dz_um) * model.q_ref)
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
        z = j * model.q[None, :] * rad[:, None]
        avg = np.ones_like(z)
        np.divide(2.0 * j1(z), z, out=avg, where=np.abs(z) > 1e-14)
        term = paths[j][None, None, :] * avg[:, None, :] * phase_j * ref_phase[None, None, :]
        if has_lw:
            opd_j = j * opd_unit - 2000.0 * dz_um
            term = term * coherence_envelope(lineshape_model, dl_arr, model.wave[None, None, :], opd_j)
        rc += term
        phase_j *= phase
    return rc


def _roi0_and_tilt_scan_seeds_pmma(
    model: ComplexCavityModel8P_PMMA,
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


def solve_blind_sparse_8p_pmma(
    wave_nm: np.ndarray,
    r_hat: np.ndarray,
    sigma_r: np.ndarray,
    geometry: dict,
    *,
    top_material: str = "PMMA",
    gap_bounds_um: tuple[float, float] = (90.0, 110.0),
    dz_bounds_um: tuple[float, float] = (-10.0, 10.0),
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    lineshape_model: str = "Gaussian",
    film_prior_unbiased_nm: np.ndarray | None = None,
    film_prior_sigma_nm: float = 0.5,
    run_a00: bool = True,
    run_a01: bool = True,
    run_a11: bool = True,
) -> dict:
    """Strictly blind 8P tilt-invariant ROI-0 solver using ComplexCavityModel8P_PMMA."""
    t0 = time.perf_counter()
    lower = LOWER_8P.copy()
    upper = UPPER_8P.copy()
    lower[0], upper[0] = gap_bounds_um
    lower[7], upper[7] = dz_bounds_um
    lo_s = lower / SCALE_8P
    hi_s = upper / SCALE_8P
    bounds = (lo_s, hi_s)

    model = ComplexCavityModel8P_PMMA(wave_nm, geometry, top_material=top_material)
    inv_sig_stat = 1.0 / np.maximum(sigma_r, 1e-12)
    w_norm = inv_sig_stat / np.median(inv_sig_stat)
    inv_sig_floor = 1.0 / np.hypot(sigma_r, 0.01)
    dl_arr = np.asarray(linewidth_fwhm_nm, dtype=float)

    def resid_wls(x_s: np.ndarray) -> np.ndarray:
        diff = (
            model.evaluate_complex(x_s * SCALE_8P, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model) - r_hat
        ) * w_norm
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def energy_wls(x_s: np.ndarray) -> float:
        r = resid_wls(x_s)
        return float(np.mean(r * r))

    films_lhs = qmc.scale(qmc.LatinHypercube(d=4, seed=DE_SEED).random(48), lower[3:7], upper[3:7])
    profile_scored = _roi0_and_tilt_scan_seeds_pmma(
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

    def _select_best(runs: list[dict], metric_key: str) -> tuple[dict, bool]:
        conv = [r for r in runs if r["success"]]
        if conv:
            return min(conv, key=lambda r: r[metric_key]), False
        return min(runs, key=lambda r: r[metric_key]), True

    best_wls, wls_fb = _select_best(wls_runs, "rmse")
    wls_sorted = sorted(wls_runs, key=lambda row: row["rmse"])

    out: dict = {}
    if run_a00:
        out.update({
            "theta_A00": best_wls["parameters"],
            "A00_residual": best_wls["rmse"],
            "A00_success": best_wls["success"],
            "A00_status": best_wls["status"],
            "A00_used_fallback": wls_fb,
        })

    def _run_ls(resid_fn, starts: list[np.ndarray], key_prefix: str) -> None:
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
        best_r, fb_r = _select_best(runs, "chi2")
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
        _run_ls(resid_a01, starts_a01, "A01")

    if run_a11 and film_prior_unbiased_nm is not None:
        prior_u = np.asarray(film_prior_unbiased_nm, dtype=float)
        p_clip = np.clip(prior_u, lower[3:7] + 0.01, upper[3:7] - 0.01)
        starts_a11 = [np.asarray(r["parameters"]) / SCALE_8P for r in wls_sorted[:3]]
        x_wp = np.asarray(best_wls["parameters"], dtype=float)
        x_wp[3:7] = p_clip
        starts_a11.append(x_wp / SCALE_8P)
        p_scan = _roi0_and_tilt_scan_seeds_pmma(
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
            starts_a11.append(xs)

        def resid_a11(x_s: np.ndarray) -> np.ndarray:
            p = x_s * SCALE_8P
            diff = (model.evaluate_complex(p, linewidth_fwhm_nm=dl_arr, lineshape=lineshape_model) - r_hat) * inv_sig_floor
            prior_res = (p[3:7] - prior_u) / film_prior_sigma_nm
            return np.concatenate([diff.real.ravel(), diff.imag.ravel(), prior_res])

        _run_ls(resid_a11, starts_a11, "A11")

    out["seconds"] = time.perf_counter() - t0
    return out


def compute_jacobians_8p_pmma(
    model: ComplexCavityModel8P_PMMA,
    theta_8: np.ndarray,
    *,
    linewidth_fwhm_nm: float = 0.05,
    step: float = 1e-4,
) -> dict:
    """Compute scaled and physical 8P Jacobians with step-halving L2 self-check."""
    x0 = np.asarray(theta_8, dtype=float) / SCALE_8P
    n_w = len(model.wave)
    n_p = len(x0)

    def eval_vec(x_scaled: np.ndarray) -> np.ndarray:
        rc = model.evaluate_complex(x_scaled * SCALE_8P, linewidth_fwhm_nm=linewidth_fwhm_nm)
        return np.concatenate([rc.real.T, rc.imag.T], axis=1)

    def build_j(h: float) -> np.ndarray:
        j_all = np.empty((n_w, 10, n_p), dtype=float)
        for p in range(n_p):
            d = np.zeros(n_p)
            d[p] = h
            j_all[:, :, p] = (eval_vec(x0 + d) - eval_vec(x0 - d)) / (2.0 * h)
        return j_all

    j_scaled = build_j(step)
    j_half = build_j(0.5 * step)
    flat_s = j_scaled.reshape(-1, n_p)
    flat_h = j_half.reshape(-1, n_p)
    max_rel_diff = float(np.max(np.linalg.norm(flat_s - flat_h, axis=0) / np.linalg.norm(flat_s, axis=0)))
    if max_rel_diff >= 1e-6:
        raise AssertionError(f"PMMA 8P Jacobian step-halving failed: {max_rel_diff}")
    phys_per_scaled = SCALE_8P * UNIT_TO_REPORT_8P
    svals = np.linalg.svd(flat_s, compute_uv=False)
    return {
        "j_scaled": j_scaled,
        "j_phys": j_scaled / phys_per_scaled[None, None, :],
        "cond_scaled": float(svals[0] / svals[-1]),
        "max_rel_diff": max_rel_diff,
    }


def self_check_pmma_baseline() -> dict:
    """L2 sanity check: Sultanova n_PMMA, HSQ equivalence, Jacobian step-halving, and PMMA vs HSQ CRLB."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frozen_digests = snapshot_frozen_inputs_all(OUT_DIR / "frozen_input_hashes.json")
    bundle = load_frozen_bundle()
    geom = bundle["geometry"]
    rad = ExtendedPort1Radiometry("Diel_5050")

    # 1) HSQ mode must exactly match original ComplexCavityModel8P
    cm_orig = ComplexCavityModel8P(OPT250_K10, geom)
    cm_hsq = ComplexCavityModel8P_PMMA(OPT250_K10, geom, top_material="HSQ")
    rc_orig = cm_orig.evaluate_complex(THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)
    rc_hsq = cm_hsq.evaluate_complex(THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)
    hsq_diff = float(np.max(np.abs(rc_orig - rc_hsq)))
    assert hsq_diff < 1e-14

    # 2) PMMA Sultanova refractive index spot checks + Jacobian step-halving
    n_pmma_spots = {
        str(int(wl)): float(pmma_sultanova_index(np.array([wl]))[0].real)
        for wl in (250.0, 289.0, 400.0, 589.0, 1050.0, 1550.0)
    }
    cm_pmma = ComplexCavityModel8P_PMMA(OPT250_K10, geom, top_material="PMMA")
    jac_pmma = compute_jacobians_8p_pmma(cm_pmma, THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)
    jac_hsq = compute_jacobians_8p_pmma(cm_hsq, THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05)

    # 3) Compare 1-sigma CRLB (equal_total_power 1s) PMMA vs HSQ
    def _crlb_1s(cm_obj, jac_obj):
        dt = 1.0 / (len(OPT250_K10) * 4)
        pa, pb, c_w = rad.channel_powers_W(OPT250_K10, budget_mode="equal_total_power", eta_mono=1.0)
        resp = responsivity_a_per_w(OPT250_K10, uv_si_qe(OPT250_K10))
        i_dc = resp[None, :] * (pa * cm_obj.evaluate_dc(THETA_NOMINAL_PMMA_7P) + pb)
        i_ac = resp[None, :] * np.abs(c_w * cm_obj.evaluate_complex(THETA_NOMINAL_PMMA_8P, linewidth_fwhm_nm=0.05))
        cir = detector_circuit_params("step", dt, 1.0, 24, float(1.15 * np.max(i_dc + i_ac)))
        var_e = np.maximum(i_dc * dt / Q_E, 0.0) + 10e-12 * dt / Q_E + cir["sigma_tia_e"] ** 2 + cir["sigma_adc_quant_e"] ** 2
        z_ref = np.abs(c_w) * resp[None, :] * dt / Q_E
        var_r = (0.5 * var_e) / np.maximum(z_ref ** 2, 1e-30)
        var_obs = np.concatenate([var_r.T, var_r.T], axis=1)
        f8 = np.einsum("wmp,wm,wmq->pq", jac_obj["j_phys"], 1.0 / var_obs, jac_obj["j_phys"], optimize=True)
        crlb8 = np.sqrt(np.diag(np.linalg.inv(f8)))
        return dict(zip(PARAM_COLS_8P_PMMA, crlb8.tolist()))

    summary = {
        "frozen_input_count": len(frozen_digests),
        "hsq_equivalence_max_diff": hsq_diff,
        "pmma_sultanova_n_spots": n_pmma_spots,
        "opt250_pmma_cond_scaled": jac_pmma["cond_scaled"],
        "opt250_hsq_cond_scaled": jac_hsq["cond_scaled"],
        "opt250_pmma_jac_step_halving": jac_pmma["max_rel_diff"],
        "opt250_hsq_jac_step_halving": jac_hsq["max_rel_diff"],
        "opt250_pmma_crlb_1s_equal": _crlb_1s(cm_pmma, jac_pmma),
        "opt250_hsq_crlb_1s_equal": _crlb_1s(cm_hsq, jac_hsq),
    }
    atomic_json(OUT_DIR / "baseline_pmma_self_check.json", summary)
    return summary


if __name__ == "__main__":
    res = self_check_pmma_baseline()
    print(json.dumps(res, indent=2))
