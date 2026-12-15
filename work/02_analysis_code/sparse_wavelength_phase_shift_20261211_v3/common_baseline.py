"""Shared physical baseline, frozen input guard (including v1 & v2), 8P cavity model, and Port_1 radiometry for Verification B v3."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
from scipy.special import j1

ROOT = Path(__file__).resolve().parents[3]
CODE_DIR = Path(__file__).resolve().parent
OUT_DIR = ROOT / "work/04_results_and_datasets" / CODE_DIR.name

V1_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v1"
V1_OUT = ROOT / "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1"
V2_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v2"
V2_OUT = ROOT / "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2"

STAGE1_CODE = ROOT / "work/02_analysis_code/external_fts_noise_budget_20261203_v1"
STAGE2_CODE = ROOT / "work/02_analysis_code/external_fts_stage2_mc_20261208_v2"
TILT001_CODE = ROOT / "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1"
V3_HT_CODE = ROOT / "work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v3"

for _p in (STAGE1_CODE, STAGE2_CODE, TILT001_CODE, V3_HT_CODE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from fit_seven_v1 import BUNDLE, GEOMETRY, INSTRUMENT, LOWER, NAMES, OBSERVATION, SCALE, UPPER, PointModel, extract  # noqa: E402
from physics_chain import (  # noqa: E402
    C_LIGHT,
    FIT_DE03_JSON,
    H_PLANCK,
    K_B,
    Q_E,
    SCORE_DE03_JSON,
    EQ99X_CSV,
    detector_circuit_params,
    load_frozen_bundle,
    responsivity_a_per_w,
    uv_si_qe,
)
from stage1_bias_sweep import air_refractive_index_uv, c79_refractive_index  # noqa: E402
from spectral_acquisition import NA, PORT, SPECTRAL, WORKPOINT, validate_contract  # noqa: E402

PARAM_COLS_7P = ("gap_nm", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm")
PARAM_COLS_8P = (*PARAM_COLS_7P, "dz_arm_nm")

UNIT_TO_REPORT_7P = np.array([1000.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], dtype=float)
UNIT_TO_REPORT_8P = np.array([1000.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1000.0], dtype=float)

LOWER_8P = np.append(LOWER, -10.0)
UPPER_8P = np.append(UPPER, +10.0)
SCALE_8P = np.append(SCALE, 0.1)

STRICT_LIMITS_7P = np.array([1.0, 0.002, 0.002, 0.5, 0.5, 0.5, 0.5], dtype=float)
LEGACY_LIMITS_7P = np.array([100.0, 0.002, 0.002, 1.0, 1.0, 1.0, 1.0], dtype=float)
STRICT_LIMITS_8P = np.append(STRICT_LIMITS_7P, 1.0)
BOUNDARY_TOL_NM = 0.05
FRINGE_SKIP_NM = 100.0

STAGE2_SUMMARY_JSON = ROOT / "work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_summary.json"
STAGE2_WORKPOINT_V3_CSV = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/radiometric_stage2_workpoint_v3.csv"
V3_MANIFEST_JSON = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/v3_verification_manifest.json"
STAGE2_CAL_NPZ = ROOT / "work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/instrument_frequency_calibration.npz"


def file_sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def atomic_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp_path = Path(tmp.name)
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        os.replace(tmp_path, path)
    finally:
        tmp_path.unlink(missing_ok=True)


def atomic_json(path: Path, obj: object) -> None:
    atomic_bytes(path, (json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8"))


def frozen_input_paths() -> list[Path]:
    paths = [
        SPECTRAL,
        WORKPOINT,
        STAGE2_WORKPOINT_V3_CSV,
        V3_MANIFEST_JSON,
        STAGE2_SUMMARY_JSON,
        STAGE2_CAL_NPZ,
        OBSERVATION,
        OBSERVATION.with_name("report.json"),
        GEOMETRY,
        INSTRUMENT,
        FIT_DE03_JSON,
        SCORE_DE03_JSON,
        EQ99X_CSV,
        BUNDLE / "frozen/interfaces.py",
        BUNDLE / "code/model.py",
        STAGE1_CODE / "physics_chain.py",
        STAGE1_CODE / "stage1_bias_sweep.py",
        STAGE1_CODE / "stage1_random_covariance.py",
        STAGE2_CODE / "spectral_acquisition.py",
        STAGE2_CODE / "stage2_noise_generator.py",
        STAGE2_CODE / "stage2_blind_solver.py",
        STAGE2_CODE / "monitor.py",
        TILT001_CODE / "fit_seven_v1.py",
        TILT001_CODE / "fit_seven_de_v3.py",
        # Frozen Verification B v1 artifacts, code, and report
        V1_OUT / "manifest_sha256.json",
        V1_OUT / "frozen_input_hashes.json",
        V1_OUT / "m1_band_selection_results.json",
        V1_OUT / "m3_mc_summary.json",
        V1_OUT / "m4_multi_cavity_summary.json",
        V1_CODE / "common_baseline.py",
        V1_CODE / "m1_band_selection_crlb.py",
        V1_CODE / "m2_rf_etalon_coherence.py",
        V1_CODE / "m3_phase_shift_inversion.py",
        V1_CODE / "m4_multi_cavity_adaptivity.py",
        V1_CODE / "generate_figures_and_manifest.py",
        V1_CODE / "REPRODUCE.md",
        ROOT / "wiki/04_Experiments/Sparse_Wavelength_PhaseShift_Feasibility_20261211_v1.md",
        # Frozen Verification B v2 artifacts, code, figures, and report
        V2_OUT / "manifest_sha256.json",
        V2_OUT / "frozen_input_hashes.json",
        V2_OUT / "m1_8p_band_selection.json",
        V2_OUT / "m1_8p_crlb_comparison.csv",
        V2_OUT / "m2_consistency_and_ablation.json",
        V2_OUT / "m2_dz_arm_ablation.csv",
        V2_OUT / "m3_8p_mc_summary.json",
        V2_OUT / "m3_8p_mc_all_cases.csv",
        V2_OUT / "m4_8p_multicavity_summary.json",
        V2_OUT / "m4_8p_multicavity_cases.csv",
        V2_OUT / "figures/fig1_8p_vs_7p_crlb.png",
        V2_OUT / "figures/fig2_dz_arm_ablation.png",
        V2_OUT / "figures/fig3_v2_coupled_mc_vs_v1_fts.png",
        V2_OUT / "figures/fig4_v2_multicavity_8p.png",
        V2_CODE / "common_baseline.py",
        V2_CODE / "inversion_8p.py",
        V2_CODE / "m1_8p_crlb_band_selection.py",
        V2_CODE / "m2_dz_arm_ablation_and_check.py",
        V2_CODE / "m3_8p_coupled_mc.py",
        V2_CODE / "m4_8p_multicavity.py",
        V2_CODE / "generate_figures_and_manifest.py",
        V2_CODE / "REPRODUCE.md",
        ROOT / "wiki/04_Experiments/Sparse_Wavelength_PhaseShift_8Param_Coupled_20261211_v2.md",
    ]
    return paths


def snapshot_frozen_inputs(out_path: Path | None = None) -> dict[str, str]:
    validate_contract()
    digests = {p.relative_to(ROOT).as_posix(): file_sha256(p) for p in frozen_input_paths()}
    if out_path is not None:
        atomic_json(out_path, digests)
    return digests


def verify_frozen_inputs(snapshot_path: Path) -> tuple[bool, int]:
    expected = json.loads(snapshot_path.read_text(encoding="utf-8"))
    actual = snapshot_frozen_inputs(None)
    if expected != actual:
        diffs = [k for k in set(expected) | set(actual) if expected.get(k) != actual.get(k)]
        raise RuntimeError(f"Frozen input SHA mismatch on {len(diffs)} files: {diffs[:5]}")
    return True, len(actual)


def get_v3_target_configs() -> dict[str, list[float]]:
    """Read frozen wavelength configurations from Verification B v2 without modification."""
    m1_v2 = json.loads((V2_OUT / "m1_8p_band_selection.json").read_text(encoding="utf-8"))
    up = m1_v2["v1_configs_upgraded_to_8p"]
    res8 = m1_v2["reselected_8p_configs"]
    return {
        "FullUV_Eopt_K10": up["FullUV_Eopt_K10|equal_total_power|20s|dl0.05|dz0"]["wavelengths_nm"],
        "Opt250_Dopt_K10": up["Opt250_Dopt_K10|equal_total_power|20s|dl0.05|dz0"]["wavelengths_nm"],
        "NUV300_Dopt_K10": up["NUV300_Dopt_K10|equal_total_power|20s|dl0.05|dz0"]["wavelengths_nm"],
        "FullUV_8P_Eopt_K15": res8["FullUV_8P_Eopt_K15|dl0.05|dz0"]["20s_equal"]["wavelengths_nm"],
    }


def c79_group_index(wave_nm: np.ndarray, d_lam: float = 0.01) -> np.ndarray:
    """Group refractive index n_g = n - lambda * dn/dlambda for Corning 7980 fused silica."""
    w = np.asarray(wave_nm, dtype=float)
    n0 = c79_refractive_index(w)
    dn = (c79_refractive_index(w + d_lam) - c79_refractive_index(w - d_lam)) / (2.0 * d_lam)
    return n0 - w * dn


def wilson_ci_95(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score 95% confidence interval for binomial proportion k/n."""
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z / denom) * np.sqrt((p * (1.0 - p)) / n + z2 / (4.0 * n * n))
    return (float(max(0.0, center - half)), float(min(1.0, center + half)))


def coherence_envelope(
    lineshape: str,
    dl_fwhm_nm: float | np.ndarray,
    wave_nm: np.ndarray,
    opd_nm: np.ndarray,
    *,
    sg4_table: tuple[np.ndarray, np.ndarray] | None = None,
) -> np.ndarray:
    """
    First-order spectral coherence envelope gamma(OPD) for normalized source lineshapes of given FWHM.
    Supports Gaussian, Triangular (monochromator slit), Lorentzian (FP etalon), and SuperGaussian_n4.
    """
    dl = np.asarray(dl_fwhm_nm, dtype=float)
    w = np.asarray(wave_nm, dtype=float)
    opd = np.asarray(opd_nm, dtype=float)
    u = np.abs(dl * opd / (w ** 2))
    if lineshape == "Gaussian":
        coh_pref = np.pi ** 2 / (4.0 * np.log(2.0))
        return np.exp(-coh_pref * (u ** 2))
    if lineshape == "Triangular":
        # FT of (1/w)*max(0, 1 - |dl|/w) is sinc^2(u) where numpy sinc(x) = sin(pi*x)/(pi*x)
        return np.sinc(u) ** 2
    if lineshape == "Lorentzian":
        return np.exp(-np.pi * u)
    if lineshape == "Lorentzian_win25":
        u_grid, g_grid = _build_lor25_envelope_table()
        return np.interp(u, u_grid, g_grid, left=1.0, right=0.0)
    if lineshape == "SuperGaussian_n4":
        if sg4_table is None:
            sg4_table = _build_sg4_envelope_table()
        u_grid, g_grid = sg4_table
        return np.interp(u, u_grid, g_grid, left=1.0, right=0.0)
    raise ValueError(f"Unknown lineshape for coherence_envelope: {lineshape}")


_SG4_TABLE_CACHE: tuple[np.ndarray, np.ndarray] | None = None
_LOR25_TABLE_CACHE: tuple[np.ndarray, np.ndarray] | None = None


def _build_lor25_envelope_table() -> tuple[np.ndarray, np.ndarray]:
    """Precompute exact 1D cosine Fourier transform of +-25 FWHM tapered Lorentzian vs u = dl*OPD/lam^2."""
    global _LOR25_TABLE_CACHE
    if _LOR25_TABLE_CACHE is None:
        x = np.linspace(-25.0, 25.0, 20001)
        wt = 1.0 / (x ** 2 + 0.25)
        ax = np.abs(x)
        m = ax > 20.0
        win = np.ones_like(x)
        win[m] = 0.5 * (1.0 + np.cos(np.pi * (ax[m] - 20.0) / 5.0))
        wt = wt * win
        wt /= np.trapz(wt, x)
        u_grid = np.linspace(0.0, 20.0, 4001)
        g_grid = np.trapz(wt[None, :] * np.cos(2.0 * np.pi * u_grid[:, None] * x[None, :]), x, axis=1)
        _LOR25_TABLE_CACHE = (u_grid, g_grid)
    return _LOR25_TABLE_CACHE


def _build_sg4_envelope_table() -> tuple[np.ndarray, np.ndarray]:
    """Precompute exact 1D cosine Fourier transform of FWHM=1 SuperGaussian_n4 vs dimensionless u = dl*OPD/lam^2."""
    global _SG4_TABLE_CACHE
    if _SG4_TABLE_CACHE is None:
        x = np.linspace(-2.5, 2.5, 4001)
        wt = np.exp(-np.log(2.0) * (2.0 * np.abs(x)) ** 4)
        wt /= np.trapz(wt, x)
        u_grid = np.linspace(0.0, 12.0, 2401)
        g_grid = np.trapz(wt[None, :] * np.cos(2.0 * np.pi * u_grid[:, None] * x[None, :]), x, axis=1)
        _SG4_TABLE_CACHE = (u_grid, g_grid)
    return _SG4_TABLE_CACHE


class ComplexCavityModel8P:
    """
    8-parameter 13-path p-polarized TMM complex amplitude reflection r_c(lambda; theta_8)
    and intensity reflectance R_dc_c(lambda; theta_7) with circular ROI averaging.
    theta_8 = [L0_um, beta_x_deg, beta_y_deg, HSQ_nm, PSS_nm, SOC_nm, TiO2_nm, dz_arm_um].
    """

    def __init__(self, wave_nm: np.ndarray, geometry: dict, centers_nm: np.ndarray | None = None):
        self.wave = np.asarray(wave_nm, dtype=float)
        self.geometry = geometry
        self.centers = (
            np.asarray(geometry["centers_nm"], dtype=float)
            if centers_nm is None
            else np.asarray(centers_nm, dtype=float)
        )
        self.radius_nm = 100_000.0
        mats = extract(BUNDLE / "frozen/interfaces.py", ("indices", "silica_n", "rt"), {"np": np})
        carrier_fn = extract(BUNDLE / "code/model.py", ("center_carrier",), {})["center_carrier"]
        self.rt = mats["rt"]
        self.indices_fn = mats["indices"]
        self.transverse = np.linalg.norm(carrier_fn(self.wave, geometry["planes"], np), axis=1)
        self.cos_cav = np.sqrt(1.0 - self.transverse ** 2)
        self.n = mats["indices"](self.wave).copy()
        self.n[0] = c79_refractive_index(self.wave)
        q_adm = self.n / np.sqrt(1.0 - (self.transverse / self.n) ** 2 + 0j)
        self.r0 = (q_adm[0] - q_adm[1]) / (q_adm[0] + q_adm[1])
        self.tt = 4.0 * q_adm[0] * q_adm[1] / ((q_adm[0] + q_adm[1]) ** 2)
        self.q = 4.0 * np.pi * self.cos_cav / self.wave
        self.q_ref = 4.0 * np.pi / self.wave

    def _film_paths(
        self,
        film: tuple[float, ...],
        n_sub: np.ndarray | None = None,
        r0: np.ndarray | None = None,
        tt: np.ndarray | None = None,
    ) -> list[np.ndarray]:
        if n_sub is None and r0 is None and tt is None:
            reflect = self.rt(self.wave, self.n[1:], film, self.transverse)[0]
            r0_v, tt_v = self.r0, self.tt
        else:
            r0_v = self.r0 if r0 is None else r0
            tt_v = self.tt if tt is None else tt
            n_use = self.n[1:] if n_sub is None else n_sub
            reflect = self.rt(self.wave, n_use, film, self.transverse)[0]
        return [r0_v, *(tt_v * reflect * (-r0_v * reflect) ** i for i in range(12))]

    def evaluate_complex(
        self,
        params: np.ndarray,
        *,
        n_air_ratio_cav: np.ndarray | None = None,
        n_air_ratio_ref: np.ndarray | None = None,
        rel_dk: float = 0.0,
        abs_dk: float = 0.0,
        rel_dn: float = 0.0,
        centers_nm: np.ndarray | None = None,
        linewidth_fwhm_nm: float | np.ndarray = 0.0,
        lineshape: str = "Gaussian",
    ) -> np.ndarray:
        """
        Return complex ROI-averaged reflection amplitude r_c(lambda; theta) of shape (5, W).
        Accepts either 7-element (dz_arm_um=0) or 8-element params.
        """
        p = np.asarray(params, dtype=float)
        if p.shape[0] == 7:
            dz_um = 0.0
        elif p.shape[0] == 8:
            dz_um = float(p[7])
        else:
            raise ValueError(f"Expected 7 or 8 parameters, got {p.shape[0]}")

        centers = self.centers if centers_nm is None else np.asarray(centers_nm, dtype=float)
        if rel_dk == 0.0 and abs_dk == 0.0 and rel_dn == 0.0:
            paths = self._film_paths(tuple(p[3:7]))
        else:
            n_real = self.n.real.copy()
            n_imag = self.n.imag.copy()
            n_real[1:] *= (1.0 + rel_dn)
            n_imag[1:] = np.maximum(n_imag[1:] * (1.0 + rel_dk) + abs_dk, 0.0)
            n_pert = n_real + 1j * n_imag
            paths = self._film_paths(tuple(p[3:7]), n_sub=n_pert[1:])

        slope = np.tan(np.deg2rad(p[1:3]))
        local = 1000.0 * p[0] + centers @ slope
        rad = self.radius_nm * np.linalg.norm(slope)
        q_eff = self.q if n_air_ratio_cav is None else (self.q * n_air_ratio_cav)
        q_ref = self.q_ref if n_air_ratio_ref is None else (self.q_ref * n_air_ratio_ref)

        dz_nm = 1000.0 * dz_um
        ref_phase = np.exp(-1j * dz_nm * q_ref)

        dl = np.asarray(linewidth_fwhm_nm, dtype=float)
        has_lw = bool(np.any(dl > 0.0))
        sg4_tbl = _build_sg4_envelope_table() if (has_lw and lineshape == "SuperGaussian_n4") else None
        if has_lw and lineshape == "Lorentzian_win25":
            _build_lor25_envelope_table()
        if has_lw:
            opd_unit = 2.0 * local[:, None] * self.cos_cav[None, :]
            opd_0 = np.full_like(self.wave, -2.0 * dz_nm)
            gamma_0 = coherence_envelope(lineshape, dl, self.wave, opd_0, sg4_table=sg4_tbl)
            rc = (paths[0] * gamma_0 * ref_phase)[None, :]
            rc = np.broadcast_to(rc, (len(local), len(self.wave))).astype(np.complex128).copy()
        else:
            rc = np.broadcast_to((paths[0] * ref_phase)[None, :], (len(local), len(self.wave))).astype(np.complex128).copy()

        phase = np.exp(1j * local[:, None] * q_eff)
        phase_j = phase.copy()
        for j in range(1, 13):
            z = j * q_eff * rad
            avg = np.ones_like(z)
            np.divide(2.0 * j1(z), z, out=avg, where=np.abs(z) > 1e-14)
            term = paths[j][None, :] * avg * phase_j * ref_phase[None, :]
            if has_lw:
                opd_j = j * opd_unit - 2.0 * dz_nm
                gamma_j = coherence_envelope(lineshape, dl, self.wave[None, :], opd_j, sg4_table=sg4_tbl)
                term = term * gamma_j
            rc += term
            phase_j *= phase
        return rc

    def evaluate_dc(
        self,
        params: np.ndarray,
        *,
        n_air_ratio_cav: np.ndarray | None = None,
        rel_dk: float = 0.0,
        abs_dk: float = 0.0,
        rel_dn: float = 0.0,
        centers_nm: np.ndarray | None = None,
    ) -> np.ndarray:
        """Return exact 13-path ROI-averaged sample-arm intensity reflectance <|E_samp|^2>_disk of shape (5, W)."""
        p = np.asarray(params, dtype=float)
        centers = self.centers if centers_nm is None else np.asarray(centers_nm, dtype=float)
        if rel_dk == 0.0 and abs_dk == 0.0 and rel_dn == 0.0:
            paths = self._film_paths(tuple(p[3:7]))
        else:
            n_real = self.n.real.copy()
            n_imag = self.n.imag.copy()
            n_real[1:] *= (1.0 + rel_dn)
            n_imag[1:] = np.maximum(n_imag[1:] * (1.0 + rel_dk) + abs_dk, 0.0)
            n_pert = n_real + 1j * n_imag
            paths = self._film_paths(tuple(p[3:7]), n_sub=n_pert[1:])

        dc = sum(np.abs(pj) ** 2 for pj in paths)
        terms = [2.0 * sum(paths[j + m] * paths[j].conj() for j in range(13 - m)) for m in range(1, 13)]
        slope = np.tan(np.deg2rad(p[1:3]))
        local = 1000.0 * p[0] + centers @ slope
        rad = self.radius_nm * np.linalg.norm(slope)
        q_eff = self.q if n_air_ratio_cav is None else (self.q * n_air_ratio_cav)

        phase = np.exp(1j * local[:, None] * q_eff)
        phase_m = phase.copy()
        y = np.broadcast_to(dc, phase.shape).copy()
        for m, coeff in enumerate(terms, 1):
            z = m * q_eff * rad
            avg = np.ones_like(z)
            np.divide(2.0 * j1(z), z, out=avg, where=np.abs(z) > 1e-14)
            y += (coeff[None, :] * avg * phase_m).real
            phase_m *= phase
        return y


def rf_slab_effective_reflection(
    wave_nm: np.ndarray,
    rc_cavity: np.ndarray,
    *,
    r_top_mode: str = "diel_ar_0p5pct",
    delta_T_K: float = 0.0,
    delta_d_rf_nm: float = 0.0,
) -> np.ndarray:
    """Exact coherent 1D slab transfer of 3 mm parallel C79-80 RF window + 13-path air cavity."""
    n_rf = c79_refractive_index(wave_nm) + 1.0e-5 * delta_T_K
    d_rf_nm = 3.0e6 * (1.0 + 0.55e-6 * delta_T_K) + delta_d_rf_nm
    phi_rf = 4.0 * np.pi * n_rf * d_rf_nm / wave_nm
    if r_top_mode == "diel_ar_0p5pct":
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


class Port1Radiometry:
    """Port_1 spectral arm powers and cross terms from frozen v3 spectral_transfer_v3.npz."""

    def __init__(self, scenario: str = "Diel_5050"):
        validate_contract()
        self.scenario = scenario
        with np.load(SPECTRAL, allow_pickle=False) as data:
            self.wave_all = data["wavelength_nm"].copy()
            na_idx = int(np.flatnonzero(data["na_sample"] == NA)[0])
            scenarios = ("Metal_5050", "Diel_5050", "Uncoated_Control")
            sc_idx = scenarios.index(scenario)
            port_idx = 0
            self.arm_dc_uW_per_nm = data["port_arm_dc_uW_per_nm"][na_idx, :, sc_idx, port_idx, :, :].copy()
            self.cross_uW_per_nm = data["port_interference_cross_uW_per_nm"][na_idx, :, sc_idx, port_idx, :].copy()
            self.total_dc_uW = np.trapz(self.arm_dc_uW_per_nm.sum(axis=1), self.wave_all, axis=-1)
            self.mean_total_dc_uW = float(np.mean(self.total_dc_uW))

    def channel_powers_W(
        self,
        wave_nm: np.ndarray,
        *,
        budget_mode: str = "equal_total_power",
        filter_bw_nm: float = 0.05,
        eta_mono: float = 1.0,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return (P_A_W, P_B_W, C_inst_W) of shape (5, K) in Watts at channels `wave_nm`."""
        w = np.asarray(wave_nm, dtype=float)
        pa_spec = np.stack([np.interp(w, self.wave_all, self.arm_dc_uW_per_nm[r, 0]) for r in range(5)])
        pb_spec = np.stack([np.interp(w, self.wave_all, self.arm_dc_uW_per_nm[r, 1]) for r in range(5)])
        c_re = np.stack([np.interp(w, self.wave_all, self.cross_uW_per_nm[r].real) for r in range(5)])
        c_im = np.stack([np.interp(w, self.wave_all, self.cross_uW_per_nm[r].imag) for r in range(5)])
        c_spec = c_re + 1j * c_im

        if budget_mode == "filtered_eq99x":
            bw_eff = filter_bw_nm * np.sqrt(np.pi / (4.0 * np.log(2.0)))
            scale_uW = bw_eff * eta_mono
        elif budget_mode == "equal_total_power":
            raw_mean_uW_per_nm = float(np.mean(pa_spec + pb_spec))
            scale_uW = (self.mean_total_dc_uW / raw_mean_uW_per_nm) * eta_mono
        else:
            raise ValueError(f"Unknown budget_mode: {budget_mode}")

        return (pa_spec * scale_uW * 1e-6, pb_spec * scale_uW * 1e-6, c_spec * scale_uW * 1e-6)


def score_params(theta_est: np.ndarray, theta_ref: np.ndarray) -> dict:
    """Score 7 physical sample parameters (plus 8th parameter dz_arm_nm if provided)."""
    est_raw = np.asarray(theta_est, dtype=float)
    ref_raw = np.asarray(theta_ref, dtype=float)
    est7 = est_raw[:7]
    ref7 = ref_raw[:7]

    err7 = (est7 - ref7) * UNIT_TO_REPORT_7P
    abs7 = np.abs(err7)
    on_bound = (np.abs(est7[3:7] - LOWER[3:]) <= BOUNDARY_TOL_NM) | (np.abs(est7[3:7] - UPPER[3:]) <= BOUNDARY_TOL_NM)
    fringe_skip = bool(abs7[0] > FRINGE_SKIP_NM)
    strict_pass = bool((not on_bound.any()) and (not fringe_skip) and np.all(abs7 < STRICT_LIMITS_7P))
    geom_pass = bool((not fringe_skip) and (abs7[0] < STRICT_LIMITS_7P[0]) and np.all(abs7[1:3] < STRICT_LIMITS_7P[1:3]))
    legacy_pass = bool((not on_bound.any()) and (not fringe_skip) and np.all(abs7 < LEGACY_LIMITS_7P))

    signed_dict = dict(zip(PARAM_COLS_7P, err7.tolist()))
    abs_dict = dict(zip(PARAM_COLS_7P, abs7.tolist()))

    dz_bound_hit = False
    if len(est_raw) == 8 or len(ref_raw) == 8:
        est_dz = float(est_raw[7]) if len(est_raw) == 8 else 0.0
        ref_dz = float(ref_raw[7]) if len(ref_raw) == 8 else 0.0
        dz_err_nm = (est_dz - ref_dz) * 1000.0
        signed_dict["dz_arm_nm"] = dz_err_nm
        abs_dict["dz_arm_nm"] = abs(dz_err_nm)
        if len(est_raw) == 8:
            dz_bound_hit = bool((abs(est_dz - LOWER_8P[7]) <= 1e-4) or (abs(est_dz - UPPER_8P[7]) <= 1e-4))

    return {
        "signed_error": signed_dict,
        "abs_error": abs_dict,
        "boundary_hit": bool(on_bound.any()),
        "dz_arm_bound_hit": dz_bound_hit,
        "film_bound_HSQ": bool(on_bound[0]),
        "film_bound_PSS": bool(on_bound[1]),
        "film_bound_SOC": bool(on_bound[2]),
        "film_bound_TiO2": bool(on_bound[3]),
        "fringe_skip": fringe_skip,
        "strict_pass": strict_pass,
        "geom_pass": geom_pass,
        "legacy_pass": legacy_pass,
    }


def self_check() -> dict:
    b = load_frozen_bundle()
    w = b["wave_valid"][::100]
    cm = ComplexCavityModel8P(w, b["geometry"])
    pm = PointModel(w, b["geometry"])
    p0 = b["theta_opt"].copy()
    p0[1:3] = 0.0
    p0_8 = np.append(p0, 0.0)
    rc0 = cm.evaluate_complex(p0_8)
    y0 = pm.evaluate(p0)
    err_zero_tilt = float(np.max(np.abs(y0 - np.abs(rc0) ** 2)))
    err_dc = float(np.max(np.abs(pm.evaluate(b["theta_opt"]) - cm.evaluate_dc(b["theta_opt"]))))
    p_dz = np.append(b["theta_opt"], 2.5)
    rc_dz = cm.evaluate_complex(p_dz, linewidth_fwhm_nm=0.0)
    rc_ref = cm.evaluate_complex(b["theta_opt"], linewidth_fwhm_nm=0.0) * np.exp(-1j * 4.0 * np.pi * 2500.0 / w)[None, :]
    err_dz_phase = float(np.max(np.abs(rc_dz - rc_ref)))
    assert err_zero_tilt < 1e-13, f"Zero-tilt |rc|^2 mismatch: {err_zero_tilt}"
    assert err_dc < 1e-14, f"DC model mismatch: {err_dc}"
    assert err_dz_phase < 1e-13, f"dz_arm phase factor mismatch: {err_dz_phase}"
    cfgs = get_v3_target_configs()
    return {
        "frozen_input_count": len(frozen_input_paths()),
        "zero_tilt_rc2_vs_pointmodel_max_diff": err_zero_tilt,
        "dc_vs_pointmodel_max_diff": err_dc,
        "dz_arm_monochromatic_phase_diff": err_dz_phase,
        "configs_loaded": list(cfgs.keys()),
    }


if __name__ == "__main__":
    print(json.dumps(self_check(), indent=2))
