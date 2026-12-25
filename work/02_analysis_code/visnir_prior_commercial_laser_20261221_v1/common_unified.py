"""Unified physical baseline, Caliber I/II 4-layer & 5-layer BARC models, exact GH-20 PZT quadrature,
blind 8P/9P solver, frozen-input audit, and v4+nobhit scoring for Verification B L2 re-check (2026-12-21)."""
from __future__ import annotations

import csv
import hashlib
import inspect
import io
import json
import os
import sys
import tempfile
import time
from functools import lru_cache, partial
from pathlib import Path
from textwrap import dedent

for _var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
from scipy.optimize import differential_evolution, least_squares
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parents[3]
CODE_DIR = Path(__file__).resolve().parent
TASK_NAME = CODE_DIR.name
OUT_DIR = ROOT / "work/04_results_and_datasets" / TASK_NAME
FIG_DIR = OUT_DIR / "figures"
REPORT_PATH = ROOT / "wiki/04_Experiments/VisNIR_WideSlit_PriorSweep_CommercialLaser_20261221_v1.md"

# Read-only upstream directories
PMMA_CODE = ROOT / "work/02_analysis_code/pmma_wavelength_transfer_and_nir_20261216_v1"
PMMA_OUT = ROOT / "work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1"
BARC_CODE = ROOT / "work/02_analysis_code/pmma_barc_9p_compare_20261216_v1"
BARC_OUT = ROOT / "work/04_results_and_datasets/pmma_barc_9p_compare_20261216_v1"
ARCH_CODE = ROOT / "work/02_analysis_code/multiwavelength_source_arch_20261216_v1"
ARCH_OUT = ROOT / "work/04_results_and_datasets/multiwavelength_source_arch_20261216_v1"
V4_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4"
V4_OUT = ROOT / "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4"
V3_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3"
V2_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v2"
VIS400_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_vis400_k8_20261216_v1"
VIS400_OUT = ROOT / "work/04_results_and_datasets/sparse_wavelength_vis400_k8_20261216_v1"

sys.path[0:0] = list(map(str, (PMMA_CODE, V4_CODE, V3_CODE, V2_CODE)))

import blind_solver_v4 as v4_solver  # noqa: E402
import common_baseline_v4 as cb4  # noqa: E402
import pmma_baseline as pb  # noqa: E402
from lineshape_and_forward_v3 import (  # noqa: E402
    DE_GEN,
    DE_POP,
    DE_SEED,
    LOCAL_LIMIT,
    demodulate_mstep_gls,
    lineshape_quadrature_grid,
)

# Import BARC optical constants read-only from pmma_barc_9p_compare_20261216_v1/physics.py via importlib
import importlib.util  # noqa: E402


def _load_module_readonly(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


barc_phys = _load_module_readonly("barc_phys_readonly", BARC_CODE / "physics.py")
BARC_INDEX = barc_phys.barc_index
BARC_EPS_INF = barc_phys.BARC_EPS_INF
BARC_OSC = barc_phys.BARC_OSC

# Standard constants
LAYERS_4 = ("PMMA", "PSS", "SOC", "TiO2")
LAYERS_5 = ("PMMA", "BARC", "PSS", "SOC", "TiO2")
PARAMS_8P = ("gap_nm", "beta_x_deg", "beta_y_deg", "PMMA_nm", "PSS_nm", "SOC_nm", "TiO2_nm", "dz_arm_nm")
PARAMS_9P = ("gap_nm", "beta_x_deg", "beta_y_deg", "PMMA_nm", "BARC_nm", "PSS_nm", "SOC_nm", "TiO2_nm", "dz_arm_nm")

# 6 standard representative PMMA film recipes (nm) for A2_worst_E Minimax robust design
RECIPES_4 = np.array(
    [
        [30.0, 10.0, 40.0, 40.0],
        [15.0, 5.0, 25.0, 25.0],
        [60.0, 18.0, 65.0, 65.0],
        [80.0, 10.0, 40.0, 20.0],
        [20.0, 15.0, 30.0, 70.0],
        [35.0, 3.0, 55.0, 45.0],
    ],
    dtype=float,
)
# 6 representative 5-layer BARC recipes spanning BARC 40-60 nm around nominal 50 nm
RECIPES_5 = np.array(
    [
        [30.0, 50.0, 10.0, 40.0, 40.0],
        [24.0, 42.0, 6.0, 34.0, 34.0],
        [36.0, 58.0, 15.0, 46.0, 46.0],
        [38.0, 45.0, 10.0, 40.0, 33.0],
        [25.0, 55.0, 14.0, 35.0, 47.0],
        [32.0, 48.0, 7.0, 45.0, 42.0],
    ],
    dtype=float,
)

# Search bounds for 4-layer wide cross-regime (consistent with pmma_wavelength_transfer_and_nir_20261216_v1)
BOUNDS_LO_4 = np.array([90.0, -0.0155, -0.0155, 10.0, 1.0, 15.0, 12.0, -10.0], dtype=float)
BOUNDS_HI_4 = np.array([110.0, 0.0155, 0.0155, 95.0, 25.0, 80.0, 85.0, 10.0], dtype=float)
SCALE_8P = cb4.SCALE_8P.copy()
UNIT_8P = cb4.UNIT_TO_REPORT_8P.copy()
TOL_8P = cb4.STRICT_LIMITS_8P.copy()

# Search bounds for 5-layer BARC (consistent with pmma_barc_9p_compare_20261216_v1)
BOUNDS_LO_5 = np.insert(cb4.LOWER_8P.copy(), 4, 30.0)
BOUNDS_HI_5 = np.insert(cb4.UPPER_8P.copy(), 4, 70.0)
BOUNDS_LO_5[[0, -1]] = [90.0, -10.0]
BOUNDS_HI_5[[0, -1]] = [110.0, 10.0]
SCALE_9P = np.insert(cb4.SCALE_8P.copy(), 4, 10.0)
UNIT_9P = np.insert(cb4.UNIT_TO_REPORT_8P.copy(), 4, 1.0)
TOL_9P = np.insert(cb4.STRICT_LIMITS_8P.copy(), 4, 0.5)

BOUNDARY_TOL_NM = float(cb4.BOUNDARY_TOL_NM)  # 0.05 nm
FRINGE_SKIP_NM = float(cb4.FRINGE_SKIP_NM)  # 100.0 nm

# Full Tier-1 + closed-loop PZT hardware baseline
TIER1_CLOSED_PZT = dict(
    t_total_s=1.0,
    budget_mode="equal_total_power",
    pzt_scale_err=0.002,
    pzt_jitter_nm=0.2,
    pzt_hyst_rel=0.002,
    pzt_creep_nm=0.2,
    use_monitor=True,
    lamp_fluct_rms=0.0015,
    b1b_tier=1,
    e2_tier=1,
    b3_tier=1,
    d1_tier=1,
    b2_tier=1,
    include_rf_top=True,
    r_top_mode="diel_ar_0p5pct",
)


def stack_meta(stack: str) -> dict:
    if stack == "four":
        return {
            "n_params": 8,
            "n_films": 4,
            "layers": LAYERS_4,
            "params": PARAMS_8P,
            "lo": BOUNDS_LO_4.copy(),
            "hi": BOUNDS_HI_4.copy(),
            "scale": SCALE_8P.copy(),
            "unit": UNIT_8P.copy(),
            "tol": TOL_8P.copy(),
            "nominal": np.r_[100.0, 0.0, 0.0, RECIPES_4[0], 0.0],
        }
    if stack == "five":
        return {
            "n_params": 9,
            "n_films": 5,
            "layers": LAYERS_5,
            "params": PARAMS_9P,
            "lo": BOUNDS_LO_5.copy(),
            "hi": BOUNDS_HI_5.copy(),
            "scale": SCALE_9P.copy(),
            "unit": UNIT_9P.copy(),
            "tol": TOL_9P.copy(),
            "nominal": np.r_[100.0, 0.008, 0.006, RECIPES_5[0], 0.0],
        }
    raise ValueError(f"Unknown stack: {stack}")


# ==================== File & Hash Utilities ====================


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


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"Empty CSV rows for {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    atomic_bytes(path, buf.getvalue().encode("utf-8-sig"))


def rel_posix(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def collect_frozen_inputs() -> list[Path]:
    """Collect all read-only frozen upstream inputs we depend on (zero modification allowed)."""
    paths: list[Path] = list(cb4.frozen_input_paths_v4())
    extra_files = [
        # Upstream v4 blind truth & manifests
        V4_OUT / "blind_truth_table.json",
        V4_OUT / "blind_truth_sealed_hashes.json",
        V4_OUT / "manifest_sha256.json",
        V4_OUT / "frozen_input_hashes.json",
        # PMMA wavelength transfer & NIR
        PMMA_CODE / "pmma_baseline.py",
        PMMA_CODE / "designs.py",
        PMMA_CODE / "blind.py",
        PMMA_CODE / "freeze.py",
        PMMA_OUT / "manifest_sha256.json",
        PMMA_OUT / "frozen_input_hashes.json",
        PMMA_OUT / "references/cu_johnson.yml",
        PMMA_OUT / "references/tio2_siefke.yml",
        PMMA_OUT / "references/tio2_devore_o.yml",
        PMMA_OUT / "references/tio2_devore_e.yml",
        # BARC 9p
        BARC_CODE / "physics.py",
        BARC_CODE / "design.py",
        BARC_CODE / "solver.py",
        BARC_CODE / "run_cases.py",
        BARC_CODE / "score.py",
        BARC_OUT / "manifest_sha256.json",
        BARC_OUT / "frozen_input_hashes.json",
        BARC_OUT / "m1_design.json",
        # Multiwavelength source arch
        ARCH_CODE / "module_b1_combiner_optics.py",
        ARCH_CODE / "module_a2_spectrometer_resolution_etalon.py",
        ARCH_OUT / "manifest_sha256.json",
        # Shared wiki files that must remain untouched in this worker
        ROOT / "wiki/log.md",
        ROOT / "wiki/sources.md",
        ROOT / "wiki/05_CodeNotes/Analysis_Code_Function_Index.md",
        ROOT / "wiki/02_Literature/Materials/Material_References.md",
    ]
    for p in extra_files:
        if p.is_file():
            paths.append(p)
    seen = set()
    uniq = []
    for p in paths:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            uniq.append(p)
    return uniq


def snapshot_frozen_inputs(snapshot_path: Path, *, phase: str = "before") -> dict:
    cb4.validate_contract()
    files = {rel_posix(p): file_sha256(p) for p in collect_frozen_inputs()}
    if phase == "before":
        if snapshot_path.exists():
            rec = read_json(snapshot_path)
            if rec.get("before") != files:
                diffs = [k for k in set(rec.get("before", {})) | set(files) if rec.get("before", {}).get(k) != files.get(k)]
                raise RuntimeError(f"Frozen inputs already drifted from initial snapshot: {diffs[:10]}")
            return rec
        rec = {"algorithm": "SHA-256", "count": len(files), "before": files}
        atomic_json(snapshot_path, rec)
        return rec
    elif phase == "after":
        rec = read_json(snapshot_path)
        before = rec["before"]
        changes = {
            "added": sorted(set(files) - set(before)),
            "removed": sorted(set(before) - set(files)),
            "modified": sorted(k for k in set(before) & set(files) if before[k] != files[k]),
        }
        rec["after"] = files
        rec["changes"] = changes
        rec["zero_changes_verified"] = not any(changes.values())
        atomic_json(snapshot_path, rec)
        if not rec["zero_changes_verified"]:
            raise RuntimeError(f"Frozen input violation detected: {changes}")
        return rec
    else:
        raise ValueError(phase)


# ==================== Unified Optical Models (4-layer & 5-layer, Caliber I & II) ====================


def _adapt_method(function, changes):
    source = dedent(inspect.getsource(function))
    for old, new in changes:
        if old not in source:
            raise ValueError(f"{function.__name__} missing fragment {old!r}")
        source = source.replace(old, new)
    ns = dict(function.__globals__)
    exec(compile(source, f"<unified_method:{function.__name__}>", "exec"), ns)
    return ns[function.__name__]


class UnifiedCavityModel(pb.Model):
    """Unified 8P (4-layer PMMA) and 9P (5-layer PMMA+BARC) 13-path p-polarized TMM cavity model,
    supporting Caliber II (default literature dispersion) and Caliber I (historical control)."""

    def __init__(self, wave_nm, geom=None, centers_nm=None, *, stack: str = "four", material: str = "II"):
        super().__init__(wave_nm, geom=geom, centers_nm=centers_nm, material=material)
        self.stack = stack
        self.material = material
        if stack == "five":
            n_barc = BARC_INDEX(self.wave)
            # self.n order for 4-layer: [C79, air, PMMA, PSS, SOC, TiO2, Cu] (len 7)
            # Insert BARC right after PMMA (index 3) -> len 8
            self.n = np.concatenate((self.n[:3], n_barc[None, :], self.n[3:]), axis=0)
        elif stack != "four":
            raise ValueError(f"Unknown stack: {stack}")

    def _film_paths(self, film, n_sub=None, r0=None, tt=None):
        n_use = self.n[1:] if n_sub is None else n_sub
        r0_v = self.r0 if r0 is None else r0
        tt_v = self.tt if tt is None else tt
        reflected = self.rt(self.wave, n_use, tuple(film), self.transverse)[0]
        return [r0_v, *(tt_v * reflected * (-r0_v * reflected) ** i for i in range(12))]


UnifiedCavityModel.evaluate_complex = _adapt_method(
    cb4.ComplexCavityModel8P.evaluate_complex,
    [
        ("p.shape[0] == 7", "p.shape[0] == len(self.n)"),
        ("p.shape[0] == 8", "p.shape[0] == len(self.n) + 1"),
        ("p[7]", "p[-1]"),
        ("p[3:7]", "p[3:len(self.n)]"),
        ("Expected 7 or 8 parameters", "Parameters incompatible with unified stack"),
    ],
)

UnifiedCavityModel.evaluate_dc = _adapt_method(
    cb4.ComplexCavityModel8P.evaluate_dc,
    [
        ("p[3:7]", "p[3:len(self.n)]"),
    ],
)


class IntegratedCavityGH:
    """Exact Gauss-Hermite spectral-integral + 4-step PZT GLS demodulation forward model.
    Supports arbitrary per-channel Gaussian FWHM vector `linewidth_fwhm_nm` (scalar or shape (K,))
    and matches full first-principles spectral integration to < 1e-11."""

    def __init__(
        self,
        wave_nm: np.ndarray,
        geometry: dict,
        *,
        stack: str = "four",
        material: str = "II",
        linewidth_fwhm_nm: float | np.ndarray = 0.05,
        order: int = 20,
    ):
        self.wave = np.asarray(wave_nm, dtype=float)
        self.n_k = len(self.wave)
        self.stack = stack
        self.material = material
        self.dl_arr = np.broadcast_to(np.asarray(linewidth_fwhm_nm, dtype=float), self.wave.shape).copy()
        self.order = int(order)

        nodes, weights = np.polynomial.hermite.hermgauss(self.order)
        self.wt = weights / np.sqrt(np.pi)  # (G,)
        # sigma = FWHM / (2*sqrt(2*ln2)), sqrt(2)*sigma = FWHM / (2*sqrt(ln2))
        self.lam = self.wave[:, None] + nodes[None, :] * (self.dl_arr[:, None] / (2.0 * np.sqrt(np.log(2.0))))
        self.optical = UnifiedCavityModel(self.lam.ravel(), geometry, stack=stack, material=material)

        self.opd = np.outer(self.wave / 4.0, np.arange(4, dtype=float))  # (K, 4)
        phase = np.exp(-2j * np.pi * self.opd[:, None, :] / self.lam[:, :, None])  # (K, G, 4)
        self.integral = phase * self.wt[None, :, None]  # (K, G, 4)

        # Precompute linear demodulation weights per channel k:
        # r_hat[r, k] = sum_m c_demod[k, m] * ac[r, k, m]
        # where ac[r, k, m] = Re(sum_g field[r, k, g] * integral[k, g, m])
        # => r_hat[r, k] = sum_g (A[k, g] * Re(field) + B[k, g] * Im(field))
        c_demod = np.empty((self.n_k, 4), dtype=np.complex128)
        for k in range(self.n_k):
            phi = 2.0 * np.pi * self.opd[k] / self.wave[k]
            design = np.column_stack([np.ones(4), np.cos(phi), np.sin(phi)])
            pinv = np.linalg.pinv(design)
            c_demod[k] = pinv[1] + 1j * pinv[2]
        # ac = field.real * integral.real - field.imag * integral.imag
        self.coeff_re = np.einsum("km,kgm->kg", c_demod, self.integral.real)  # complex (K, G)
        self.coeff_im = -np.einsum("km,kgm->kg", c_demod, self.integral.imag)  # complex (K, G)

    def evaluate_complex(self, params: np.ndarray, **kwargs) -> np.ndarray:
        field = self.optical.evaluate_complex(params, linewidth_fwhm_nm=0.0).reshape(5, self.n_k, self.order)
        return np.einsum("rkg,kg->rk", field.real, self.coeff_re) + np.einsum("rkg,kg->rk", field.imag, self.coeff_im)


def verify_model_consistency() -> dict:
    """Verify UnifiedCavityModel matches upstream frozen models to < 1e-14."""
    geom = pb.geometry()
    w = np.array([250.0, 266.0, 400.0, 532.0, 600.0])
    p4 = stack_meta("four")["nominal"]
    p5 = stack_meta("five")["nominal"]
    p5_zero_barc = p5.copy()
    p5_zero_barc[4] = 0.0
    p4_same_tilt = np.delete(p5, 4)

    m4_ii = UnifiedCavityModel(w, geom, stack="four", material="II")
    ref4_ii = pb.Model(w, geom, material="II")
    m5_ii = UnifiedCavityModel(w, geom, stack="five", material="II")
    m5_i = UnifiedCavityModel(w, geom, stack="five", material="I")
    ref5_i = barc_phys.Cavity(w, geom, stack="five")

    checks = {
        "four_II_vs_pmma_baseline": float(np.max(np.abs(
            m4_ii.evaluate_complex(p4, linewidth_fwhm_nm=0.05) - ref4_ii.evaluate_complex(p4, linewidth_fwhm_nm=0.05)
        ))),
        "five_I_vs_barc_Cavity": float(np.max(np.abs(
            m5_i.evaluate_complex(p5, linewidth_fwhm_nm=0.05) - ref5_i.evaluate_complex(p5, linewidth_fwhm_nm=0.05)
        ))),
        "five_II_zeroBARC_vs_four_II": float(np.max(np.abs(
            m5_ii.evaluate_complex(p5_zero_barc, linewidth_fwhm_nm=0.05) - m4_ii.evaluate_complex(p4_same_tilt, linewidth_fwhm_nm=0.05)
        ))),
    }
    # Also check IntegratedCavityGH linear formula equals explicit demodulate_mstep_gls
    ig = IntegratedCavityGH(w, geom, stack="five", material="II", linewidth_fwhm_nm=0.20, order=20)
    field = ig.optical.evaluate_complex(p5, linewidth_fwhm_nm=0.0).reshape(5, len(w), ig.order)
    ac = np.einsum("rkg,kgm->rkm", field, ig.integral).real
    r_gls = demodulate_mstep_gls(ac, ig.opd, ig.wave, np.ones((5, len(w))))
    checks["gh_linear_vs_gls"] = float(np.max(np.abs(ig.evaluate_complex(p5) - r_gls)))
    assert max(checks.values()) < 1e-13, f"Model consistency failed: {checks}"
    return checks


# ==================== Unified Forward Acquisition Simulator ====================


def _transform_fn(function, substitutions: dict[str, str], **scope):
    source = inspect.getsource(function)
    for old, new in substitutions.items():
        if old not in source:
            raise ValueError(f"Frozen source drift in {function.__name__}: missing {old!r}")
        source = source.replace(old, new)
    env = dict(function.__globals__)
    env.update(scope)
    exec(compile(source, f"<unified_adapter:{function.__name__}>", "exec"), env)
    return env[function.__name__]


def detector_params_unified(wave: np.ndarray, material: str, broad: bool = True):
    w = np.asarray(wave, dtype=float)
    if broad:
        return pb.detector(w, material)
    resp = cb4.responsivity_a_per_w(w, cb4.uv_si_qe(w))
    return resp, np.full_like(w, 10e-12), np.full_like(w, np.inf), np.full_like(w, 30e-12)


def per_detector_circuit_unified(frames: np.ndarray, wave: np.ndarray, dt: float, material: str, broad: bool = True):
    _, dark, shunt, cap = detector_params_unified(wave, material, broad)
    peaks = np.maximum(1.15 * np.max(frames, axis=(0, 2)) * cb4.Q_E / dt, 1e-12)
    by_det = [None] * len(wave)
    for d, c, r in sorted(set(zip(dark, cap, shunt))):
        mask = (dark == d) & (cap == c) & (shunt == r)
        ci = cb4.detector_circuit_params(
            "step", dt, 1.0, 24, float(peaks[mask].max()), i_dark_A=float(d), c_j_F=float(c)
        )
        shunt_e = np.sqrt(4.0 * pb.base.K_B * 298.15 / r * ci["b_eff_hz"]) * dt / cb4.Q_E if np.isfinite(r) else 0.0
        ci["sigma_tia_e"] = float(np.hypot(ci["sigma_tia_e"], shunt_e))
        for idx in np.flatnonzero(mask):
            by_det[idx] = ci
    return {k: np.asarray([item[k] for item in by_det]) for k in ("saturated", "e_well", "sigma_tia_e", "rf_ohm")}


@lru_cache(maxsize=16)
def _build_acquire_fn(stack: str, material: str, broad: bool):
    n_p = 8 if stack == "four" else 9
    subs = {
        "    if p_true.shape[0] == 7:": f"    n_params = {n_p}\n    if p_true.shape[0] == n_params - 1:",
        "    elif p_true.shape[0] == 8:": "    elif p_true.shape[0] == n_params:",
        "theta_eff[7]": "theta_eff[-1]",
        "theta_eff[:7]": "theta_eff[:-1]",
        "responsivity_a_per_w(w_nom, uv_si_qe(w_nom))": "get_detector(w_nom)[0]",
        "responsivity_a_per_w(w_true, uv_si_qe(w_true))": "get_detector(w_true)[0]",
        'circuit = detector_circuit_params("step", dt_step, 1.0, 24, max(i_peak_A, 1e-12))':
            "circuit = actual_circuits(frames_e, w_true, dt_step)",
        'if circuit["saturated"]:': 'if np.any(circuit["saturated"]):',
        "dark_e = 10e-12 * scale_e": "dark_e = get_detector(w_true)[1][None, :, None] * scale_e",
        'lsb = circuit["e_well"] / (2 ** 24)': 'lsb = circuit["e_well"][None, :, None] / (2 ** 24)',
        'rng.normal(0.0, circuit["sigma_tia_e"], frames_e.shape)':
            'rng.normal(0.0, circuit["sigma_tia_e"][None, :, None], frames_e.shape)',
        'analog >= circuit["e_well"]': 'analog >= circuit["e_well"][None, :, None]',
        'dc_est_e + dark_e + circuit["sigma_tia_e"] ** 2 + (lsb ** 2) / 12.0':
            'dc_est_e + dark_e[..., 0] + circuit["sigma_tia_e"] ** 2 + (lsb[..., 0] ** 2) / 12.0',
        "u_e = (w_true - 400.0) / 200.0": "u_e = (np.minimum(w_true, 600.0) - 400.0) / 200.0",
        "color_w = ((w_true - 400.0) / 200.0)[:, None]":
            "color_w = ((np.minimum(w_true, 600.0) - 400.0) / 200.0)[:, None]",
    }
    return _transform_fn(
        v4_solver.simulate_pzt_acquisition_v4,
        subs,
        ComplexCavityModel8P=partial(UnifiedCavityModel, stack=stack, material=material),
        get_detector=partial(detector_params_unified, material=material, broad=broad),
        actual_circuits=partial(per_detector_circuit_unified, material=material, broad=broad),
        c79_refractive_index=pb.glass_ii if material == "II" else cb4.c79_refractive_index,
        c79_group_index=partial(pb.group_index, material=material),
        rf_slab_effective_reflection=partial(pb.window_reflection, material=material),
    )


def simulate_acquisition_unified(
    wave_nm: np.ndarray,
    theta_true: np.ndarray,
    *,
    stack: str = "four",
    material: str = "II",
    broad: bool = True,
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    seed: int = 0,
    delta_T_K: float = 0.0,
    zero_noise: bool = False,
    include_rf_top: bool = True,
    grid_refine: int = 1,
    **overrides,
) -> dict:
    fn = _build_acquire_fn(stack, material, broad)
    opts = dict(TIER1_CLOSED_PZT)
    if zero_noise:
        opts.update(
            pzt_scale_err=0.0,
            pzt_jitter_nm=0.0,
            pzt_hyst_rel=0.0,
            pzt_creep_nm=0.0,
            use_monitor=False,
            lamp_fluct_rms=0.0,
            b1b_tier=0,
            e2_tier=0,
            b3_tier=0,
            d1_tier=0,
            b2_tier=0,
        )
    opts["include_rf_top"] = include_rf_top
    opts["linewidth_fwhm_nm"] = linewidth_fwhm_nm
    opts["delta_T_K"] = delta_T_K
    opts["zero_noise"] = zero_noise
    opts["seed"] = seed
    opts["grid_refine"] = grid_refine
    opts.update(overrides)
    return fn(np.asarray(wave_nm, float), np.asarray(theta_true, float), pb.geometry(), pb.radiometry(), **opts)


# ==================== Unified Blind 8P / 9P Solver (Exact GH-20 Local Polish) ====================


def _build_profile_fn():
    subs = {
        "    n_L: int = 1600,": "    scale: np.ndarray,\n    n_L: int = 1600,",
        "upper[7]": "upper[-1]",
        "lower[7]": "lower[-1]",
        "seeds.append((e0, p0 / SCALE_8P))": "seeds.append((e0, p0 / scale))",
    }
    return _transform_fn(v4_solver._roi0_and_tilt_scan_seeds, subs)


_PROFILE_FN = _build_profile_fn()


def _select_best_converged(runs: list[dict], key: str) -> tuple[dict, bool]:
    conv = [r for r in runs if r["success"]]
    if conv:
        return min(conv, key=lambda r: r[key]), False
    return min(runs, key=lambda r: r[key]), True


def solve_map_with_prior(
    wave_nm: np.ndarray,
    r_hat: np.ndarray,
    sigma_r: np.ndarray,
    wls_starts_native: list[list[float]],
    best_wls_native: list[float],
    prior_center_nm: np.ndarray,
    prior_sigma_nm: float,
    *,
    stack: str = "four",
    material: str = "II",
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    gh_order: int = 20,
    use_gh_exact: bool = True,
) -> dict:
    """Strictly blind MAP local optimization given prior center and sigma, using exact GH-20 forward model."""
    meta = stack_meta(stack)
    lo, hi, scale = meta["lo"], meta["hi"], meta["scale"]
    bounds = (lo / scale, hi / scale)
    geom = pb.geometry()
    dl_arr = np.broadcast_to(np.asarray(linewidth_fwhm_nm, dtype=float), np.asarray(wave_nm).shape)
    model_fast = UnifiedCavityModel(wave_nm, geom, stack=stack, material=material)
    forward = (
        IntegratedCavityGH(wave_nm, geom, stack=stack, material=material, linewidth_fwhm_nm=dl_arr, order=gh_order)
        if use_gh_exact
        else model_fast
    )

    inv_sig_stat = 1.0 / np.maximum(sigma_r, 1e-12)
    w_norm = inv_sig_stat / np.median(inv_sig_stat)
    inv_sig_floor = 1.0 / np.hypot(sigma_r, 0.01)

    prior_arr = np.asarray(prior_center_nm, dtype=float)
    p_clip = np.clip(prior_arr, lo[3:-1] + 0.01, hi[3:-1] - 0.01)

    starts: list[tuple[str, np.ndarray]] = [("WLS", np.asarray(p, float) / scale) for p in wls_starts_native[:3]]
    x_wls_p = np.asarray(best_wls_native, dtype=float).copy()
    x_wls_p[3:-1] = p_clip
    starts.append(("WLS+prior", x_wls_p / scale))

    p_scan = _PROFILE_FN(
        model_fast,
        r_hat,
        w_norm,
        lo,
        hi,
        p_clip[None, :],
        dl_arr,
        "Gaussian",
        scale=scale,
        n_L=1600,
        n_dz=1600,
        n_pick_L=10,
        n_tilt_eval=6,
    )
    for _, xs in p_scan[:2]:
        starts.append(("prior_profile", xs))

    def resid_map(x_s: np.ndarray) -> np.ndarray:
        p = x_s * scale
        pred = forward.evaluate_complex(p, linewidth_fwhm_nm=dl_arr)
        diff = (pred - r_hat) * inv_sig_floor
        prior_res = (p[3:-1] - prior_arr) / float(prior_sigma_nm)
        return np.concatenate([diff.real.ravel(), diff.imag.ravel(), prior_res])

    runs = []
    for src, x0 in starts:
        fit = least_squares(resid_map, x0, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10)
        runs.append(
            {
                "source": src,
                "parameters": (fit.x * scale).tolist(),
                "chi2": float(np.sum(fit.fun ** 2)),
                "rmse": float(np.sqrt(np.mean(fit.fun ** 2))),
                "success": bool(fit.success),
                "status": int(fit.status),
                "nfev": int(fit.nfev),
            }
        )
    best, fb = _select_best_converged(runs, "chi2")
    return {
        "parameters": best["parameters"],
        "chi2": best["chi2"],
        "rmse": best["rmse"],
        "success": best["success"],
        "status": best["status"],
        "used_fallback": fb,
        "source": best["source"],
        "candidates": runs,
    }


def solve_blind_unified(
    wave_nm: np.ndarray,
    r_hat: np.ndarray,
    sigma_r: np.ndarray,
    *,
    stack: str = "four",
    material: str = "II",
    linewidth_fwhm_nm: float | np.ndarray = 0.05,
    prior_specs: dict[str, tuple[np.ndarray, float]] | None = None,
    gh_order: int = 20,
    run_exact_gh_polish: bool = True,
    zero_noise_closure: bool = False,
) -> dict:
    """
    Strictly blind 8P (4-layer) or 9P (5-layer BARC) solver:
      1) Global ROI-0 + tilt profile seeding + 8D/9D DE + multi-start WLS using matched linewidth analytical envelope.
      2) Exact GH-20 spectral-integral PZT forward model local refinement for A00_gh, OLS_gh, A01, and all MAP prior regimes.
    """
    t0 = time.perf_counter()
    meta = stack_meta(stack)
    lo, hi, scale = meta["lo"], meta["hi"], meta["scale"]
    n_p, n_f = meta["n_params"], meta["n_films"]
    bounds = (lo / scale, hi / scale)
    geom = pb.geometry()

    w = np.asarray(wave_nm, dtype=float)
    dl_arr = np.broadcast_to(np.asarray(linewidth_fwhm_nm, dtype=float), w.shape).copy()

    model_fast = UnifiedCavityModel(w, geom, stack=stack, material=material)
    model_gh = (
        IntegratedCavityGH(w, geom, stack=stack, material=material, linewidth_fwhm_nm=dl_arr, order=gh_order)
        if run_exact_gh_polish
        else model_fast
    )

    inv_sig_stat = 1.0 / np.maximum(sigma_r, 1e-12)
    w_norm = inv_sig_stat / np.median(inv_sig_stat)
    inv_sig_floor = 1.0 / np.hypot(sigma_r, 0.01)

    def resid_wls_fast(x_s: np.ndarray) -> np.ndarray:
        diff = (model_fast.evaluate_complex(x_s * scale, linewidth_fwhm_nm=dl_arr) - r_hat) * w_norm
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def energy_wls_fast(x_s: np.ndarray) -> float:
        r = resid_wls_fast(x_s)
        return float(np.mean(r * r))

    n_lhs = 48 if stack == "four" else 64
    films_lhs = qmc.scale(qmc.LatinHypercube(d=n_f, seed=DE_SEED).random(n_lhs), lo[3:-1], hi[3:-1])
    profile_scored = _PROFILE_FN(
        model_fast, r_hat, w_norm, lo, hi, films_lhs, dl_arr, "Gaussian", scale=scale
    )
    profile_seeds = [x_s for _, x_s in profile_scored]

    rng_init = np.random.default_rng(DE_SEED)
    population = rng_init.uniform(lo / scale, hi / scale, (DE_POP, n_p))
    n_inject = min(len(profile_seeds), DE_POP // 2)
    population[:n_inject] = profile_seeds[:n_inject]

    de_res = differential_evolution(
        energy_wls_fast,
        list(zip(lo / scale, hi / scale)),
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
    init_rms = [float(np.sqrt(np.mean(resid_wls_fast(x) ** 2))) for _, x in candidates]
    ordered = sorted(zip(candidates, init_rms), key=lambda row: row[1])
    best_de = next(r for r in ordered if r[0][0] == "de")
    best_prof = next(r for r in ordered if r[0][0] == "profile")

    selected = []
    used_bins = set()
    for (src, cand), _ in [best_de, best_prof, *ordered]:
        key = (round(float(cand[0] * scale[0]), 2), round(float(cand[-1] * scale[-1]), 2))
        if key in used_bins and not (len(selected) == 1 and src == "profile"):
            continue
        used_bins.add(key)
        selected.append((src, cand))
        if len(selected) == LOCAL_LIMIT:
            break

    # Stage 1 local WLS (fast analytical) to rank basins
    wls_runs = []
    for src, x0 in selected:
        fit = least_squares(resid_wls_fast, x0, bounds=bounds, max_nfev=250, ftol=1e-10, xtol=1e-10, gtol=1e-10)
        wls_runs.append(
            {
                "source": src,
                "parameters": (fit.x * scale).tolist(),
                "rmse": float(np.sqrt(np.mean(fit.fun ** 2))),
                "chi2": float(np.sum(fit.fun ** 2)),
                "success": bool(fit.success),
                "status": int(fit.status),
            }
        )
    wls_sorted = sorted(wls_runs, key=lambda r: r["rmse"])
    best_wls_fast, wls_fast_fb = _select_best_converged(wls_runs, "rmse")

    # Stage 2: Exact GH-20 spectral-integral local polish for WLS (A00), OLS, A01, and MAP regimes
    def resid_gh(x_s: np.ndarray, weight) -> np.ndarray:
        pred = model_gh.evaluate_complex(x_s * scale, linewidth_fwhm_nm=dl_arr)
        diff = (pred - r_hat) * weight
        return np.concatenate([diff.real.ravel(), diff.imag.ravel()])

    def run_local(starts_list, weight, metric="chi2", tol=1e-10):
        runs = []
        for src, x0 in starts_list:
            fit = least_squares(
                resid_gh, x0, args=(weight,), bounds=bounds, max_nfev=250, ftol=tol, xtol=tol, gtol=tol
            )
            runs.append(
                {
                    "source": src,
                    "parameters": (fit.x * scale).tolist(),
                    "rmse": float(np.sqrt(np.mean(fit.fun ** 2))),
                    "chi2": float(np.sum(fit.fun ** 2)),
                    "success": bool(fit.success),
                    "status": int(fit.status),
                    "nfev": int(fit.nfev),
                }
            )
        best, fb = _select_best_converged(runs, metric)
        return best, fb, runs

    if zero_noise_closure:
        # Polish top 6 WLS basins with tight tolerance 1e-13 on exact GH-20 model
        starts_cl = [(r["source"], np.asarray(r["parameters"]) / scale) for r in wls_sorted[:6]]
        best_cl, cl_fb, cl_runs = run_local(starts_cl, w_norm, metric="rmse", tol=1e-13)
        return {
            "closure": {**best_cl, "used_fallback": cl_fb},
            "analytic_best": {**best_wls_fast, "used_fallback": wls_fast_fb},
            "closure_runs": cl_runs,
            "de_nfev": int(de_res.nfev),
            "de_nit": int(de_res.nit),
            "seconds": time.perf_counter() - t0,
        }

    # Polish top 4 WLS basins on exact GH-20
    wls_top4_starts = [(r["source"], np.asarray(r["parameters"]) / scale) for r in wls_sorted[:4]]
    best_a00, a00_fb, a00_runs = run_local(wls_top4_starts, w_norm, metric="rmse")
    a00_sorted = sorted(a00_runs, key=lambda r: r["rmse"])

    # OLS on exact GH-20
    ols_starts = [("WLS_gh", np.asarray(r["parameters"]) / scale) for r in a00_sorted[:4]]
    best_ols, ols_fb, _ = run_local(ols_starts, 1.0, metric="rmse")

    # A01 (0.01 model floor, no prior) on exact GH-20
    a01_starts = [*ols_starts, ("OLS_gh", np.asarray(best_ols["parameters"]) / scale)]
    best_a01, a01_fb, a01_runs = run_local(a01_starts, inv_sig_floor, metric="chi2")

    wls_starts_native = [r["parameters"] for r in a00_sorted]
    out = {
        "A00": {**best_a00, "used_fallback": a00_fb},
        "A00_analytic": {**best_wls_fast, "used_fallback": wls_fast_fb},
        "OLS": {**best_ols, "used_fallback": ols_fb},
        "A01": {**best_a01, "used_fallback": a01_fb},
        "wls_sorted_native": wls_starts_native,
        "de_audit": {
            "de_nfev": int(de_res.nfev),
            "de_nit": int(de_res.nit),
            "de_success": bool(de_res.success),
            "n_selected_starts": len(selected),
        },
        "regimes": {},
    }
    out["regimes"]["A01"] = out["A01"]

    if prior_specs:
        for reg_name, (p_center, p_sigma) in prior_specs.items():
            out["regimes"][reg_name] = solve_map_with_prior(
                w,
                r_hat,
                sigma_r,
                wls_starts_native,
                best_a00["parameters"],
                np.asarray(p_center, dtype=float),
                float(p_sigma),
                stack=stack,
                material=material,
                linewidth_fwhm_nm=dl_arr,
                gh_order=gh_order,
                use_gh_exact=run_exact_gh_polish,
            )

    out["seconds"] = time.perf_counter() - t0
    return out


# ==================== Unified Scoring & Summary (v4_geom + no_bound_hit + v4_geom_nobhit) ====================


def score_single_estimate(
    theta_est: np.ndarray,
    theta_true: np.ndarray,
    *,
    stack: str,
    solver_success: bool,
    used_fallback: bool = False,
    saturation_count: int = 0,
    objective_val: float = np.nan,
) -> dict:
    meta = stack_meta(stack)
    lo, hi, unit, params, layers = meta["lo"], meta["hi"], meta["unit"], meta["params"], meta["layers"]
    est = np.asarray(theta_est, dtype=float)
    truth = np.asarray(theta_true, dtype=float)
    assert len(est) == len(truth) == len(lo)

    err = (est - truth) * unit
    abs_err = np.abs(err)

    centers = np.asarray(pb.geometry()["centers_nm"], dtype=float)
    local_roi = err[0] + centers @ (np.tan(np.deg2rad(est[1:3])) - np.tan(np.deg2rad(truth[1:3])))
    roi_max_nm = float(np.max(np.abs(local_roi)))

    film_dist = np.minimum(np.abs(est[3:-1] - lo[3:-1]), np.abs(est[3:-1] - hi[3:-1]))
    film_bound_hits = film_dist <= BOUNDARY_TOL_NM
    film_bound_hit = bool(np.any(film_bound_hits))
    no_bound_hit = not film_bound_hit

    ok = bool(solver_success and (not used_fallback) and (saturation_count == 0) and np.all(np.isfinite(est)))
    fringe_skip = bool(abs_err[0] > FRINGE_SKIP_NM)

    v4_geom = bool(ok and (not fringe_skip) and (abs_err[0] < 1.0) and (abs_err[1] < 0.002) and (abs_err[2] < 0.002))
    v4_geom_nobhit = bool(v4_geom and no_bound_hit)
    roi_geom_1nm = bool(ok and (not fringe_skip) and (roi_max_nm < 1.0))

    max_film_err = float(np.max(abs_err[3:-1]))

    row = {
        "solver_success": ok,
        "used_fallback": bool(used_fallback),
        "saturation_count": int(saturation_count),
        "objective": float(objective_val) if np.isfinite(objective_val) else None,
        "fringe_skip": fringe_skip,
        "film_bound_hit": film_bound_hit,
        "no_bound_hit": bool(ok and no_bound_hit),
        "v4_geom": v4_geom,
        "v4_geom_nobhit": v4_geom_nobhit,
        "roi_geom_1nm": roi_geom_1nm,
        "roi_max_nm": roi_max_nm,
        "abs_gap_nm": float(abs_err[0]),
        "abs_beta_max_deg": float(max(abs_err[1], abs_err[2])),
        "max_film_err_nm": max_film_err,
        "abs_dz_arm_nm": float(abs_err[-1]),
    }
    for pname, sv, av in zip(params, err, abs_err):
        row[f"signed_{pname}"] = float(sv)
        row[f"abs_{pname}"] = float(av)
    for lname, bh in zip(layers, film_bound_hits):
        row[f"bound_hit_{lname}"] = bool(bh)

    for thr, tag in ((1.0, "1p0"), (1.5, "1p5"), (2.0, "2p0"), (5.0, "5p0")):
        all_f = bool(ok and (not fringe_skip) and no_bound_hit and (max_film_err < thr))
        row[f"all_film_lt_{tag}nm"] = all_f
        row[f"joint_v4_lt_{tag}nm"] = bool(v4_geom and all_f)
    return row


def summarize_scored_rows(rows: list[dict], group_keys: tuple[str, ...], stack: str = "four") -> list[dict]:
    meta = stack_meta(stack)
    layers = meta["layers"]
    rate_cols = [
        "solver_success",
        "v4_geom",
        "no_bound_hit",
        "v4_geom_nobhit",
        "fringe_skip",
        "roi_geom_1nm",
        "all_film_lt_1p0nm",
        "all_film_lt_1p5nm",
        "all_film_lt_2p0nm",
        "all_film_lt_5p0nm",
        "joint_v4_lt_1p0nm",
        "joint_v4_lt_1p5nm",
        "joint_v4_lt_2p0nm",
        "joint_v4_lt_5p0nm",
    ]
    groups: dict[tuple, list[dict]] = {}
    for r in rows:
        gk = tuple(r[k] for k in group_keys)
        groups.setdefault(gk, []).append(r)

    summary = []
    for gk, grp in groups.items():
        n = len(grp)
        rec = dict(zip(group_keys, gk))
        rec["n"] = n
        for col in rate_cols:
            k = int(sum(bool(r[col]) for r in grp))
            lo_ci, hi_ci = cb4.wilson_ci_95(k, n)
            rec[f"{col}_k"] = k
            rec[f"{col}_rate"] = k / n
            rec[f"{col}_ci_lo"] = lo_ci
            rec[f"{col}_ci_hi"] = hi_ci
        for mcol, prefix in (
            ("abs_gap_nm", "gap_nm"),
            ("abs_beta_max_deg", "beta_max_deg"),
            ("max_film_err_nm", "max_film_nm"),
            ("roi_max_nm", "roi_max_nm"),
            ("abs_dz_arm_nm", "dz_arm_nm"),
        ):
            vals = np.array([r[mcol] for r in grp], dtype=float)
            rec[f"{prefix}_median"] = float(np.median(vals))
            rec[f"{prefix}_q95"] = float(np.quantile(vals, 0.95))
            rec[f"{prefix}_max"] = float(np.max(vals))
        for lname in layers:
            vals = np.array([r[f"abs_{lname}_nm"] for r in grp], dtype=float)
            rec[f"{lname}_nm_median"] = float(np.median(vals))
            rec[f"{lname}_nm_q95"] = float(np.quantile(vals, 0.95))
        summary.append(rec)
    return summary


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    snap = snapshot_frozen_inputs(OUT_DIR / "frozen_input_hashes.json", phase="before")
    chk = verify_model_consistency()
    print("Frozen inputs snapshotted:", snap["count"])
    print("Model consistency checks:", json.dumps(chk, indent=2))
