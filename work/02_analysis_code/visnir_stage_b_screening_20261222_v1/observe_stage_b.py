"""Process 2 (Patch P2): Independent Observer subprocess for Tier-0 pre-check and Stage B M1-M6.

Uses independent OBS_MASTER_SEED spawning the exact 15 named RNG substreams frozen in protocol.
Verifies truth_commitment_pre_obs.json BEFORE generating any observations.
Writes strictly 6-field whitelist NPZs (NO opd_true_nm, NO truth fields) + public diagnostic JSONs
+ observation_seal[_tier0].json binding the pre-observation truth commitment.

Supports `--batch tier0|stageb`, `--shard i/N`, and `--seal`.
"""
from __future__ import annotations

import csv
import sys
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from scipy.interpolate import CubicSpline

from build_inputs_and_protocol import (
    analytical_4b_lsf,
    analytical_5a_spectrum,
    analytical_coating,
    analytical_extinction_matrix,
    dichroic_path_transmission,
    smooth_lp_405_od5,
)
from common_unified import cb4, per_detector_circuit_unified
from stage1_bias_sweep import air_refractive_index_uv
from stage2_noise_generator import LEVELS
from stage_b_config import (
    DRIFT_PIVOT_NM,
    DRIFT_SCALE_EDGE_NM,
    GEOM,
    INPUTS_DIR,
    MAX_DEMOD_COND,
    NA_SAMPLE,
    NOMINAL,
    NPZ_WHITELIST_FIELDS,
    OBS_DIR,
    OUT,
    Q_E,
    ROI_AREA_M2,
    VAULT_DIR,
    WALL_TIME_S,
    WAVELENGTHS,
    atomic_json,
    design_matrix,
    file_sha256,
    opd_nominal,
    optical_model,
    pb,
    pre_registered_n24_ids,
    read_json,
    sha256_bytes,
    stable_json_bytes,
    utc_now_iso,
    verify_file_sha256,
)

OBS_MASTER_SEED = 2026122202

# 15 named independent RNG substreams (frozen order from protocol_stage_b_frozen.json)
SUBSTREAM_NAMES = (
    "process_specimen_geometry_and_films",
    "independent_prior_calibration_center",
    "B1b_film_nk",
    "E2_reflectance_loss",
    "B3_air_index",
    "D1_roi_alignment",
    "B2_vibration_and_drift",
    "RF_window_temperature",
    "wavelength_common_and_scale",
    "wavelength_channel_independent",
    "PZT_step_trajectory",
    "speckle_static_and_dynamic",
    "photon_shot_noise",
    "detector_readout_and_TIA_ADC",
    "solver_blind_initialization",  # reserved index, never used by solver
)
SUBSTREAM_ID = {name: i + 1 for i, name in enumerate(SUBSTREAM_NAMES)}

# Monitor hardware constants (inherited from sparse_wavelength_phase_shift_20261214_v4)
MONITOR_ADC_BITS = 24
MONITOR_DARK_A = 10e-12
MONITOR_POWER_A = 2.4e-6
MONITOR_GAIN_ERR = 0.005
MONITOR_COLOR_COEFF = 0.08
MONITOR_COLOR_TO_GRAY = 0.25


def _rng_substream(name: str, *tags: str) -> np.random.Generator:
    tag_ints = [int(sha256_bytes(t.encode("utf-8"))[:8], 16) for t in tags]
    ss = np.random.SeedSequence([OBS_MASTER_SEED, SUBSTREAM_ID[name], *tag_ints])
    return np.random.default_rng(ss)


def _trunc_norm(rng: np.random.Generator, sigma: float, bound: float, size=None):
    if bound <= 0.0 or sigma <= 0.0:
        return 0.0 if size is None else np.zeros(size, dtype=float)
    if size is None:
        while True:
            x = float(rng.normal(0.0, sigma))
            if abs(x) <= bound:
                return x
    out = np.empty(size, dtype=float)
    flat = out.ravel()
    for i in range(len(flat)):
        while True:
            x = float(rng.normal(0.0, sigma))
            if abs(x) <= bound:
                flat[i] = x
                break
    return out


def _simpson_grid(bounds: np.ndarray, step_core: float, step_wing: float, center: float, ref: int = 1):
    pieces = []
    weights = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        mid = 0.5 * (a + b)
        step = step_core if abs(mid - center) <= 1.05 else step_wing
        n = max(16, int(np.ceil((b - a) / step / 2.0)) * 2) * ref
        pts = np.linspace(float(a), float(b), n + 1)
        h = (pts[-1] - pts[0]) / (len(pts) - 1)
        wt = np.ones(len(pts), dtype=float)
        wt[1:-1:2] = 4.0
        wt[2:-1:2] = 2.0
        pieces.append(pts)
        weights.append(wt * (h / 3.0))
    return np.concatenate(pieces), np.concatenate(weights)


def _channel_spectral_grid(
    w_arr: np.ndarray,
    route: str,
    k: int,
    pert_cal: float,
    ref: int = 1,
    fast_mc: bool = False,
) -> tuple[np.ndarray, np.ndarray, float, float]:
    """Independent Simpson spectral quadrature over analytical 405nm/OD5 filter & source."""
    center = float(w_arr[k])
    span = 6.0 if route == "5a" else 0.95
    breaks = np.r_[
        center - span,
        center + span,
        405.0 + np.array([-5.0, -2.0, 0.0, 2.0, 5.0, 8.0]),
        pb.SI_W,
    ]
    if span > 1.0:
        breaks = np.r_[breaks, center + np.array([-1.0, -0.35, -0.04, 0.0, 0.04, 0.35, 1.0])]
    inside = breaks[(breaks > center - span) & (breaks < center + span)]
    pts = np.unique(np.r_[center - span, inside, center + span])

    # Core step resolves 0.018 nm RF window FSR (~15-30 pts/FSR); wing step resolves 0.018 nm FSR (~7-12 pts/FSR)
    step_core = 0.0012 if fast_mc else 0.0006
    step_wing = 0.0030 if fast_mc else 0.0012
    wl, quad = _simpson_grid(pts, step_core, step_wing, center, ref=ref)
    off = wl - center
    t_lp = smooth_lp_405_od5(wl)
    if route == "4b":
        prof = analytical_4b_lsf(off, pert=pert_cal) * t_lp
    else:
        prof = analytical_5a_spectrum(off, pert=pert_cal) * dichroic_path_transmission(w_arr, k, wl) * t_lp
    pwr = np.maximum(prof, 0.0) * quad
    mass = float(pwr.sum())
    density = pwr / mass
    det = pb.detector(wl, "II")[0]
    wt_det = density * det
    resp_eff = float(wt_det.sum())
    return wl, wt_det, mass, resp_eff


@lru_cache(maxsize=8)
def _load_hardware_inputs() -> dict:
    hw_4b = read_json(INPUTS_DIR / "hardware_4b_spectrometer.json")
    hw_5a = read_json(INPUTS_DIR / "hardware_5a_cw_frontends.json")
    sp_4d = read_json(INPUTS_DIR / "speckle_4d_kernels.json")
    src_rows = list(csv.DictReader((INPUTS_DIR / "sources_4b_radiance_table.csv").open("r", encoding="utf-8-sig")))
    w_src = np.array([float(r["wavelength_nm"]) for r in src_rows], dtype=float)
    sources = {
        "EQ99X_LDLS": np.array([float(r["EQ99X_LDLS_W_m2_sr_nm"]) for r in src_rows], dtype=float),
        "Xenon_Arc_75W": np.array([float(r["Xenon_Arc_75W_W_m2_sr_nm"]) for r in src_rows], dtype=float),
        "Halogen_QTH_3200K": np.array([float(r["Halogen_QTH_3200K_W_m2_sr_nm"]) for r in src_rows], dtype=float),
    }
    return {"hw_4b": hw_4b, "hw_5a": hw_5a, "speckle": sp_4d, "w_src": w_src, "sources": sources}


@lru_cache(maxsize=32)
def _build_4d_speckle_factor(route: str, frontend: str, design_key: str) -> np.ndarray:
    """Return square-root factor L such that L @ z ~ CN(0, C_unit) for (5, K, M) 4D speckle kernel."""
    hw = _load_hardware_inputs()
    w_arr = WAVELENGTHS[design_key]
    n_r = 5
    n_k = len(w_arr)
    n_m = 6 if route == "4b" else 4
    coords_um = np.asarray(GEOM["centers_nm"], dtype=float) / 1000.0
    roi_dist = np.linalg.norm(coords_um[:, None, :] - coords_um[None, :, :], axis=-1)

    if route == "4b":
        cfg = hw["speckle"]["4b_K10__broadband"]
        step_dt = WALL_TIME_S / n_m
        t_km = np.broadcast_to((np.arange(n_m) + 0.5) * step_dt, (n_k, n_m)).copy()
    else:
        cfg = hw["speckle"][f"5a_K8_margin__{frontend}"]
        slot_dt = WALL_TIME_S / n_k
        step_dt = slot_dt / n_m
        t_km = np.array(
            [[k * slot_dt + (m + 0.5) * step_dt for m in range(n_m)] for k in range(n_k)],
            dtype=float,
        )

    c_roi = np.exp(-roi_dist / cfg["roi_corr_um"])
    c_wl = np.exp(-0.5 * ((w_arr[:, None] - w_arr[None, :]) / cfg["wl_corr_nm"]) ** 2)
    m_idx = np.arange(n_m)
    c_frame = cfg["frame_rho"] ** np.abs(m_idx[:, None] - m_idx[None, :])
    alpha_s = cfg["static_fraction"]

    c_static = np.kron(np.kron(c_roi, c_wl), np.ones((n_m, n_m), dtype=float))
    t_flat = t_km.ravel()
    c_time_km = np.exp(-np.abs(t_flat[:, None] - t_flat[None, :]) / cfg["tau_c_s"])
    c_dyn = np.kron(c_roi, np.kron(c_wl, c_frame) * c_time_km)
    c_unit = 0.5 * ((alpha_s * c_static + (1.0 - alpha_s) * c_dyn) + (alpha_s * c_static + (1.0 - alpha_s) * c_dyn).T)
    eigvals, eigvecs = np.linalg.eigh(c_unit)
    if float(eigvals[0]) < -1e-12:
        raise RuntimeError(f"protocol_invalid_kernel: min_eig={eigvals[0]}")
    return eigvecs * np.sqrt(np.maximum(eigvals, 0.0))[None, :]


@lru_cache(maxsize=16)
def _nominal_resp_vector(design_key: str, route: str) -> np.ndarray:
    w_arr = WAVELENGTHS[design_key]
    return np.array(
        [_channel_spectral_grid(w_arr, route, k, pert_cal=0.0, ref=1, fast_mc=False)[3] for k in range(len(w_arr))],
        dtype=float,
    )


def _compute_channel_radiometry(
    route: str,
    design_key: str,
    *,
    track: str,
    source_4b: str = "EQ99X_LDLS",
    frontend_5a: str = "FS",
) -> dict:
    """Compute exact physical arm powers (pa_W, pb_W, cross_W), step exposure dt_s, and Track 1/2 metadata."""
    hw = _load_hardware_inputs()
    hw4 = hw["hw_4b"]
    hw5 = hw["hw_5a"]
    w = WAVELENGTHS[design_key]
    n_k = len(w)
    resp_nom = _nominal_resp_vector(design_key, route)

    # First always compute 4b reference powers (needed for Track 2 matching)
    def _4b_powers(w_use: np.ndarray, src_name: str):
        L_w = np.interp(w_use, hw["w_src"], hw["sources"][src_name])
        t_lp = smooth_lp_405_od5(w_use)
        e_spec = L_w * hw4["sample_solid_angle_sr"] * hw4["eta_illum_pre_filter"] * t_lp  # W/(m^2 nm)
        grating = 0.44 + 0.24 * np.exp(-0.5 * ((w_use - 560.0) / 190.0) ** 2)
        bw_eff = hw4["slit_fwhm_nm"] * np.sqrt(np.pi / (4.0 * np.log(2.0)))
        p_roi_ch_W = (
            e_spec
            * ROI_AREA_M2
            * bw_eff
            * hw4["return_optics_transmission"]
            * hw4["slit_coupling_transmission"]
            * grating
        )
        sp = hw4["arm_power_split"]
        pa = np.broadcast_to(p_roi_ch_W * sp["sample_arm_fraction_of_incident"], (5, len(w_use))).copy()
        pb_w = np.broadcast_to(p_roi_ch_W * sp["reference_arm_fraction_of_incident"], (5, len(w_use))).copy()
        cross = np.broadcast_to(
            2.0
            * np.sqrt(sp["sample_arm_fraction_of_incident"] * sp["reference_arm_fraction_of_incident"])
            * sp["visibility_overlap_factor"]
            * p_roi_ch_W,
            (5, len(w_use)),
        ).copy()
        prof = hw4["source_profiles"][src_name]
        return {
            "pa_W": pa,
            "pb_W": pb_w,
            "cross_W": cross,
            "dt_step_s": float(prof["t_exp_per_pzt_step_s"]),
            "n_subframes": int(prof["n_subframes_per_pzt_step"]),
            "sample_irradiance_W_m2": float(prof["sample_plane_irradiance_W_m2"]),
            "sample_exposure_J_m2": float(prof["sample_plane_exposure_J_m2"]),
        }

    if route == "4b":
        rad = _4b_powers(w, source_4b)
        cal_e = rad["cross_W"] * resp_nom[None, :] * (rad["dt_step_s"] / Q_E)
        rad["cal_e"] = cal_e
        rad["resp_nom"] = resp_nom
        rad["track1_rel_diff"] = (
            0.0
            if source_4b == "EQ99X_LDLS"
            else float(
                (rad["sample_irradiance_W_m2"] - hw4["source_profiles"]["EQ99X_LDLS"]["sample_plane_irradiance_W_m2"])
                / hw4["source_profiles"]["EQ99X_LDLS"]["sample_plane_irradiance_W_m2"]
            )
        )
        rad["track2_rel_diff"] = 0.0
        return rad

    # Route 5a
    fcfg = hw5["frontends"][frontend_5a]
    dt_step = float(fcfg["t_exp_per_step_s"])
    if design_key == "5a_K8_margin":
        inst_field_W = np.asarray(fcfg["actual_inst_sample_field_mW"], dtype=float) * 1e-3
    else:
        # same8 control: equal power per line matching Track 1 total irradiance
        avg_field_W = hw4["source_profiles"]["EQ99X_LDLS"]["sample_plane_irradiance_W_m2"] * hw5["kohler_field_area_m2"]
        slot_duty = 4.0 * dt_step / WALL_TIME_S
        inst_field_W = np.full(n_k, (avg_field_W / n_k) / slot_duty, dtype=float)

    roi_frac = ROI_AREA_M2 / hw5["kohler_field_area_m2"]
    p_roi_ch_W = inst_field_W * roi_frac * hw5["return_optics_transmission"]
    sp = hw5["arm_power_split"]
    pa = np.broadcast_to(p_roi_ch_W * sp["sample_arm_fraction_of_incident"], (5, n_k)).copy()
    pb_w = np.broadcast_to(p_roi_ch_W * sp["reference_arm_fraction_of_incident"], (5, n_k)).copy()
    cross = np.broadcast_to(
        2.0
        * np.sqrt(sp["sample_arm_fraction_of_incident"] * sp["reference_arm_fraction_of_incident"])
        * sp["visibility_overlap_factor"]
        * p_roi_ch_W,
        (5, n_k),
    ).copy()
    cal_e = cross * resp_nom[None, :] * (dt_step / Q_E)
    e_avg_5a = float(fcfg["time_avg_sample_irradiance_W_m2"])
    e_ref_4b = float(hw4["source_profiles"]["EQ99X_LDLS"]["sample_plane_irradiance_W_m2"])
    track1_rel = float((e_avg_5a - e_ref_4b) / e_ref_4b)
    track2_rel = 0.0

    if track == "track2_modulated_electrons":
        # Scale 5a optical attenuation so nominal modulated electrons match 4b exactly
        if design_key == "same8":
            ref_4b = _4b_powers(WAVELENGTHS["same8"], "EQ99X_LDLS")
            resp_4b = _nominal_resp_vector("same8", "4b")
            cal_4b = ref_4b["cross_W"] * resp_4b[None, :] * (ref_4b["dt_step_s"] / Q_E)
            # Per-channel match on same8 (<=0.5% tolerance)
            scale_k = cal_4b[0] / cal_e[0]
            pa = pa * scale_k[None, :]
            pb_w = pb_w * scale_k[None, :]
            cross = cross * scale_k[None, :]
            cal_e = cross * resp_nom[None, :] * (dt_step / Q_E)
            track2_rel = float(np.max(np.abs(cal_e - cal_4b) / cal_4b))
        else:
            ref_4b = _4b_powers(WAVELENGTHS["4b_K10"], "EQ99X_LDLS")
            resp_4b = _nominal_resp_vector("4b_K10", "4b")
            cal_4b = ref_4b["cross_W"] * resp_4b[None, :] * (ref_4b["dt_step_s"] / Q_E)
            # Match total modulated electrons per ROI sum_k N_mod_ik (<=1.0% tolerance)
            scale_tot = float(np.sum(cal_4b[0]) / np.sum(cal_e[0]))
            pa = pa * scale_tot
            pb_w = pb_w * scale_tot
            cross = cross * scale_tot
            cal_e = cross * resp_nom[None, :] * (dt_step / Q_E)
            track2_rel = float(abs(np.sum(cal_e[0]) - np.sum(cal_4b[0])) / np.sum(cal_4b[0]))

    return {
        "pa_W": pa,
        "pb_W": pb_w,
        "cross_W": cross,
        "dt_step_s": dt_step,
        "n_subframes": 1,
        "cal_e": cal_e,
        "resp_nom": resp_nom,
        "sample_irradiance_W_m2": e_avg_5a,
        "sample_exposure_J_m2": e_avg_5a * WALL_TIME_S,
        "track1_rel_diff": track1_rel,
        "track2_rel_diff": track2_rel,
        "switch_repeatability_rel_rms": float(fcfg["switch_repeatability_rel_rms"]),
    }


def _draw_wavelength_drift_nm(
    w_nom: np.ndarray,
    route: str,
    mode: str,
    tier_pm: float,
    env_tag: str,
) -> tuple[np.ndarray, dict]:
    """Generate frame- and channel-resolved wavelength drift delta_lambda_k(m, t) in nm."""
    n_k = len(w_nom)
    n_m = 6 if route == "4b" else 4
    if tier_pm <= 0.0:
        return np.zeros((n_k, n_m), dtype=float), {"max_abs_pm": 0.0}

    spec_nm = float(tier_pm) * 1e-3
    rng_cs = _rng_substream("wavelength_common_and_scale", env_tag)
    rng_ci = _rng_substream("wavelength_channel_independent", env_tag, f"K{n_k}")

    # Wall-time normalized trajectory tau in [-0.5, +0.5] across measurement
    if route == "4b":
        tau = np.broadcast_to((np.arange(n_m) + 0.5) / n_m - 0.5, (n_k, n_m)).copy()
    else:
        tau = np.array(
            [[(k * n_m + m + 0.5) / (n_k * n_m) - 0.5 for m in range(n_m)] for k in range(n_k)],
            dtype=float,
        )

    half_span = max(
        abs(DRIFT_SCALE_EDGE_NM[1] - DRIFT_PIVOT_NM),
        abs(DRIFT_SCALE_EDGE_NM[0] - DRIFT_PIVOT_NM),
    )
    b_max = spec_nm / half_span  # |b * (905 - 650)| = delta_spec

    a0 = _trunc_norm(rng_cs, 0.5 * spec_nm, spec_nm)
    a_slope = _trunc_norm(rng_cs, 0.12 * spec_nm, 0.25 * spec_nm)
    b0 = _trunc_norm(rng_cs, 0.5 * b_max, b_max)
    c0 = 0.0  # archived quadratic curvature = 0 in primary modes

    eps_raw = _trunc_norm(rng_ci, 0.5 * spec_nm, spec_nm, size=n_k)
    eps_k = eps_raw - float(np.mean(eps_raw))  # equal-weight 1/K centering
    eta_km = _trunc_norm(rng_ci, 0.10 * spec_nm, 0.25 * spec_nm, size=(n_k, n_m))

    dw_pivot = (w_nom - DRIFT_PIVOT_NM)[:, None]
    if mode == "additive_common":
        delta = np.clip(a0 + a_slope * tau, -spec_nm, spec_nm)
    elif mode == "axis_scale":
        delta = np.broadcast_to(b0 * dw_pivot, (n_k, n_m)).copy()
    elif mode == "channel_independent_zero_mean":
        delta = np.broadcast_to(eps_k[:, None], (n_k, n_m)).copy()
    elif mode == "joint":
        s3 = 1.0 / np.sqrt(3.0)
        delta = s3 * np.clip(a0 + a_slope * tau, -spec_nm, spec_nm) + s3 * (b0 * dw_pivot) + s3 * eps_k[:, None] + eta_km
    else:
        raise ValueError(f"Unknown drift mode: {mode}")

    return delta, {"max_abs_pm": float(np.max(np.abs(delta)) * 1e3)}


def simulate_observation(
    spec: dict,
    p_true: np.ndarray,
    *,
    tier_cfg: dict | None,
    ref_tier0: int = 1,
) -> tuple[dict, dict]:
    """Generate raw PZT frames and 6-field whitelist NPZ payload + public diagnostic dict."""
    route = spec["route"]
    design_key = spec["design_key"]
    w_nom = WAVELENGTHS[design_key]
    n_k = len(w_nom)
    opd_nom = opd_nominal(w_nom, route)
    n_m = opd_nom.shape[1]
    is_tier0 = spec["batch"] == "tier0"

    if is_tier0:
        pert_cal = float(spec["pert_cal"])
        # Use Track 1 nominal radiometry for Tier-0 (zero noise)
        rad = _compute_channel_radiometry(
            route, design_key, track="track1_irradiance_exposure", source_4b="EQ99X_LDLS", frontend_5a="FS"
        )
        pa_w, pb_w, cross_w, dt_step = rad["pa_W"], rad["pb_W"], rad["cross_W"], rad["dt_step_s"]
        cal_e = rad["cal_e"]
        exp_e = dt_step / Q_E
        mix = analytical_extinction_matrix(n_k, pert=pert_cal) if route == "5a" else np.eye(n_k)
        frames = np.zeros((5, n_k, n_m), dtype=float)
        for k in range(n_k):
            wl, wt_det, _mass, _resp = _channel_spectral_grid(
                w_nom, route, k, pert_cal=pert_cal, ref=ref_tier0, fast_mc=False
            )
            model = optical_model(wl)
            z = model.evaluate_complex(p_true[:7])
            dc = model.evaluate_dc(p_true)
            eta = analytical_coating(wl, pert=pert_cal)
            ph = 4.0 * np.pi * 3.0e6 * pb.glass_ii(wl) / wl
            pr = np.exp(1j * ph)
            zr = (eta / pr + (1.0 - np.abs(eta) ** 2) * z / (1.0 + eta * z * pr)) / 0.995
            dc = np.abs(zr) ** 2 + np.maximum(dc - np.abs(z) ** 2, 0.0)
            z_arm = zr * np.exp(-4j * np.pi * 1000.0 * p_true[-1] / wl)
            current = (pa_w[:, k] * (dc @ wt_det) + pb_w[:, k] * float(wt_det.sum()))[:, None]
            for j in np.flatnonzero(mix[:, k]):
                e_pzt = np.exp(-2j * np.pi * opd_nom[j, :, None] / wl[None, :])
                mod = (z_arm * wt_det[None, :]) @ e_pzt.T
                frames[:, j, :] += mix[j, k] * (current + cross_w[:, k, None] * mod.real) * exp_e
        r_hat = np.empty((5, n_k), dtype=np.complex128)
        dm = design_matrix(w_nom, opd_nom)
        conds = np.linalg.cond(dm)
        for j in range(n_k):
            pinv = np.linalg.pinv(dm[j])
            coeff = pinv @ (frames[:, j, :] / cal_e[:, j, None]).T
            r_hat[:, j] = coeff[1] + 1j * coeff[2]
        npz_payload = {
            "wave_nm": w_nom,
            "r_hat": r_hat,
            "sigma_r": np.ones((5, n_k), dtype=float),
            "frames_e": frames,
            "opd_nom_nm": opd_nom,
            "cross_cal_e": cal_e,
        }
        diag = {
            "batch": "tier0",
            "route": route,
            "design_key": design_key,
            "scenario": spec["scenario"],
            "demod_cond_max": float(np.max(conds)),
            "saturation_failure": False,
            "missing_channel": False,
            "track_mismatch": False,
            "psd_violation": False,
        }
        return npz_payload, diag

    # ==================== Stage B Full Physical Simulation ====================
    assert tier_cfg is not None
    sid = spec["specimen_id"]
    # Paired shared environmental tag per (specimen_id, env_group) so 4b and 5a share physical perturbations!
    env_tag = f"{spec['env_group']}__{sid}"
    obs_tag = spec["key"]

    rad = _compute_channel_radiometry(
        route,
        design_key,
        track=spec["track"],
        source_4b=spec.get("source_4b", "EQ99X_LDLS"),
        frontend_5a=spec.get("frontend_5a", "FS"),
    )
    pa_w, pb_w, cross_w = rad["pa_W"], rad["pb_W"], rad["cross_W"]
    dt_step = rad["dt_step_s"]
    cal_e = rad["cal_e"]
    exp_e = dt_step / Q_E

    # 1. Shared physical perturbations from named RNG substreams
    # NOTE: LEVELS tuples in stage2_noise_generator.py are 0-indexed:
    # index 0 = Tier1_typical, index 1 = Tier2_spec, index 2 = Tier3_stress (per protocol_stage_b_frozen.json).
    rng_b1b = _rng_substream("B1b_film_nk", env_tag)
    b1b_idx = int(tier_cfg["b1b_tier"]) - 1
    rk_val, ak_val = LEVELS["B1b"][b1b_idx]
    rel_dn = float(rng_b1b.choice((-1.0, 1.0)) * rk_val)
    rel_dk = 0.0
    abs_dk = float(ak_val)

    rng_e2 = _rng_substream("E2_reflectance_loss", env_tag)
    eps_r = float(LEVELS["E2"][int(tier_cfg["e2_tier"]) - 1]) * float(rng_e2.uniform(0.6, 1.0))

    rng_b3 = _rng_substream("B3_air_index", env_tag)
    b3_ppm = float(LEVELS["B3"][int(tier_cfg["b3_tier"]) - 1])
    ppm_cav = float(rng_b3.choice((-1.0, 1.0)) * b3_ppm)
    ppm_ref = ppm_cav if tier_cfg["b3_mode"] == "common_air" else float(rng_b3.choice((-1.0, 1.0)) * b3_ppm)

    rng_d1 = _rng_substream("D1_roi_alignment", env_tag)
    sh_um, sc_val, rot_deg = LEVELS["D1"][int(tier_cfg["d1_tier"]) - 1]
    sh = float(rng_d1.choice((-1.0, 1.0)) * sh_um)
    sc = float(rng_d1.choice((-1.0, 1.0)) * sc_val)
    ang = float(rng_d1.choice((-1.0, 1.0)) * rot_deg)
    th = np.deg2rad(ang)
    rot = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    centers_base = np.asarray(GEOM["centers_nm"], dtype=float)
    centers_nm = (1.0 + sc) * (centers_base @ rot.T) + np.array([sh * 1000.0, -0.5 * sh * 1000.0])

    rng_b2 = _rng_substream("B2_vibration_and_drift", env_tag)
    dl_b2, vl = LEVELS["B2a"][int(tier_cfg["b2_tier"]) - 1]
    db_b2, vb = LEVELS["B2b"][int(tier_cfg["b2_tier"]) - 1]
    theta_eff = np.asarray(p_true, dtype=float).copy()
    theta_eff[0] += float(rng_b2.choice((-1.0, 1.0)) * 0.5 * dl_b2) * 1e-3
    theta_eff[1] += float(rng_b2.choice((-1.0, 1.0)) * 0.5 * db_b2)
    theta_eff[2] += float(rng_b2.choice((-1.0, 1.0)) * 0.5 * db_b2)
    sig_slope = np.tan(np.deg2rad(vb))
    local_vib_sig = np.sqrt(vl ** 2 + (centers_nm[:, 0] * sig_slope) ** 2 + (centers_nm[:, 1] * sig_slope) ** 2)

    rng_rf = _rng_substream("RF_window_temperature", env_tag)
    delta_T_K = _trunc_norm(rng_rf, 0.5 * tier_cfg["rf_delta_T_K_max"], tier_cfg["rf_delta_T_K_max"])
    delta_d_rf_nm = _trunc_norm(rng_rf, 0.5 * tier_cfg["rf_delta_d_nm_max"], tier_cfg["rf_delta_d_nm_max"])
    # Bounded imperfect calibration residual drawn in [-1, +1] * sigma_cal
    pert_cal = _trunc_norm(rng_rf, 0.6 * tier_cfg["calibration_residual_sigma"], tier_cfg["calibration_residual_sigma"])

    # 2. Wavelength drift trajectory delta_lambda_k(m, t) in nm
    wl_mode = spec.get("wl_drift_mode", tier_cfg["wl_drift_mode"])
    wl_pm = float(spec.get("wl_drift_pm", tier_cfg["wl_drift_pm"]))
    delta_wl_km, _drift_meta = _draw_wavelength_drift_nm(w_nom, route, wl_mode, wl_pm, env_tag)

    # 3. PZT trajectory error (scale + jitter + quadratic hysteresis + logarithmic creep)
    rng_pzt = _rng_substream("PZT_step_trajectory", env_tag, route)
    opd_true = opd_nom.copy()
    scale_sign = float(rng_pzt.choice((-1.0, 1.0)))
    if route == "4b":
        jitter_m = rng_pzt.normal(0.0, tier_cfg["pzt_jitter_nm"], n_m)
        opd_true = opd_true * (1.0 + scale_sign * tier_cfg["pzt_scale_err"]) + jitter_m[None, :]
    else:
        opd_true = opd_true * (1.0 + scale_sign * tier_cfg["pzt_scale_err"]) + rng_pzt.normal(
            0.0, tier_cfg["pzt_jitter_nm"], opd_nom.shape
        )
    u_m = np.arange(n_m, dtype=float) / max(n_m - 1, 1)
    opd_true = opd_true + 4.0 * tier_cfg["pzt_hyst_rel"] * (u_m * (1.0 - u_m))[None, :] * opd_nom[:, -1:]
    opd_true = opd_true + (tier_cfg["pzt_creep_nm"] * np.log1p(np.arange(n_m, dtype=float)))[None, :]

    # 4. 4D correlated multiplicative speckle (strictly separated from shot/read noise)
    speckle_pct = float(spec.get("speckle_pct", tier_cfg["speckle_pct"]))
    if speckle_pct > 0.0:
        rng_sp = _rng_substream("speckle_static_and_dynamic", obs_tag)
        L_sp = _build_4d_speckle_factor(route, spec.get("frontend_5a", "FS"), design_key)
        z_sp = (rng_sp.normal(0.0, 1.0, L_sp.shape[1]) + 1j * rng_sp.normal(0.0, 1.0, L_sp.shape[1])) / np.sqrt(2.0)
        delta_s = ((speckle_pct / 100.0) * (L_sp @ z_sp)).reshape(5, n_k, n_m)
        sp_fac = 1.0 + delta_s
    else:
        sp_fac = np.ones((5, n_k, n_m), dtype=np.complex128)

    # 5. Forward physical spectral integration per channel
    mix = analytical_extinction_matrix(n_k, pert=pert_cal) if route == "5a" else np.eye(n_k)
    u_e = (np.minimum(w_nom, 600.0) - 400.0) / 200.0
    loss_k = 1.0 - eps_r * (0.6 * (1.0 - u_e) + 0.4 * u_e * u_e)
    pb_eff = pb_w * (loss_k[None, :] ** 2)

    frames = np.zeros((5, n_k, n_m), dtype=float)
    for k in range(n_k):
        d_mean_k = float(np.mean(delta_wl_km[k]))
        d_rem_m = delta_wl_km[k] - d_mean_k  # small intra-frame deviation (< 0.001 nm)
        wl0, wt_det, _mass, _resp = _channel_spectral_grid(
            w_nom, route, k, pert_cal=pert_cal, ref=1, fast_mc=True
        )
        wl_shift = wl0 + d_mean_k
        air0 = air_refractive_index_uv(wl_shift)
        n_air_cav = (air0 + ppm_cav * 1e-6) / air0
        n_air_ref = (air0 + ppm_ref * 1e-6) / air0

        model = optical_model(wl_shift, centers_nm=centers_nm)
        z = model.evaluate_complex(
            theta_eff[:7],
            n_air_ratio_cav=n_air_cav,
            rel_dn=rel_dn,
            rel_dk=rel_dk,
            abs_dk=abs_dk,
            linewidth_fwhm_nm=0.0,
        )
        dc = model.evaluate_dc(
            theta_eff[:7],
            n_air_ratio_cav=n_air_cav,
            rel_dn=rel_dn,
            rel_dk=rel_dk,
            abs_dk=abs_dk,
        )
        vib_fac = np.exp(-0.5 * (model.q[None, :] * local_vib_sig[:, None]) ** 2)
        z = z * vib_fac

        # RF window with thermal & thickness perturbations + perturbed AR coating
        n_rf = pb.glass_ii(wl_shift) + pb.glass_ii_dn_dt(wl_shift) * delta_T_K
        d_rf = 3.0e6 * (1.0 + 0.55e-6 * delta_T_K) + delta_d_rf_nm
        ph = 4.0 * np.pi * n_rf * d_rf / wl_shift
        eta = analytical_coating(wl_shift, pert=pert_cal)
        pr = np.exp(1j * ph)
        zr = (eta / pr + (1.0 - np.abs(eta) ** 2) * z / (1.0 + eta * z * pr)) / 0.995
        dc_tot = np.abs(zr) ** 2 + np.maximum(dc - np.abs(z) ** 2, 0.0)

        # Effective sample arm reflection with E2 reflectance dispersion loss
        z_cal = (zr / loss_k[k]) * np.exp(-4j * np.pi * n_air_ref * (1000.0 * theta_eff[-1]) / wl_shift)
        dc_spec = dc_tot @ wt_det  # (5,)
        wt_sum = float(wt_det.sum())
        # Group-OPD first-order phase shift for tiny intra-frame residual d_rem_m (exact to <1e-10 for <1 pm)
        opd_cav_eff = 2000.0 * theta_eff[0]
        for j in np.flatnonzero(mix[:, k]):
            for m in range(n_m):
                # Exact per-frame wavelength shift including intra-frame residual d_rem_m[m]
                wl_jm = wl_shift + (d_rem_m[m] if j == k else 0.0)
                intra_phase = np.exp(-2j * np.pi * opd_cav_eff * (d_rem_m[m] if j == k else 0.0) / (wl_shift ** 2))
                e_pzt = np.exp(-2j * np.pi * opd_true[j, m] / wl_jm)
                mod_jm = ((z_cal * intra_phase) * wt_det[None, :]) @ e_pzt
                # Multiplicative 4D speckle on field & intensity
                sf = sp_fac[:, j, m]
                dc_m = (pa_w[:, k] * dc_spec * (np.abs(sf) ** 2) + pb_eff[:, k] * wt_sum)
                ac_m = cross_w[:, k] * (mod_jm * sf).real
                frames[:, j, m] += mix[j, k] * (dc_m + ac_m) * exp_e

    # 6. Lamp/laser fluctuation, switch repeatability (F3), and monitor normalization
    rng_shot = _rng_substream("photon_shot_noise", obs_tag)
    rng_det = _rng_substream("detector_readout_and_TIA_ADC", obs_tag)

    lamp_rms = float(tier_cfg["lamp_fluct_rms"])
    if route == "4b":
        gray_m = rng_det.normal(0.0, lamp_rms, n_m)
        gray = np.broadcast_to(gray_m[None, :], (n_k, n_m)).copy()
        color_m = rng_det.normal(0.0, MONITOR_COLOR_TO_GRAY * lamp_rms, n_m)
        color = np.broadcast_to(color_m[None, :], (n_k, n_m)).copy()
    else:
        gray = rng_det.normal(0.0, lamp_rms, (n_k, n_m))
        color = rng_det.normal(0.0, MONITOR_COLOR_TO_GRAY * lamp_rms, (n_k, n_m))
    color_w = ((np.minimum(w_nom, 600.0) - 400.0) / 200.0)[:, None]
    fluct = np.maximum(1.0 + gray + color * color_w, 0.05)

    # Optical switch repeatability for F3 (per-channel random insertion loss +/-0.46% rms)
    sw_rep = float(rad.get("switch_repeatability_rel_rms", 0.0))
    if sw_rep > 0.0:
        sw_gain_k = np.maximum(1.0 + rng_det.normal(0.0, sw_rep, n_k), 0.5)
        fluct = fluct * sw_gain_k[:, None]
    else:
        sw_gain_k = np.ones(n_k, dtype=float)

    frames = frames * fluct[None, :, :]

    # 7. Detector shot + dark + read/TIA + ADC noise & saturation check
    sat_count = 0
    if route == "4b":
        hw4 = _load_hardware_inputs()["hw_4b"]
        n_sub = int(rad["n_subframes"])
        n_pix = int(hw4["effective_binned_pixels_per_roi_ch"])
        fwc_step = float(hw4["frame_binned_full_well_e"]) * n_sub
        dark_e = n_pix * float(hw4["dark_current_e_per_pixel_s"]) * dt_step
        sigma_read_e = float(np.sqrt(n_sub * n_pix) * float(hw4["read_noise_e_rms_per_pixel"]))
        gain_e = float(hw4["conversion_gain_e_per_adu"])
        max_adc_e = n_sub * n_pix * (2 ** int(hw4["adc_bits"]) - 1) * gain_e
        well_limit = min(fwc_step, max_adc_e)

        mean_e = np.maximum(frames, 0.0) + dark_e
        analog = rng_shot.poisson(mean_e) + rng_det.normal(0.0, sigma_read_e, frames.shape)
        sat_count = int(np.count_nonzero(analog >= well_limit))
        frames_meas = np.clip(np.rint(analog / gain_e), 0, well_limit / gain_e) * gain_e - dark_e
        var_frames_e2 = np.maximum(frames_meas, 0.0) + dark_e + sigma_read_e ** 2 + n_sub * (gain_e ** 2) / 12.0
        read_var_frac = float(
            np.mean((sigma_read_e ** 2 + dark_e + n_sub * (gain_e ** 2) / 12.0) / np.maximum(var_frames_e2, 1.0))
        )
        fwc_util = float(np.max(analog) / well_limit)
    else:
        circuit = per_detector_circuit_unified(np.maximum(frames, 1.0), w_nom, dt_step, "II", broad=True)
        dark_a = pb.detector(w_nom, "II")[1]
        dark_e = dark_a[None, :, None] * exp_e
        e_well = circuit["e_well"][None, :, None]
        lsb = e_well / (2 ** 24)
        sigma_tia_e = circuit["sigma_tia_e"][None, :, None]

        mean_e = np.maximum(frames, 0.0) + dark_e
        analog = rng_shot.poisson(mean_e) + rng_det.normal(0.0, sigma_tia_e, frames.shape)
        sat_count = int(np.count_nonzero(analog >= e_well) + np.count_nonzero(circuit["saturated"]))
        frames_meas = np.clip(np.rint(analog / lsb), 0, 2 ** 24 - 1) * lsb - dark_e
        var_frames_e2 = np.maximum(frames_meas, 0.0) + dark_e + sigma_tia_e ** 2 + (lsb ** 2) / 12.0
        read_var_frac = float(
            np.mean((sigma_tia_e ** 2 + dark_e + (lsb ** 2) / 12.0) / np.maximum(var_frames_e2, 1.0))
        )
        fwc_util = float(np.max(analog / e_well))

    # 8. Reference power monitor normalization (tracks lamp gray + switch gain up to gain/color error)
    mon_circuit = cb4.detector_circuit_params(
        "step", dt_step, 1.0, MONITOR_ADC_BITS, MONITOR_POWER_A * 1.25, i_dark_A=MONITOR_DARK_A
    )
    mon_dark_e = MONITOR_DARK_A * exp_e
    mon_lsb = mon_circuit["e_well"] / (2 ** MONITOR_ADC_BITS)
    # Monitor sees lamp gray + attenuated color + switch gain (pre-interferometer tap)
    mon_sig = (1.0 + gray + MONITOR_COLOR_COEFF * color) * sw_gain_k[:, None]
    mon_mean = np.maximum(MONITOR_POWER_A * exp_e * mon_sig, 0.0) + mon_dark_e
    mon_analog = rng_shot.poisson(mon_mean) + rng_det.normal(0.0, mon_circuit["sigma_tia_e"], mon_mean.shape)
    mon_meas = (np.clip(np.rint(mon_analog / mon_lsb), 0, 2 ** MONITOR_ADC_BITS - 1) * mon_lsb - mon_dark_e) / (
        MONITOR_POWER_A * exp_e
    )
    mon_est = np.maximum(1.0 + (mon_meas - 1.0) * (1.0 + MONITOR_GAIN_ERR), 0.1)
    frames_norm = frames_meas / mon_est[None, :, :]
    var_norm_e2 = var_frames_e2 / (mon_est[None, :, :] ** 2)

    # 9. Exact GLS demodulation & 2x2 real/imag covariance propagation Sigma_ik
    dm = design_matrix(w_nom, opd_nom)
    conds = np.linalg.cond(dm)
    r_hat = np.empty((5, n_k), dtype=np.complex128)
    sigma_r = np.empty((5, n_k), dtype=float)
    tr_sigma = np.empty((5, n_k), dtype=float)
    tr_inv_sigma = np.empty((5, n_k), dtype=float)
    for k in range(n_k):
        pinv = np.linalg.pinv(dm[k])  # (3, n_m)
        coeff = pinv @ (frames_norm[:, k, :] / cal_e[:, k, None]).T
        r_hat[:, k] = coeff[1] + 1j * coeff[2]
        p_ac = pinv[1:3, :]  # (2, n_m)
        for i in range(5):
            cov = (p_ac * var_norm_e2[i, k, None, :]) @ p_ac.T / (cal_e[i, k] ** 2)
            tr_s = float(np.trace(cov))
            tr_sigma[i, k] = tr_s
            sigma_r[i, k] = float(np.sqrt(max(0.5 * tr_s, 1e-30)))
            tr_inv_sigma[i, k] = float(np.trace(np.linalg.inv(cov)))

    # Track mismatch audit (strictly logged, NEVER excludes specimen from denominator!)
    if spec["track"] == "track1_irradiance_exposure":
        track_mismatch = bool(abs(rad["track1_rel_diff"]) > 0.01)
    elif spec["track"] == "track2_modulated_electrons":
        tol_t2 = 0.005 if design_key == "same8" else 0.01
        track_mismatch = bool(abs(rad["track2_rel_diff"]) > tol_t2)
    else:
        # Native source comparison (M6: Xenon/Halogen intentionally have lower native irradiance!)
        track_mismatch = False

    missing_ch = bool(not np.all(np.isfinite(r_hat)) or not np.all(np.isfinite(sigma_r)))

    npz_payload = {
        "wave_nm": w_nom,
        "r_hat": r_hat,
        "sigma_r": sigma_r,
        "frames_e": frames_norm,
        "opd_nom_nm": opd_nom,
        "cross_cal_e": cal_e,
    }
    assert set(npz_payload.keys()) == NPZ_WHITELIST_FIELDS
    diag = {
        "batch": "stageb",
        "module": spec["module"],
        "route": route,
        "design_key": design_key,
        "track": spec["track"],
        "source_4b": spec.get("source_4b", ""),
        "frontend_5a": spec.get("frontend_5a", ""),
        "wl_drift_mode": wl_mode,
        "wl_drift_pm": wl_pm,
        "speckle_pct": speckle_pct,
        "demod_cond_max": float(np.max(conds)),
        "demod_ill_conditioned": bool(np.max(conds) > MAX_DEMOD_COND),
        "saturation_count": sat_count,
        "saturation_failure": bool(sat_count > 0),
        "missing_channel": missing_ch,
        "track_mismatch": track_mismatch,
        "psd_violation": False,
        "sample_irradiance_W_m2": rad["sample_irradiance_W_m2"],
        "sample_exposure_J_m2": rad["sample_exposure_J_m2"],
        "track1_irradiance_rel_diff": rad["track1_rel_diff"],
        "track2_mod_e_rel_diff": rad["track2_rel_diff"],
        "total_mod_electrons_per_roi_mean": float(np.mean(np.sum(cal_e, axis=1))),
        "min_channel_mod_electrons": float(np.min(cal_e)),
        "read_noise_var_fraction": read_var_frac,
        "peak_full_well_utilization": fwc_util,
        "sum_tr_sigma_mean_roi": float(np.mean(np.sum(tr_sigma, axis=1))),
        "sum_tr_inv_sigma_mean_roi": float(np.mean(np.sum(tr_inv_sigma, axis=1))),
        "median_sigma_r": float(np.median(sigma_r)),
    }
    return npz_payload, diag


def build_plan(batch: str, proto: dict) -> dict[str, dict]:
    """Build deterministic public execution plan for tier0 or stageb."""
    plan: dict[str, dict] = {}
    if batch == "tier0":
        for route, dkey in (("4b", "4b_K10"), ("5a", "5a_K8_margin")):
            for scen, pert in (("T0_C2_cal", 0.0), ("T0_C3_plus", 1.0), ("T0_C3_minus", -1.0)):
                for i in range(8):
                    sid = f"{i:02d}"
                    key = f"T0__{dkey}__{scen}__{sid}"
                    plan[key] = {
                        "key": key,
                        "batch": "tier0",
                        "module": "Tier0",
                        "route": route,
                        "design_key": dkey,
                        "scenario": scen,
                        "pert_cal": pert,
                        "specimen_id": sid,
                        "protocols": ["T0"],
                        "wave_nm": WAVELENGTHS[dkey].tolist(),
                    }
        return plan

    if batch == "stageb":
        ids_48 = [f"{i:02d}" for i in range(48)]
        n_m45 = int(proto["sample_size_and_statistics"]["exploratory_m4_m5_n"])
        ids_m45 = ids_48 if n_m45 == 48 else pre_registered_n24_ids()
        ids_24 = pre_registered_n24_ids()

        # M1: Track 1 Tier-1 typical (n=48, 4b_K10 vs 5a_K8_margin, A01 + P2p0)
        for route, dkey in (("4b", "4b_K10"), ("5a", "5a_K8_margin")):
            for sid in ids_48:
                key = f"M1_T1_Tier1__{dkey}__{sid}"
                plan[key] = {
                    "key": key,
                    "batch": "stageb",
                    "module": "M1_Track1_Tier1",
                    "tier_name": "Tier1_typical",
                    "env_group": "M1_Tier1",
                    "track": "track1_irradiance_exposure",
                    "route": route,
                    "design_key": dkey,
                    "source_4b": "EQ99X_LDLS",
                    "frontend_5a": "FS",
                    "specimen_id": sid,
                    "protocols": ["A01", "P2p0"],
                    "wave_nm": WAVELENGTHS[dkey].tolist(),
                }

        # M2: Track 1 Tier-2 joint stress (n=48, 4b_K10 vs 5a_K8_margin, A01 + P2p0)
        for route, dkey in (("4b", "4b_K10"), ("5a", "5a_K8_margin")):
            for sid in ids_48:
                key = f"M2_T1_Tier2__{dkey}__{sid}"
                plan[key] = {
                    "key": key,
                    "batch": "stageb",
                    "module": "M2_Track1_Tier2",
                    "tier_name": "Tier2_joint_stress",
                    "env_group": "M2_Tier2",
                    "track": "track1_irradiance_exposure",
                    "route": route,
                    "design_key": dkey,
                    "source_4b": "EQ99X_LDLS",
                    "frontend_5a": "FS",
                    "specimen_id": sid,
                    "protocols": ["A01", "P2p0"],
                    "wave_nm": WAVELENGTHS[dkey].tolist(),
                }

        # M3: Track 2 equal modulated electrons (n=48 4b_K10 vs 5a_K8_margin + n=24 same8 control)
        for route, dkey in (("4b", "4b_K10"), ("5a", "5a_K8_margin")):
            for sid in ids_48:
                key = f"M3_T2_Tier1__{dkey}__{sid}"
                plan[key] = {
                    "key": key,
                    "batch": "stageb",
                    "module": "M3_Track2_Tier1",
                    "tier_name": "Tier1_typical",
                    "env_group": "M1_Tier1",
                    "track": "track2_modulated_electrons",
                    "route": route,
                    "design_key": dkey,
                    "source_4b": "EQ99X_LDLS",
                    "frontend_5a": "FS",
                    "specimen_id": sid,
                    "protocols": ["A01", "P2p0"],
                    "wave_nm": WAVELENGTHS[dkey].tolist(),
                }
        for route in ("4b", "5a"):
            for sid in ids_24:
                key = f"M3_T2_same8__{route}_same8__{sid}"
                plan[key] = {
                    "key": key,
                    "batch": "stageb",
                    "module": "M3_Track2_same8_control",
                    "tier_name": "Tier1_typical",
                    "env_group": "M1_Tier1",
                    "track": "track2_modulated_electrons",
                    "route": route,
                    "design_key": "same8",
                    "source_4b": "EQ99X_LDLS",
                    "frontend_5a": "FS",
                    "specimen_id": sid,
                    "protocols": ["A01"],
                    "wave_nm": WAVELENGTHS["same8"].tolist(),
                }

        # M4: Wavelength drift redline (+/-1, +/-2, +/-5 pm x 4 modes x 2 routes)
        for mode in ("additive_common", "axis_scale", "channel_independent_zero_mean", "joint"):
            for pm in (1.0, 2.0, 5.0):
                for route, dkey in (("4b", "4b_K10"), ("5a", "5a_K8_margin")):
                    for sid in ids_m45:
                        key = f"M4_drift__{dkey}__{mode}__{int(pm)}pm__{sid}"
                        plan[key] = {
                            "key": key,
                            "batch": "stageb",
                            "module": "M4_Wavelength_Drift",
                            "tier_name": "Tier1_typical",
                            "env_group": f"M4_{mode}_{int(pm)}pm",
                            "track": "track1_irradiance_exposure",
                            "route": route,
                            "design_key": dkey,
                            "source_4b": "EQ99X_LDLS",
                            "frontend_5a": "FS",
                            "wl_drift_mode": mode,
                            "wl_drift_pm": pm,
                            "specimen_id": sid,
                            "protocols": ["A01"],
                            "wave_nm": WAVELENGTHS[dkey].tolist(),
                        }

        # M5: 5a fiber alternatives & 4D correlated speckle (FS/F1/F3/F4 x 0%/1%/3%)
        for fe in ("FS", "F1", "F3", "F4"):
            for sp in (0.0, 1.0, 3.0):
                for sid in ids_m45:
                    key = f"M5_fiber__5a_K8_margin__{fe}__sp{int(sp)}pct__{sid}"
                    plan[key] = {
                        "key": key,
                        "batch": "stageb",
                        "module": "M5_5a_Fiber_Speckle",
                        "tier_name": "Tier1_typical",
                        "env_group": "M1_Tier1",
                        "track": "track1_irradiance_exposure",
                        "route": "5a",
                        "design_key": "5a_K8_margin",
                        "frontend_5a": fe,
                        "speckle_pct": sp,
                        "specimen_id": sid,
                        "protocols": ["A01"],
                        "wave_nm": WAVELENGTHS["5a_K8_margin"].tolist(),
                    }

        # M6: 4b conventional white light (Xenon_Arc_75W, Halogen_QTH_3200K) vs EQ99X_LDLS (in M1)
        for src in ("Xenon_Arc_75W", "Halogen_QTH_3200K"):
            for sid in ids_48:
                key = f"M6_4b_src__4b_K10__{src}__{sid}"
                plan[key] = {
                    "key": key,
                    "batch": "stageb",
                    "module": "M6_4b_Source_Comparison",
                    "tier_name": "Tier1_typical",
                    "env_group": "M1_Tier1",
                    "track": "track1_native_source_comparison",
                    "route": "4b",
                    "design_key": "4b_K10",
                    "source_4b": src,
                    "specimen_id": sid,
                    "protocols": ["A01", "P2p0"],
                    "wave_nm": WAVELENGTHS["4b_K10"].tolist(),
                }
        return plan

    raise ValueError(f"Unknown batch: {batch}")


def run() -> None:
    args = sys.argv[1:]
    batch = "tier0"
    if "--batch" in args:
        batch = args[args.index("--batch") + 1]
    shard_idx = None
    shard_total = None
    if "--shard" in args:
        shard_idx, shard_total = map(int, args[args.index("--shard") + 1].split("/"))
    seal_only = "--seal" in args
    overwrite = "--overwrite" in args

    # Mandatory pre-observation commitment verification BEFORE generating any observation
    commit_path = OUT / "truth_commitment_pre_obs.json"
    proto_path = OUT / "protocol_stage_b_exec_v2.json"
    inp_manifest_path = INPUTS_DIR / "inputs_manifest.json"
    commit = read_json(commit_path)
    proto = read_json(proto_path)
    inp_manifest = read_json(inp_manifest_path)
    verify_file_sha256(VAULT_DIR / "tier0_specimens_n8.json", commit["tier0_specimens_n8_sha256"])
    verify_file_sha256(VAULT_DIR / "truth_specimens_n48.json", commit["truth_specimens_n48_sha256"])
    verify_file_sha256(VAULT_DIR / "prior_p2p0_sealed.json", commit["prior_p2p0_sealed_sha256"])
    verify_file_sha256(INPUTS_DIR / "blind_prior_p2p0_public.json", commit["blind_prior_p2p0_public_sha256"])

    OBS_DIR.mkdir(parents=True, exist_ok=True)
    plan = build_plan(batch, proto)
    plan_path = OUT / (f"plan_{batch}_public.json")
    if shard_idx is None or shard_idx == 0:
        atomic_json(plan_path, plan)

    vault_file = VAULT_DIR / ("tier0_specimens_n8.json" if batch == "tier0" else "truth_specimens_n48.json")
    truth_specimens = read_json(vault_file)["specimens"]

    keys = list(plan.keys())
    selected = [k for i, k in enumerate(keys) if i % shard_total == shard_idx] if shard_idx is not None else keys

    records: dict[str, dict] = {}
    for idx_k, key in enumerate(selected):
        spec = plan[key]
        npz_path = OBS_DIR / f"{key}.npz"
        diag_path = OBS_DIR / f"{key}.json"
        if seal_only:
            if not (npz_path.exists() and diag_path.exists()):
                raise RuntimeError(f"Missing observation {key} during --seal")
            with np.load(npz_path, allow_pickle=False) as f:
                assert set(f.files) == NPZ_WHITELIST_FIELDS, f"Whitelist violation in {key}: {f.files}"
            records[key] = {"npz": file_sha256(npz_path), "diagnostic": file_sha256(diag_path)}
            continue

        need_gen = (overwrite and (("--only-4b" not in args) or spec["route"] == "4b")) or not (npz_path.exists() and diag_path.exists())
        if need_gen:
            p_true = np.asarray(truth_specimens[spec["specimen_id"]], dtype=float)
            tier_cfg = (
                None if batch == "tier0" else proto["perturbation_tiers_and_drift"][spec["tier_name"]]
            )
            if batch == "tier0":
                p0, _ = simulate_observation(spec, p_true, tier_cfg=None, ref_tier0=1)
                p1, diag = simulate_observation(spec, p_true, tier_cfg=None, ref_tier0=2)
                diag["simpson_refinement_complex"] = float(np.max(np.abs(p1["r_hat"] - p0["r_hat"])))
                payload = p1
            else:
                payload, diag = simulate_observation(spec, p_true, tier_cfg=tier_cfg)
            np.savez_compressed(npz_path, **payload)
            atomic_json(diag_path, diag)
        records[key] = {"npz": file_sha256(npz_path), "diagnostic": file_sha256(diag_path)}
        if (idx_k + 1) % 24 == 0 or (idx_k + 1) == len(selected):
            print(f"[obs {batch} shard={shard_idx}] {idx_k + 1}/{len(selected)} ({key})", flush=True)

    if shard_idx is None:
        seal_name = "observation_seal_tier0.json" if batch == "tier0" else "observation_seal.json"
        seal = {
            "created_utc": utc_now_iso(),
            "batch": batch,
            "observer_role": "independent_subprocess_15_named_rng_substreams",
            "n_observations": len(records),
            "npz_whitelist_fields": sorted(NPZ_WHITELIST_FIELDS),
            "truth_commitment_pre_obs_sha256": file_sha256(commit_path),
            "truth_commitment_digest": commit["commitment_sha256"],
            "protocol_sha256": file_sha256(proto_path),
            "inputs_manifest_sha256": file_sha256(inp_manifest_path),
            "plan_sha256": file_sha256(plan_path),
            "records": records,
        }
        seal["seal_self_sha256"] = sha256_bytes(stable_json_bytes(seal))
        atomic_json(OUT / seal_name, seal)
        print(f"Sealed {seal_name}: {len(records)} observations (sha={seal['seal_self_sha256'][:16]}...)", flush=True)


if __name__ == "__main__":
    run()
