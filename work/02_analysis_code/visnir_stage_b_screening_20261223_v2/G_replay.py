"""Regenerate sealed observations in a separate process without writing observations."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import numpy as np
from observe_stage_b import simulate_observation, verify_precommit
from stage_b_config import (
    NPZ_WHITELIST_FIELDS, OBS_DIR, OUT, PROTOCOL_PATH, VAULT_DIR,
    atomic_json, file_sha256, read_json, utc_now_iso, verify_file_sha256,
)

B_KEYS = (
    "M2_T1_Tier2__4b_K10__00", "M2_T1_Tier2__4b_K10__24", "M2_T1_Tier2__4b_K10__38",
    "M2_T1_Tier2__5a_K8_margin__00", "M2_T1_Tier2__5a_K8_margin__24",
    "M1_T1_Tier1__4b_K10__00", "M3_T2_Tier1__5a_K8_margin__00",
    "M3_T2_same8__5a_same8__00", "M4_drift__4b_K10__joint__2pm__00",
    "M5_fiber__5a_K8_margin__F3__sp1pct__00", "M6_4b_src__4b_K10__Halogen_QTH_3200K__00",
    "M3_T2_Tier1__4b_K10__24", "M3_T2_same8__4b_same8__00",
    "M6_4b_src__4b_K10__Xenon_Arc_75W__00",
)
T0_KEYS = ("T0__4b_K10__T0_C2_cal__00", "T0__5a_K8_margin__T0_C3_plus__01",
           "T0__4b_K10__T0_C3_minus__02", "T0__5a_K8_margin__T0_C2_cal__03")


def replay(batch):
    commitment = verify_precommit()
    tier0 = batch == "tier0"
    vault_name = "tier0_specimens_n8" if tier0 else "truth_specimens_n48"
    truth_path = VAULT_DIR / f"{vault_name}.json"
    verify_file_sha256(truth_path, commitment[f"{vault_name}_sha256"])
    truth = read_json(truth_path)["specimens"]
    seal_path = OUT / ("observation_seal_tier0.json" if tier0 else "observation_seal.json")
    seal = read_json(seal_path)
    plan_path = OUT / f"plan_{batch}_public.json"
    verify_file_sha256(plan_path, seal["plan_sha256"])
    plan = read_json(plan_path)
    protocol = read_json(PROTOCOL_PATH)
    keys = T0_KEYS if tier0 else B_KEYS
    shuffle = np.random.default_rng(61223).permutation(keys).tolist()
    assert shuffle != list(keys) and shuffle != list(reversed(keys))
    rows = {}
    for label, order in (("reverse", list(reversed(keys))), ("shuffled", shuffle)):
        rows[label] = {}
        for key in order:
            spec = plan[key]
            cfg = None if tier0 else protocol["perturbation_tiers_and_drift"][spec["tier_name"]]
            payload, diag = simulate_observation(
                spec, np.asarray(truth[spec["specimen_id"]]), tier_cfg=cfg, ref_tier0=2 if tier0 else 1)
            obs_path = OBS_DIR / f"{key}.npz"
            verify_file_sha256(obs_path, seal["records"][key]["npz"])
            with np.load(obs_path, allow_pickle=False) as sealed:
                assert set(sealed.files) == set(payload) == NPZ_WHITELIST_FIELDS
                diff = {k: float(np.max(np.abs(payload[k] - sealed[k]))) for k in sorted(sealed.files)}
            private = VAULT_DIR / "realized_perturbations" / batch / f"{key}.npz"
            verify_file_sha256(private, seal["records"][key]["realized"])
            with np.load(private, allow_pickle=False) as saved:
                realized = diag["_realized"]
                assert set(saved.files) == set(realized)
                same = all(np.array_equal(saved[k], realized[k]) for k in saved.files)
            rows[label][key] = {"fields_max_abs_diff": diff, "private_realizations_identical": same}
    target = 1e-15
    maximum = max(v for order in rows.values() for row in order.values() for v in row["fields_max_abs_diff"].values())
    return {"created_utc": utc_now_iso(), "distinct_cases": len(keys), "executions": 2 * len(keys),
            "observation_seal_sha256": file_sha256(seal_path), "orders": rows,
            "max_abs_diff": maximum, "tolerance": target,
            "passed": maximum <= target and all(row["private_realizations_identical"]
                                              for order in rows.values() for row in order.values())}


if __name__ == "__main__":
    batch = sys.argv[1]
    result = replay(batch)
    if batch == "tier0":
        atomic_json(OUT / "replay_tier0_verification.json", result)
    else:
        atomic_json(OUT / "replay_verification.json", {
            "tier0": read_json(OUT / "replay_tier0_verification.json"), "stage_b": result,
        })
    print(f"executed_count={result['executions']} skipped_count=0", flush=True)
    if not result["passed"]:
        raise SystemExit("G_replay exceeded its frozen threshold")
