"""Case scoring shared by anchor and ablations."""
import sys

sys.dont_write_bytecode = True
from design import DOMINANT_RULE, FLAGS
import numpy as np
from score_stage_b import _score_vector
from stage_b_config import GEOM

LIMITS = {
    "L0": ("abs_L0_nm", 1.0),
    "5roi": ("max_5roi_nm", 2.5),
    "film5nm": ("max_film_abs_nm", 5.0),
    "tilt": ("max_tilt_deg", 0.002),
}
OVERLAP = tuple(f"fail_{mode}" for mode in LIMITS) + ("fail_jump",)
HARD = ("execution_failure", *FLAGS, "fit_failure", "fail_jump")


def grade(fit, public, truth):
    parameters = np.asarray(fit["parameters"], dtype=float)
    values = _score_vector(parameters, truth)
    slopes = np.tan(np.deg2rad(parameters[1:3])) - np.tan(np.deg2rad(truth[1:3]))
    roi_errors = np.abs(values["delta_L0_nm"] + np.asarray(GEOM["centers_nm"]) @ slopes)
    statuses = {flag: bool(public[flag]) for flag in FLAGS}
    hard = {
        "execution_failure": not bool(np.isfinite(parameters).all()),
        **statuses, "fit_failure": not fit["trf_accepted"] or fit["used_fallback"],
        "fail_jump": values["fringe_jump"],
    }
    excess = {
        f"fail_{mode}": values[field] > limit if mode == "5roi" else values[field] >= limit
        for mode, (field, limit) in LIMITS.items()
    }
    dominant = next((mode for mode, failed in hard.items() if failed), None)
    if dominant is None:
        severity = {
            f"fail_{mode}": values[field] / limit
            for mode, (field, limit) in LIMITS.items() if excess[f"fail_{mode}"]
        }
        dominant = max(severity, key=severity.get) if severity else "pass"
    geom = not any(hard.values()) and not any(excess[k] for k in ("fail_L0", "fail_5roi", "fail_tilt"))
    return {
        **values,
        **{f"ROI{i}_abs_nm": float(error) for i, error in enumerate(roi_errors)},
        **hard, **excess,
        "trf_accepted": fit["trf_accepted"], "solver_fallback": fit["used_fallback"],
        "trf_status": fit["trf_status"], "raw_rms": fit["raw_rms"],
        "geom_pass": geom, "legacy_joint_pass": geom and not values["film_bound_hit"],
        "pass": dominant == "pass", "dominant": dominant,
    }
