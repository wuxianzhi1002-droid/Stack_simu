import sys
sys.dont_write_bytecode = True

import hashlib
from inputs import np
from compat import stage

MASTER_SEED = 202612270541
OBS_SEED = 202612270542
FIT_SEED = 202612270543
TIERS = ("Tier1_typical", "Tier2_joint_stress", "Tier2_realistic_0speckle")
STRATA = (("nominal_interior", 68), ("near_gap_and_film_boundary", 50),
          ("large_tilt_and_dz", 42), ("high_condition_recipes", 40))
OBS_FIELDS = frozenset({"wave_nm", "r_hat", "sigma_r", "frames_e", "opd_nom_nm", "cross_cal_e"})
PRIORS = ("A01", "P2p0")
DESIGNS = {"4b": "4b_K10", "5a": "5a_K8_margin"}


def seed_int(master, label):
    return int.from_bytes(hashlib.sha256(f"{master}/{label}".encode()).digest()[:4], "little")


def public_specimens():
    # Public recipe selection is committed independently of the private thickness draws.
    model = stage.optical_model(stage.WAVELENGTHS[DESIGNS["4b"]])
    conditions = []
    for index, films in enumerate(stage.RECIPES_4):
        p = np.r_[100., 0., 0., films, 0.]
        h = np.diag([1e-5, 1e-7, 1e-7, 1e-4, 1e-4, 1e-4, 1e-4, 1e-5])
        z = np.stack([model.evaluate_complex(p+d).ravel() - model.evaluate_complex(p-d).ravel() for d in h])
        j = np.concatenate((z.real, z.imag), axis=1).T
        conditions.append((float(np.linalg.cond(j / np.linalg.norm(j, axis=0))), index))
    highest = [index for _, index in sorted(conditions, reverse=True)[:2]]
    specimens = {}
    for stratum, count in STRATA:
        for index in range(count):
            sid = f"{len(specimens):03}"
            recipe = highest[index % len(highest)] if stratum == STRATA[-1][0] else index % len(stage.RECIPES_4)
            specimens[sid] = {"stratum": stratum, "stratum_index": index, "public_recipe_id": recipe,
                              "public_recipe_nm": stage.RECIPES_4[recipe].tolist(),
                              "public_recipe_condition": dict((i, c) for c, i in conditions)[recipe]}
    return specimens


def plan(specimens):
    rows = []
    for track, route, tiers in (("A", "4b", TIERS), ("A", "5a", TIERS[:2]),
                                ("B", "4b", (TIERS[0], TIERS[2]))):
        for tier in tiers:
            for sid, spec in specimens.items():
                obs_id = f"{track}_{route}_{tier}_{sid}"
                for prior in PRIORS:
                    pair = f"{route}/{tier}/{sid}/{prior}"
                    rows.append({"case_id": f"{obs_id}_{prior}", "obs_id": obs_id, "sample_id": sid,
                                 "arm": track, "route": route, "tier": tier, "prior": prior,
                                 "stratum": spec["stratum"], "recipe_nm": spec["public_recipe_nm"],
                                 "calibrated": track == "B", "pair_key": pair,
                                 "seed": seed_int(FIT_SEED, pair)})
    for sid in list(specimens)[:48]:
        track_b = next(row for row in rows if row["arm"] == "B" and row["tier"] == TIERS[0]
                       and row["sample_id"] == sid and row["prior"] == "A01")
        for label, state in (("uncalibrated", False), ("calibrated", True)):
            rows.append({**track_b, "case_id": f"pair_{sid}_{label}", "arm": "pair", "calibrated": state})
    counts = {arm: sum(row["arm"] == arm for row in rows) for arm in ("A", "B", "pair")}
    if len(specimens) != 200 or counts != {"A": 2000, "B": 800, "pair": 96}:
        raise ValueError(counts)
    return rows


def observer_spec(row):
    design = DESIGNS[row["route"]]
    return {"key": f"{OBS_SEED}/{design}/{row['sample_id']}", "batch": "stageb",
            "module": "Layer2", "design_key": design,
            "tier_name": row["tier"], "env_group": f"{OBS_SEED}/{row['tier']}",
            "track": "track1_irradiance_exposure", "route": row["route"], "source_4b": "EQ99X_LDLS",
            "frontend_5a": "FS", "specimen_id": row["sample_id"]}
