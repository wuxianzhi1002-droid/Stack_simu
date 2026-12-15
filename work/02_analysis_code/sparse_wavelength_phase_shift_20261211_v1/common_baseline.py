"""Shared physical baseline, frozen input guard, complex 13-path cavity model, and Port_1 radiometry for Verification B."""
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

STAGE1_CODE = ROOT / "work/02_analysis_code/external_fts_noise_budget_20261203_v1"
STAGE2_CODE = ROOT / "work/02_analysis_code/external_fts_stage2_mc_20261208_v2"
TILT001_CODE = ROOT / "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1"
V3_CODE = ROOT / "work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v3"

for _p in (STAGE1_CODE, STAGE2_CODE, TILT001_CODE, V3_CODE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from fit_seven_v1 import BUNDLE, GEOMETRY, INSTRUMENT, LOWER, NAMES, OBSERVATION, SCALE, UPPER, PointModel, extract, load, rms  # noqa: E402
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
from spectral_acquisition import NA, PORT, SHA256 as V3_NPZ_SHA256, SPECTRAL, WORKPOINT, validate_contract  # noqa: E402

PARAM_COLS = ("gap_nm", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm")
UNIT_TO_REPORT = np.array([1000.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], dtype=float)

# Dual 7-parameter acceptance limits
STRICT_LIMITS = np.array([1.0, 0.002, 0.002, 0.5, 0.5, 0.5, 0.5], dtype=float)
LEGACY_LIMITS = np.array([100.0, 0.002, 0.002, 1.0, 1.0, 1.0, 1.0], dtype=float)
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


def theta_to_report_units(theta: np.ndarray) -> np.ndarray:
    return np.asarray(theta, dtype=float) * UNIT_TO_REPORT


def c79_group_index(wave_nm: np.ndarray, d_lam: float = 0.01) -> np.ndarray:
    """Group refractive index n_g = n - lambda * dn/dlambda for Corning 7980 fused silica."""
    w = np.asarray(wave_nm, dtype=float)
    n0 = c79_refractive_index(w)
    dn = (c79_refractive_index(w + d_lam) - c79_refractive_index(w - d_lam)) / (2.0 * d_lam)
    return n0 - w * dn


class ComplexCavityModel:
    """
    Exact 13-path p-polarized TMM complex amplitude reflection r_c(lambda; theta)
    and intensity reflectance R_dc_c(lambda; theta) with circular ROI averaging.
    Shares exact dispersion, transverse carrier, and geometry with frozen PointModel.
    """

    def __init__(self, wave_nm: np.ndarray, geometry: dict, centers_nm: np.ndarray | None = None):
        self.wave = np.asarray(wave_nm, dtype=float)
        self.geometry = geometry
        self.centers = np.asarray(geometry["centers_nm"], dtype=float) if centers_nm is None else np.asarray(centers_nm, dtype=float)
        self.radius_nm = 100_000.0
        mats = extract(BUNDLE / "frozen/interfaces.py", ("indices", "silica_n", "rt"), {"np": np})
        carrier_fn = extract(BUNDLE / "code/model.py", ("center_carrier",), {})["center_carrier"]
        self.rt = mats["rt"]
        self.indices_fn = mats["indices"]
        self.transverse = np.linalg.norm(carrier_fn(self.wave, geometry["planes"], np), axis=1)
        self.n = mats["indices"](self.wave).copy()
        self.n[0] = c79_refractive_index(self.wave)
        q_adm = self.n / np.sqrt(1.0 - (self.transverse / self.n) ** 2 + 0j)
        self.r0 = (q_adm[0] - q_adm[1]) / (q_adm[0] + q_adm[1])
        self.tt = 4.0 * q_adm[0] * q_adm[1] / ((q_adm[0] + q_adm[1]) ** 2)
        self.q = 4.0 * np.pi * np.sqrt(1.0 - self.transverse ** 2) / self.wave
        self._film_cache: dict[tuple[float, ...], tuple[np.ndarray, list[np.ndarray]]] = {}

    def _film_paths(self, film: tuple[float, ...], n_sub: np.ndarray | None = None, r0: np.ndarray | None = None, tt: np.ndarray | None = None) -> list[np.ndarray]:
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
        n_air_ratio: np.ndarray | None = None,
        rel_dk: float = 0.0,
        abs_dk: float = 0.0,
        rel_dn: float = 0.0,
        centers_nm: np.ndarray | None = None,
        linewidth_fwhm_nm: float | np.ndarray = 0.0,
    ) -> np.ndarray:
        """Return complex ROI-averaged reflection amplitude r_c(lambda; theta) of shape (5, W)."""
        p = np.asarray(params, dtype=float)
        centers = self.centers if centers_nm is None else np.asarray(centers_nm, dtype=float)
        if rel_dk == 0.0 and abs_dk == 0.0 and rel_dn == 0.0:
            paths = self._film_paths(tuple(p[3:]))
        else:
            n_real = self.n.real.copy()
            n_imag = self.n.imag.copy()
            n_real[1:] *= (1.0 + rel_dn)
            n_imag[1:] = np.maximum(n_imag[1:] * (1.0 + rel_dk) + abs_dk, 0.0)
            n_pert = n_real + 1j * n_imag
            paths = self._film_paths(tuple(p[3:]), n_sub=n_pert[1:])

        slope = np.tan(np.deg2rad(p[1:3]))
        local = 1000.0 * p[0] + centers @ slope
        rad = self.radius_nm * np.linalg.norm(slope)
        q_eff = self.q if n_air_ratio is None else (self.q * n_air_ratio)

        phase = np.exp(1j * local[:, None] * q_eff)
        rc = np.broadcast_to(paths[0], phase.shape).astype(np.complex128).copy()
        phase_j = phase.copy()

        # Optional Gaussian finite-coherence envelope on path j (OPD_j = j * local_air * 2)
        dl = np.asarray(linewidth_fwhm_nm, dtype=float)
        has_lw = bool(np.any(dl > 0.0))
        if has_lw:
            opd_unit = 2.0 * local[:, None] * np.sqrt(1.0 - self.transverse ** 2)[None, :]
            coh_scale = (np.pi ** 2 / (4.0 * np.log(2.0))) * ((dl * opd_unit / (self.wave ** 2)) ** 2)

        for j in range(1, 13):
            z = j * q_eff * rad
            avg = np.ones_like(z)
            np.divide(2.0 * j1(z), z, out=avg, where=np.abs(z) > 1e-14)
            term = paths[j][None, :] * avg * phase_j
            if has_lw:
                term = term * np.exp(- (j ** 2) * coh_scale)
            rc += term
            phase_j *= phase
        return rc

    def evaluate_dc(
        self,
        params: np.ndarray,
        *,
        n_air_ratio: np.ndarray | None = None,
        rel_dk: float = 0.0,
        abs_dk: float = 0.0,
        rel_dn: float = 0.0,
        centers_nm: np.ndarray | None = None,
    ) -> np.ndarray:
        """Return exact 13-path ROI-averaged intensity reflectance <|E_samp|^2>_disk of shape (5, W)."""
        p = np.asarray(params, dtype=float)
        centers = self.centers if centers_nm is None else np.asarray(centers_nm, dtype=float)
        if rel_dk == 0.0 and abs_dk == 0.0 and rel_dn == 0.0:
            paths = self._film_paths(tuple(p[3:]))
        else:
            n_real = self.n.real.copy()
            n_imag = self.n.imag.copy()
            n_real[1:] *= (1.0 + rel_dn)
            n_imag[1:] = np.maximum(n_imag[1:] * (1.0 + rel_dk) + abs_dk, 0.0)
            n_pert = n_real + 1j * n_imag
            paths = self._film_paths(tuple(p[3:]), n_sub=n_pert[1:])

        dc = sum(np.abs(pj) ** 2 for pj in paths)
        terms = [2.0 * sum(paths[j + m] * paths[j].conj() for j in range(13 - m)) for m in range(1, 13)]
        slope = np.tan(np.deg2rad(p[1:3]))
        local = 1000.0 * p[0] + centers @ slope
        rad = self.radius_nm * np.linalg.norm(slope)
        q_eff = self.q if n_air_ratio is None else (self.q * n_air_ratio)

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
            port_idx = 0  # Port_1
            # [roi, arm, wavelength], unit: uW/nm at ZPD
            self.arm_dc_uW_per_nm = data["port_arm_dc_uW_per_nm"][na_idx, :, sc_idx, port_idx, :, :].copy()
            self.cross_uW_per_nm = data["port_interference_cross_uW_per_nm"][na_idx, :, sc_idx, port_idx, :].copy()
            self.total_dc_uW = np.trapz(self.arm_dc_uW_per_nm.sum(axis=1), self.wave_all, axis=-1)
            self.mean_total_dc_uW = float(np.mean(self.total_dc_uW))

    def channel_powers_W(
        self,
        wave_nm: np.ndarray,
        *,
        budget_mode: str = "equal_total_power",
        filter_bw_nm: float = 0.3,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Return (P_A_W, P_B_W, C_inst_W) of shape (5, K) in Watts at channels `wave_nm`.
        - budget_mode='equal_total_power': preserves the Port_1 band-integrated mean DC power
          (3.724 uW/ROI for Diel_5050; 1.521 uW/ROI for Metal_5050) on average across channels,
          weighted by the actual Port_1 spectral density shape at wave_nm.
        - budget_mode='filtered_eq99x': direct bandpass slice of Port_1 EQ-99X spectral density
          over `filter_bw_nm` (Gaussian FWHM -> effective rectangular width sqrt(pi/(4 ln 2)) * FWHM).
        """
        w = np.asarray(wave_nm, dtype=float)
        pa_spec = np.stack([np.interp(w, self.wave_all, self.arm_dc_uW_per_nm[r, 0]) for r in range(5)])
        pb_spec = np.stack([np.interp(w, self.wave_all, self.arm_dc_uW_per_nm[r, 1]) for r in range(5)])
        c_re = np.stack([np.interp(w, self.wave_all, self.cross_uW_per_nm[r].real) for r in range(5)])
        c_im = np.stack([np.interp(w, self.wave_all, self.cross_uW_per_nm[r].imag) for r in range(5)])
        c_spec = c_re + 1j * c_im

        if budget_mode == "filtered_eq99x":
            bw_eff = filter_bw_nm * np.sqrt(np.pi / (4.0 * np.log(2.0)))
            scale_uW = bw_eff
        elif budget_mode == "equal_total_power":
            # Normalize so mean total DC power across all K channels and 5 ROIs equals Port_1 broadband mean DC
            raw_mean_uW_per_nm = float(np.mean(pa_spec + pb_spec))
            scale_uW = self.mean_total_dc_uW / raw_mean_uW_per_nm
        else:
            raise ValueError(f"Unknown budget_mode: {budget_mode}")

        return (pa_spec * scale_uW * 1e-6, pb_spec * scale_uW * 1e-6, c_spec * scale_uW * 1e-6)


def score_seven_params(theta_est: np.ndarray, theta_ref: np.ndarray) -> dict:
    """Score 7 parameters under both strict (2026-12-09) and legacy screening limits."""
    est = np.asarray(theta_est, dtype=float)
    ref = np.asarray(theta_ref, dtype=float)
    err = (est - ref) * UNIT_TO_REPORT
    abs_err = np.abs(err)
    on_bound = (np.abs(est[3:] - LOWER[3:]) <= BOUNDARY_TOL_NM) | (np.abs(est[3:] - UPPER[3:]) <= BOUNDARY_TOL_NM)
    fringe_skip = bool(abs_err[0] > FRINGE_SKIP_NM)
    strict_pass = bool((not on_bound.any()) and (not fringe_skip) and np.all(abs_err < STRICT_LIMITS))
    legacy_pass = bool((not on_bound.any()) and (not fringe_skip) and np.all(abs_err < LEGACY_LIMITS))
    return {
        "signed_error": dict(zip(PARAM_COLS, err.tolist())),
        "abs_error": dict(zip(PARAM_COLS, abs_err.tolist())),
        "boundary_hit": bool(on_bound.any()),
        "film_bound_HSQ": bool(on_bound[0]),
        "film_bound_PSS": bool(on_bound[1]),
        "film_bound_SOC": bool(on_bound[2]),
        "film_bound_TiO2": bool(on_bound[3]),
        "fringe_skip": fringe_skip,
        "strict_pass": strict_pass,
        "legacy_pass": legacy_pass,
    }


def self_check() -> dict:
    b = load_frozen_bundle()
    cm = ComplexCavityModel(b["wave_valid"][::100], b["geometry"])
    pm = PointModel(b["wave_valid"][::100], b["geometry"])
    p0 = b["theta_opt"].copy()
    p0[1:3] = 0.0
    rc0 = cm.evaluate_complex(p0)
    y0 = pm.evaluate(p0)
    dc0 = cm.evaluate_dc(p0)
    err_zero_tilt = float(np.max(np.abs(y0 - np.abs(rc0) ** 2)))
    err_dc = float(np.max(np.abs(pm.evaluate(b["theta_opt"]) - cm.evaluate_dc(b["theta_opt"]))))
    p1 = Port1Radiometry("Diel_5050")
    p1_low = Port1Radiometry("Metal_5050")
    assert err_zero_tilt < 1e-13, f"Zero-tilt |rc|^2 mismatch: {err_zero_tilt}"
    assert err_dc < 1e-14, f"DC model mismatch: {err_dc}"
    return {
        "zero_tilt_rc2_vs_pointmodel_max_diff": err_zero_tilt,
        "dc_vs_pointmodel_max_diff": err_dc,
        "diel_5050_port1_mean_dc_uW": p1.mean_total_dc_uW,
        "metal_5050_port1_mean_dc_uW": p1_low.mean_total_dc_uW,
    }


if __name__ == "__main__":
    print(json.dumps(self_check(), indent=2))
