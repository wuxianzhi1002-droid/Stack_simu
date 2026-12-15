"""Shared baseline, frozen input guard (v1-v3 + Optiland v2), and 8P scoring for Verification B v4."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CODE_DIR_V4 = Path(__file__).resolve().parent
OUT_DIR_V4 = ROOT / "work/04_results_and_datasets" / CODE_DIR_V4.name

V3_CODE = ROOT / "work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3"
V3_OUT = ROOT / "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3"
OPT_V2_CODE = ROOT / "work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2"
OPT_V2_OUT = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2"

if str(V3_CODE) not in sys.path:
    sys.path.insert(0, str(V3_CODE))

import common_baseline as v3_cb  # noqa: E402

from common_baseline import (  # noqa: E402, F401
    BOUNDARY_TOL_NM,
    FRINGE_SKIP_NM,
    LEGACY_LIMITS_7P,
    LOWER,
    LOWER_8P,
    PARAM_COLS_7P,
    PARAM_COLS_8P,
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


def frozen_input_paths_v4() -> list[Path]:
    """Return all read-only frozen upstream paths (v1-v3 + Optiland v2)."""
    paths = list(v3_cb.frozen_input_paths())
    paths.extend([
        # Verification B v3 frozen code, outputs, figures, and report
        V3_CODE / "common_baseline.py",
        V3_CODE / "lineshape_and_forward_v3.py",
        V3_CODE / "m1_h1_eq99x_pareto.py",
        V3_CODE / "m2_tolerance_and_lineshape.py",
        V3_CODE / "m3_h2_rin_speckle.py",
        V3_CODE / "m4_hardware_matrix.py",
        V3_CODE / "generate_figures_and_manifest_v3.py",
        V3_CODE / "REPRODUCE.md",
        V3_OUT / "manifest_sha256.json",
        V3_OUT / "frozen_input_hashes.json",
        V3_OUT / "m1_h1_pareto_summary.json",
        V3_OUT / "m2_tolerance_summary.json",
        V3_OUT / "m3_h2_rin_speckle_summary.json",
        V3_OUT / "m4_hardware_decision_matrix.json",
        ROOT / "wiki/04_Experiments/Sparse_Wavelength_Hardware_Feasibility_20261211_v3.md",
        # Optiland v2 frozen 3D optical-mechanical baseline
        OPT_V2_CODE / "optiland_primitives.py",
        OPT_V2_CODE / "kohler_illuminator_optiland.py",
        OPT_V2_CODE / "return_fts_relay_optiland.py",
        OPT_V2_CODE / "geometry_solids.py",
        OPT_V2_CODE / "audit_v1.py",
        OPT_V2_CODE / "mechanical_audit.py",
        OPT_V2_CODE / "verify_beam_envelopes.py",
        OPT_V2_CODE / "REPRODUCE.md",
        OPT_V2_OUT / "kohler_verification.json",
        OPT_V2_OUT / "return_fts_verification.json",
        OPT_V2_OUT / "mechanical_clearance_audit.json",
        OPT_V2_OUT / "beam_envelope_trace_hits.json",
        OPT_V2_OUT / "design_verification_manifest.json",
        OPT_V2_OUT / "runtime/optiland-0.6.1-py3-none-any.whl",
    ])
    # Deduplicate preserving order
    seen: set[Path] = set()
    unique: list[Path] = []
    for p in paths:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique


def snapshot_frozen_inputs_v4(out_path: Path | None = None) -> dict[str, str]:
    validate_contract()
    digests = {p.relative_to(ROOT).as_posix(): file_sha256(p) for p in frozen_input_paths_v4()}
    if out_path is not None:
        atomic_json(out_path, digests)
    return digests


def verify_frozen_inputs_v4(snapshot_path: Path) -> tuple[bool, int]:
    expected = json.loads(snapshot_path.read_text(encoding="utf-8"))
    actual = snapshot_frozen_inputs_v4(None)
    if expected != actual:
        diffs = [k for k in set(expected) | set(actual) if expected.get(k) != actual.get(k)]
        raise RuntimeError(f"Frozen input SHA mismatch on {len(diffs)} files: {diffs[:10]}")
    return True, len(actual)


def score_params_v4(
    theta_est: np.ndarray,
    theta_ref: np.ndarray,
    gap_bounds_um: tuple[float, float] = (90.0, 110.0),
    dz_bounds_um: tuple[float, float] = (-10.0, 10.0),
) -> dict:
    """Score 7 physical sample parameters plus 8th parameter dz_arm_nm and explicit bound hits."""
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
    legacy_pass = bool((not on_bound_film.any()) and (not fringe_skip) and np.all(abs7 < LEGACY_LIMITS_7P))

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
            dz_bound_hit = bool(
                (abs(est_dz - dz_bounds_um[0]) <= 1e-4) or (abs(est_dz - dz_bounds_um[1]) <= 1e-4)
            )

    return {
        "signed_error": signed_dict,
        "abs_error": abs_dict,
        "boundary_hit": bool(on_bound_film.any()),
        "gap_bound_hit": gap_bound_hit,
        "dz_arm_bound_hit": dz_bound_hit,
        "film_bound_HSQ": bool(on_bound_film[0]),
        "film_bound_PSS": bool(on_bound_film[1]),
        "film_bound_SOC": bool(on_bound_film[2]),
        "film_bound_TiO2": bool(on_bound_film[3]),
        "fringe_skip": fringe_skip,
        "strict_pass": strict_pass,
        "geom_pass": geom_pass,
        "legacy_pass": legacy_pass,
    }


if __name__ == "__main__":
    OUT_DIR_V4.mkdir(parents=True, exist_ok=True)
    digests = snapshot_frozen_inputs_v4(OUT_DIR_V4 / "frozen_input_hashes.json")
    print(f"Verified contract and snapshotted {len(digests)} frozen inputs.")
