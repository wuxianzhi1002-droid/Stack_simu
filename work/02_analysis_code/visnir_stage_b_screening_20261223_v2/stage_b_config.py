"""Stage B public configuration, frozen-baseline audit, and shared utility helpers.

Strictly read-only with respect to all historical directories and shared Wiki registries.
Contains NO truth values, NO observer analytical calibration functions, and NO private seeds.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import os
import platform
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
for _var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ[_var] = "1"

import numpy as np
import scipy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TAG = HERE.name
OUT = ROOT / "work/04_results_and_datasets" / TAG
if os.environ.get("STAGE_B_V2_DEVELOPMENT") == "1":
    OUT = OUT / "development"
INPUTS_DIR = OUT / "inputs"
VAULT_DIR = OUT / "private_truth_vault"
OBS_DIR = OUT / "observations"
FIT_DIR = OUT / "fits"
FIG_DIR = OUT / "figures"
REPORT_PATH = ROOT / "wiki/04_Experiments/VisNIR_vs_5aK8_StageB_Screening_20261223_v2.md"

# Read-only historical directories (NEVER modify)
OLD_CODE = ROOT / "work/02_analysis_code/visnir_prior_commercial_laser_20261221_v1"
OLD_OUT = ROOT / "work/04_results_and_datasets/visnir_prior_commercial_laser_20261221_v1"
V1_CODE = ROOT / "work/02_analysis_code/visnir_zero_uv_tier0_remediation_20261221_v1"
V1_OUT = ROOT / "work/04_results_and_datasets/visnir_zero_uv_tier0_remediation_20261221_v1"
V2_CODE = ROOT / "work/02_analysis_code/visnir_zero_uv_tier0_v2_20261222"
V2_OUT = ROOT / "work/04_results_and_datasets/visnir_zero_uv_tier0_v2_20261222"
V4_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4"

# Add read-only upstream optical model path
if str(OLD_CODE) not in sys.path:
    sys.path.insert(0, str(OLD_CODE))

from common_unified import (  # noqa: E402
    BOUNDS_HI_4 as HI,
    BOUNDS_LO_4 as LO,
    RECIPES_4,
    SCALE_8P as SCALE,
    UnifiedCavityModel,
    cb4,
    pb,
)

# Frozen historical manifest SHA-256 anchors
HISTORICAL_MANIFESTS = {
    "old": (
        OLD_OUT / "manifest_sha256.json",
        "1a3077a3e74e054fcacccb0807405c1dee0b624ec9d3dc88b501a937fb62f5f1",
        942,
    ),
    "a_v1": (
        V1_OUT / "manifest_sha256.json",
        "89e6bf80daebfa14c7a93ea9587e61cb1ca277ec4588f7556ade4c29bf61d1ba",
        473,
    ),
    "a_v2": (
        V2_OUT / "manifest_sha256.json",
        "30401131ec9a3b6cf8108e60888640318b6628b86a1b5c7746d9eae53b7aab72",
        396,
    ),
}
STAGE_B_V1_OUT = ROOT / "work/04_results_and_datasets/visnir_stage_b_screening_20261222_v1"
HISTORICAL_MANIFESTS["b_v1"] = (
    STAGE_B_V1_OUT / "manifest_sha256.json",
    "f1488d8bdb9602566a2d471c66d19178a91e477378bf40241ecae188e158afe4", 4079,
)
SHARED_WIKI_REGISTRY = (
    "wiki/04_Experiments/VisNIR_vs_5aK8_StageB_Screening_20261222_v1_Audit_Errata_20261223.md",
    "wiki/log.md",
    "wiki/sources.md",
    "wiki/05_CodeNotes/Analysis_Code_Function_Index.md",
)

# Physical constants & public geometry
GEOM = pb.geometry()
Q_E = float(cb4.Q_E)
H_PLANCK = 6.62607015e-34
C_LIGHT = 299792458.0
K_B = 1.380649e-23
NOMINAL = np.r_[100.0, 0.0, 0.0, RECIPES_4[0], 0.0]
PARAM_NAMES = (
    "L0_um",
    "beta_x_deg",
    "beta_y_deg",
    "PMMA_nm",
    "PSS_nm",
    "SOC_nm",
    "TiO2_nm",
    "dz_arm_um",
)
NPZ_WHITELIST_FIELDS = frozenset(
    {"wave_nm", "r_hat", "sigma_r", "frames_e", "opd_nom_nm", "cross_cal_e"}
)

# Route wavelength designs (Zero-UV 405 nm / OD 5 unified policy)
WAVELENGTHS = {
    "4b_K10": np.array(
        [406.0, 409.0, 414.0, 464.0, 475.0, 659.0, 670.0, 890.0, 894.0, 898.0],
        dtype=float,
    ),
    "5a_K8_margin": np.array(
        [413.0, 445.0, 488.0, 515.0, 638.0, 685.0, 808.0, 905.0],
        dtype=float,
    ),
    "same8": np.array(
        [413.0, 450.0, 515.0, 638.0, 660.0, 685.0, 808.0, 850.0],
        dtype=float,
    ),
}

# Solver public protocol constants
SOLVER_MASTER_SEED = 2026122203
A01_MODEL_FLOOR = 0.01
PRIOR_P2P0_SIGMA_NM = 2.0
WALL_TIME_S = 1.0
DRIFT_PIVOT_NM = 650.0
DRIFT_SCALE_EDGE_NM = (405.0, 905.0)
ROI_RADIUS_UM = 100.0
ROI_AREA_M2 = float(np.pi * (ROI_RADIUS_UM * 1e-6) ** 2)
NA_SAMPLE = 0.0125

# Hard gates (frozen from protocol_stage_b_frozen.json)
GATE_CENTER_GAP_NM = 1.0
GATE_MAX_TILT_DEG = 0.002
GATE_FILM_BOUND_MARGIN_NM = 0.05
GATE_MAX_5ROI_NM = 2.5
FRINGE_JUMP_NM = 100.0
MAX_DEMOD_COND = 3.0

# Public CSV calibration files (consumed by solver)
PUBLIC_CAL_CSVS = (
    "calibration_4b_lsf_table.csv",
    "calibration_5a_spectrum_table.csv",
    "calibration_5a_extinction_matrix.csv",
    "calibration_coating_table.csv",
    "filter_405nm_od5_table.csv",
)

# Strata definition for n=48 and proportional pre-registered n=24 subset
STRATA_SPEC_N48 = (
    ("nominal_interior", 16, 8),
    ("near_gap_and_film_boundary", 12, 6),
    ("large_tilt_and_arm_stress", 10, 5),
    ("recipe_weak_and_strong_extremes", 10, 5),
)


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def file_sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def stable_json_bytes(obj: object) -> bytes:
    return json.dumps(
        obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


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
    atomic_bytes(
        path,
        (json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8"),
    )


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


def verify_file_sha256(path: Path, expected: str) -> None:
    actual = file_sha256(path)
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: expected {expected}, got {actual}")


def opd_nominal(wave_nm: np.ndarray, route: str) -> np.ndarray:
    w = np.asarray(wave_nm, dtype=float)
    if route == "4b":
        return np.broadcast_to(154.0 * np.arange(6, dtype=float), (len(w), 6)).copy()
    if route == "5a":
        return w[:, None] * np.arange(4, dtype=float)[None, :] / 4.0
    raise ValueError(f"Unknown route: {route}")


def design_matrix(wave_nm: np.ndarray, opd_nm: np.ndarray) -> np.ndarray:
    w = np.asarray(wave_nm, dtype=float)
    phase = 2.0 * np.pi * np.asarray(opd_nm, dtype=float) / w[:, None]
    return np.stack([np.ones_like(phase), np.cos(phase), np.sin(phase)], axis=-1)


def optical_model(wave_nm: np.ndarray, centers_nm: np.ndarray | None = None) -> UnifiedCavityModel:
    return UnifiedCavityModel(wave_nm, GEOM, centers_nm=centers_nm, stack="four", material="II")


def wilson_ci_95(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z / denom) * np.sqrt((p * (1.0 - p)) / n + z2 / (4.0 * n * n))
    return (float(max(0.0, center - half)), float(min(1.0, center + half)))


def environment_fingerprint() -> dict:
    import contextlib

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        np.show_config()
    return {
        "python": sys.version,
        "os": platform.platform(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "blas_config": buf.getvalue(),
        "dont_write_bytecode": bool(sys.dont_write_bytecode),
        "threads": {
            k: os.environ.get(k, "")
            for k in (
                "OPENBLAS_NUM_THREADS",
                "OMP_NUM_THREADS",
                "MKL_NUM_THREADS",
                "BLIS_NUM_THREADS",
                "NUMEXPR_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS",
            )
        },
    }


def audit_historical_frozen() -> tuple[dict, dict[str, str]]:
    """Verify all three historical manifests (old 942, a_v1 473, a_v2 396) and upstream science."""
    summary = {}
    digests: dict[str, str] = {}
    for label, (mpath, expected_sha, expected_count) in HISTORICAL_MANIFESTS.items():
        verify_file_sha256(mpath, expected_sha)
        manifest = read_json(mpath)
        files = manifest["files"]
        if len(files) != expected_count:
            raise ValueError(
                f"Historical manifest {label} count mismatch: expected {expected_count}, got {len(files)}"
            )
        for rel, h in files.items():
            verify_file_sha256(ROOT / rel, h)
        code_dir = ROOT / "work/02_analysis_code" / mpath.parent.name
        disk = {rel_posix(p) for base in (code_dir, mpath.parent) for p in base.rglob("*") if p.is_file()}
        expected = {k for k in files if k.startswith((rel_posix(code_dir) + "/", rel_posix(mpath.parent) + "/"))}
        assert disk == expected | {rel_posix(mpath)}, (label, sorted(disk - expected - {rel_posix(mpath)}), sorted(expected - disk))
        summary[label] = {
            "manifest_path": rel_posix(mpath),
            "manifest_sha256": expected_sha,
            "file_count": len(files),
        }
        digests.update(files)
        digests[rel_posix(mpath)] = expected_sha

    for historical in (V1_OUT, V2_OUT, STAGE_B_V1_OUT):
        upstream = read_json(historical / "scientific_frozen_inputs.json")["before"]["scientific"]
        for rel, h in upstream.items():
            verify_file_sha256(ROOT / rel, h)
        digests.update(upstream)
    return summary, digests


def snapshot_frozen_inputs(phase: str) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    hist_summary, sci_digests = audit_historical_frozen()
    shared = {rel: file_sha256(ROOT / rel) for rel in SHARED_WIKI_REGISTRY}
    snap = {
        "timestamp_utc": utc_now_iso(),
        "historical_manifests": hist_summary,
        "scientific_file_count": len(sci_digests),
        "scientific_sha256_digest": sha256_bytes(stable_json_bytes(sci_digests)),
        "scientific": sci_digests,
        "shared_wiki": shared,
    }
    path = OUT / "scientific_frozen_inputs.json"
    pre_path = OUT / "pre_snapshot.json"
    if phase == "before":
        if path.exists():
            prev = read_json(path)["before"]
            if prev["scientific"] != sci_digests or prev["shared_wiki"] != shared:
                raise RuntimeError("Frozen baseline drifted since initial 'before' snapshot")
            return read_json(path)
        rec = {"before": snap}
        atomic_json(pre_path, snap)
        atomic_json(path, rec)
        return rec
    if phase == "after":
        rec = read_json(path)
        base = rec["before"]
        sci_ok = base["scientific"] == sci_digests
        shared_ok = base["shared_wiki"] == shared
        rec.update(
            {
                "after": snap,
                "scientific_zero_change": sci_ok,
                "shared_wiki_zero_change": shared_ok,
                "added": sorted(sci_digests.keys() - base["scientific"].keys()),
                "removed": sorted(base["scientific"].keys() - sci_digests.keys()),
                "modified": sorted(k for k in sci_digests.keys() & base["scientific"].keys()
                                   if sci_digests[k] != base["scientific"][k]),
                "shared_modified": sorted(k for k in shared if shared[k] != base["shared_wiki"][k]),
                "historical_counts_verified": {
                    k: v["file_count"] for k, v in hist_summary.items()
                },
            }
        )
        atomic_json(path, rec)
        atomic_json(OUT / "post_snapshot.json", rec)
        if not (sci_ok and shared_ok):
            raise RuntimeError(
                f"Frozen integrity violation: sci_ok={sci_ok}, shared_ok={shared_ok}"
            )
        return rec
    raise ValueError(f"Unknown snapshot phase: {phase}")


def pre_registered_n24_ids() -> list[str]:
    """Deterministic proportional subset [8, 6, 5, 5] of the 4 strata [16, 12, 10, 10]."""
    ids: list[str] = []
    offset = 0
    for _name, n_full, n_sub in STRATA_SPEC_N48:
        # Take evenly spaced first n_sub indices inside each stratum (deterministic, pre-registered)
        for j in range(n_sub):
            ids.append(f"{offset + 2 * j:02d}")
        offset += n_full
    assert len(ids) == 24
    return ids


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "before"
    res = snapshot_frozen_inputs(phase)
    info = res[phase]
    print(
        f"Snapshot '{phase}' OK: {info['scientific_file_count']} frozen files, "
        f"manifests={info['historical_manifests']}",
        flush=True,
    )


PROTOCOL_PATH = OUT / "protocol_stage_b_exec_v3.json"
FREEZE_PATH = OUT / "code_and_inputs_freeze.json"
OBS_MASTER_SEED = 2026122202
TRUTH_MASTER_SEED = 2026122201


def seal_code_and_inputs() -> dict:
    """Bind final source and pre-commit calibration files."""
    paths = [*sorted(HERE.glob("*.py")), *sorted(INPUTS_DIR.iterdir()), PROTOCOL_PATH, OUT / "pre_snapshot.json"]
    files = {rel_posix(p): file_sha256(p) for p in paths if p.is_file()}
    freeze = {"created_utc": utc_now_iso(), "files": files}
    freeze["source_sha256"] = sha256_bytes(stable_json_bytes({k: v for k, v in files.items() if k.endswith(".py")}))
    atomic_json(FREEZE_PATH, freeze)
    return freeze


def verify_code_and_inputs() -> dict:
    freeze = read_json(FREEZE_PATH)
    for path, digest in freeze["files"].items():
        verify_file_sha256(ROOT / path, digest)
    assert {rel_posix(p) for p in HERE.glob("*.py")} == {p for p in freeze["files"] if p.endswith(".py")}
    return freeze


def master_seed_commitment() -> str:
    return sha256_bytes(stable_json_bytes({
        "truth": TRUTH_MASTER_SEED, "observe": OBS_MASTER_SEED, "solve": SOLVER_MASTER_SEED,
    }))
