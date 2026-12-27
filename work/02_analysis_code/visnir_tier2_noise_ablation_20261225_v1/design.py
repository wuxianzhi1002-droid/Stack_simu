"""Frozen Stage B paths and preregistered ablation design."""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
THREAD_VARS = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
)
for variable in THREAD_VARS:
    os.environ[variable] = "1"

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
UP_CODE = HERE.with_name("visnir_stage_b_screening_20261223_v2")
OUT = ROOT / "work" / "04_results_and_datasets" / HERE.name
UP = OUT.with_name(UP_CODE.name)
sys.path.insert(0, str(UP_CODE))
from stage_b_config import atomic_json, file_sha256, read_json

TIERS = ("Tier1_typical", "Tier2_joint_stress")
ROUTES = {"4b": "十通道宽狭缝光栅", "5a": "八线连续波激光"}
PRIORS = {"A01": "无膜厚先验", "P2p0": "2 nm 膜厚先验"}
ANCHOR_PREFIX = ("M1_T1_Tier1__", "M2_T1_Tier2__")
FLAGS = (
    "saturation_failure", "missing_channel", "demod_ill_conditioned",
    "track_mismatch", "psd_violation",
)
FACTORS = {
    "F01_B1b": ("膜层折射率与消光系数", ("b1b_tier",)),
    "F02_E2": ("参考臂反射损失", ("e2_tier",)),
    "F03_B3_full": ("空气折射率全变化", ("b3_tier", "b3_mode")),
    "F03b_B3_3ppm_common": ("空气折射率三百万分率共模", ("b3_tier", "b3_mode")),
    "F04_D1": ("五区取样位置偏移", ("d1_tier",)),
    "F05_B2": ("腔长与倾角振动漂移", ("b2_tier",)),
    "F06_RF": ("窗口温度与厚度变化", ("rf_delta_T_K_max", "rf_delta_d_nm_max")),
    "F07_PZT": ("压电步进误差", ("pzt_scale_err", "pzt_jitter_nm", "pzt_hyst_rel", "pzt_creep_nm")),
    "F08_Lamp": ("光源强度波动", ("lamp_fluct_rms",)),
    "F09_WlDrift": ("波长漂移", ("wl_drift_pm",)),
    "F10_Speckle": ("散斑", ("speckle_pct",)),
}
AIR = "F03_B3_full"
COMMON = "F03b_B3_3ppm_common"
TEN = tuple(factor for factor in FACTORS if factor != COMMON)
RANK_RULE = "Signed count: forward baseline minus changed, reverse changed minus baseline, descending; tie by registered factor order."
TOP_RULE = "Use each route's unprioritized forward Top 3 for both directions and both prior fits; exclude F03b from all Top 3 lists."
DOMINANT_RULE = (
    "Priority execution, saturation, missing channel, demodulation, track mismatch, PSD, "
    "TRF rejection or fallback, fringe jump; otherwise largest threshold-normalized "
    "exceedance among failed center/5ROI/film/tilt with ties resolved in that order."
)


def plans(stage, top=None):
    parent = read_json(UP / "plan_stageb_public.json")
    result = {}
    for key, spec in parent.items():
        if not key.startswith(ANCHOR_PREFIX):
            continue
        tier_index = TIERS.index(spec["tier_name"])
        direction = ("forward", "reverse")[tier_index]
        if stage == "anchor":
            interventions = {"baseline": ()}
        elif stage == "singles":
            interventions = {name: (name,) for name in FACTORS}
        elif stage == "top3":
            interventions = {"top3": tuple(top[spec["route"]])}
        else:
            raise ValueError(stage)
        for group, factors in interventions.items():
            case_id = f"{direction}__{group}__{spec['design_key']}__{spec['specimen_id']}"
            result[case_id] = {
                "spec": spec, "direction": direction, "group": group,
                "factors": factors, "base_tier": tier_index,
            }
    return result


def tier_config(case, tiers):
    index = case["base_tier"]
    base, alternate = tiers[TIERS[index]], tiers[TIERS[1 - index]]
    result = dict(base)
    for factor in case["factors"]:
        if factor == COMMON:
            result.update(b3_tier=2, b3_mode="common_air")
        else:
            result.update({key: alternate[key] for key in FACTORS[factor][1]})
    return result


def hash_tree(directory, exclude=()):
    return {
        file.relative_to(ROOT).as_posix(): file_sha256(file)
        for file in sorted(directory.rglob("*"))
        if file.is_file() and file not in exclude
    }


def verify_npz(data, fields):
    if len(data.files) != len(fields) or set(data.files) != set(fields):
        raise ValueError(f"Invalid NPZ fields: {data.files}")
