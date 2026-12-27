"""Shared configuration, frozen baseline loaders, material dispersion, and utilities
for the 405-905 nm Optiland 0.6.1 3D optomechanical and tolerance model (v1).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

from runtime_lock import bootstrap, pin_site

bootstrap()

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

CODE_DIR = Path(__file__).resolve().parent
ROOT = CODE_DIR.parents[2]
ANALYSIS_ROOT = CODE_DIR.parent
RESULTS_ROOT = ANALYSIS_ROOT.parent / "04_results_and_datasets"
OUT_DIR = RESULTS_ROOT / CODE_DIR.name
FIG_DIR = OUT_DIR / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Read-only reference directories (NEVER modify)
V5_CODE_DIR = ANALYSIS_ROOT / "sparse_wavelength_twoarm_optiland_20261215_v5"
V5_OUT_DIR = RESULTS_ROOT / "sparse_wavelength_twoarm_optiland_20261215_v5"
STAGE_B_INPUTS_DIR = RESULTS_ROOT / "visnir_stage_b_screening_20261223_v2" / "inputs"

FROZEN_BASELINE_DIRS = [
    "work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5",
    "work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5",
    "work/04_results_and_datasets/visnir_stage_b_screening_20261223_v2/inputs",
]

# Reuse verified Optiland 0.6.1 runtime and read-only helper modules (no writes to them)
FTS_V2 = "external_fts_high_throughput_optiland_20261208_v2"
FTS_V3 = "external_fts_high_throughput_optiland_20261208_v3"
SPS_V2 = "sparse_wavelength_phase_shift_20261211_v2"
OPTILAND_SITE = RESULTS_ROOT / FTS_V2 / "runtime" / "site-packages"

for _p in (OPTILAND_SITE, ANALYSIS_ROOT / FTS_V2, ANALYSIS_ROOT / SPS_V2, ANALYSIS_ROOT / FTS_V3):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

pin_site()

from importlib.metadata import version as _pkg_version

assert _pkg_version("optiland") == "0.6.1", f"Expected optiland 0.6.1, got {_pkg_version('optiland')}"

import numpy as np
import pandas as pd
import optiland_primitives as op
import kohler_illuminator_optiland as ko
import common_baseline as cb

# Wavelength sets (nm): strict zero-UV 405-905 nm all-silicon band
K10_GRATING = np.array([406.0, 409.0, 414.0, 464.0, 475.0, 659.0, 670.0, 890.0, 894.0, 898.0], dtype=float)
K8_LASER = np.array([413.0, 445.0, 488.0, 515.0, 638.0, 685.0, 808.0, 905.0], dtype=float)
W18 = np.unique(np.concatenate([K10_GRATING, K8_LASER]))
W_BOUNDARY = np.array([400.0, 905.0], dtype=float)
W_ALL = np.unique(np.concatenate([W18, W_BOUNDARY]))

assert len(K10_GRATING) == 10
assert len(K8_LASER) == 8
assert len(W18) == 18

NA_NOMINAL = 0.0125
NA_MARGIN = 0.0150
NA_LIST = (NA_NOMINAL, NA_MARGIN)

ROI_CENTERS_MM = np.array(ko.ROI_CENTERS_MM, dtype=float)
ROI_RADIUS_MM = 0.100  # 200 um core diameter

# Corning HPFS 7980 fused silica CTE (prompt-specified 0.55e-6 /K)
CTE_FS7980_PER_K = 0.55e-6


def n_fs7980(wave_nm: float | np.ndarray) -> float | np.ndarray:
    """Corning HPFS 7980 fused silica Sellmeier refractive index (valid across 200-1100 nm)."""
    val = cb.c79_refractive_index(np.asarray(wave_nm, dtype=float))
    return float(val) if np.ndim(wave_nm) == 0 else val


def dn_dt_fs7980_ppm_per_k(wave_nm: float | np.ndarray) -> float | np.ndarray:
    """Corning HPFS 7980 thermo-optic coefficient dn/dT in 1e-6 /K (ppm/K)."""
    w = np.asarray(wave_nm, dtype=float)
    x = (1000.0 / w) ** 2
    val = 9.390590 + 0.235290 * x - 0.001318560 * (x ** 2) + 0.000302887 * (x ** 3)
    return float(val) if np.ndim(wave_nm) == 0 else val


def mirror_reflectance_ag(wave_nm: float | np.ndarray) -> float | np.ndarray:
    """Representative protected-silver (Thorlabs P01 class) mirror reflectance across 400-950 nm."""
    knots_w = np.array([400.0, 405.0, 420.0, 450.0, 500.0, 550.0, 650.0, 750.0, 850.0, 905.0, 950.0])
    knots_r = np.array([0.920, 0.932, 0.950, 0.966, 0.975, 0.978, 0.980, 0.981, 0.982, 0.982, 0.982])
    val = np.interp(np.asarray(wave_nm, dtype=float), knots_w, knots_r)
    return float(val) if np.ndim(wave_nm) == 0 else val


def mirror_reflectance_al(wave_nm: float | np.ndarray) -> float | np.ndarray:
    """Representative broadband UV/Vis/NIR MgF2-protected Al reflectance (showing ~820 nm interband dip)."""
    knots_w = np.array([400.0, 450.0, 500.0, 600.0, 700.0, 780.0, 820.0, 860.0, 905.0, 950.0])
    knots_r = np.array([0.910, 0.912, 0.910, 0.900, 0.885, 0.862, 0.855, 0.875, 0.892, 0.905])
    val = np.interp(np.asarray(wave_nm, dtype=float), knots_w, knots_r)
    return float(val) if np.ndim(wave_nm) == 0 else val


def bs_cube_split_table(wave_nm: float | np.ndarray, mode: str) -> tuple[np.ndarray | float, np.ndarray | float]:
    """Return (R_bs, T_bs) power coefficients for broadband 405-905 nm 50:50 cube beamsplitter.

    Modes:
      - 'Metal': broadband hybrid Inconel/Ag neutral 50:50 cube (R~0.39, T~0.39, ~22% absorption)
      - 'Diel': broadband 400-1000 nm dielectric non-polarizing 50:50 cube (R~0.47, T~0.47, ~6% loss)
      - 'AR005': dielectric cube + 0.5% broadband AR faces (same split as Diel, AR=99.5% per face)
      - 'Bare': dielectric split with uncoated Fresnel faces
    """
    w = np.asarray(wave_nm, dtype=float)
    if mode == "Metal":
        knots_w = np.array([400.0, 450.0, 550.0, 700.0, 850.0, 910.0])
        r_vals = np.interp(w, knots_w, [0.375, 0.385, 0.390, 0.388, 0.385, 0.382])
        t_vals = np.interp(w, knots_w, [0.375, 0.385, 0.390, 0.388, 0.385, 0.382])
    else:
        knots_w = np.array([400.0, 450.0, 550.0, 700.0, 850.0, 910.0])
        r_vals = np.interp(w, knots_w, [0.460, 0.470, 0.475, 0.475, 0.470, 0.465])
        t_vals = np.interp(w, knots_w, [0.460, 0.470, 0.475, 0.475, 0.470, 0.465])
    if np.ndim(wave_nm) == 0:
        return float(r_vals), float(t_vals)
    return r_vals, t_vals


def ar_face_transmittance(mode: str) -> float:
    """Single air-glass face transmittance for broadband 405-905 nm AR coatings."""
    if mode == "Metal":
        return 0.990   # 1.0% BBAR fallback
    if mode in ("Diel", "AR005"):
        return 0.995   # 0.5% BBAR (405-905 nm)
    return 1.0         # Bare mode computes exact Fresnel per ray


def sha256_file(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, obj: object) -> None:
    def _default(x):
        if isinstance(x, np.ndarray):
            return x.tolist()
        if isinstance(x, (np.floating,)):
            return float(x)
        if isinstance(x, (np.integer,)):
            return int(x)
        if isinstance(x, (np.bool_,)):
            return bool(x)
        if isinstance(x, Path):
            return x.as_posix()
        raise TypeError(f"Not JSON serializable: {type(x)}")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=_default) + "\n", encoding="utf-8")


def load_kohler_base_geom() -> dict[str, np.ndarray]:
    g = read_json(RESULTS_ROOT / FTS_V2 / "kohler_verification.json")["geometry"]
    return {k: np.array(v, dtype=float) for k, v in g.items()}


def load_filter_405nm() -> pd.DataFrame:
    return pd.read_csv(STAGE_B_INPUTS_DIR / "filter_405nm_od5_table.csv")


def load_sources_4b() -> pd.DataFrame:
    return pd.read_csv(STAGE_B_INPUTS_DIR / "sources_4b_radiance_table.csv")


def load_hardware_4b() -> dict:
    return read_json(STAGE_B_INPUTS_DIR / "hardware_4b_spectrometer.json")


def load_hardware_5a() -> dict:
    return read_json(STAGE_B_INPUTS_DIR / "hardware_5a_cw_frontends.json")


def load_uv_verification() -> dict:
    return read_json(STAGE_B_INPUTS_DIR / "uv_405nm_od5_verification.json")


def load_lsf_4b_table() -> pd.DataFrame:
    return pd.read_csv(STAGE_B_INPUTS_DIR / "calibration_4b_lsf_table.csv")


def scan_frozen_baselines() -> dict:
    snap = {}
    for rel_dir in FROZEN_BASELINE_DIRS:
        p = ROOT / rel_dir
        files = {}
        for f in sorted(p.rglob("*")):
            if f.is_file():
                rel = f.relative_to(ROOT).as_posix()
                files[rel] = {"sha256": sha256_file(f), "size_bytes": f.stat().st_size}
        snap[rel_dir] = {"file_count": len(files), "files": files}
    return snap


if __name__ == "__main__":
    print("W18:", W18.tolist())
    print("n_fs7980(406, 550, 659, 905):", [round(n_fs7980(w), 6) for w in (406, 550, 659, 905)])
    print("dn/dT ppm/K (406, 659, 905):", [round(dn_dt_fs7980_ppm_per_k(w), 4) for w in (406, 659, 905)])
    print("R_Ag(406, 659, 905):", [round(mirror_reflectance_ag(w), 4) for w in (406, 659, 905)])
