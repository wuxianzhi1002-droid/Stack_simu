"""Input commitments, anchor validation, replay and delivery manifests."""
import csv
import sys

sys.dont_write_bytecode = True
from design import (
    AIR, COMMON, HERE, OUT, PRIORS, ROOT, TIERS, UP, UP_CODE, atomic_json, file_sha256,
    hash_tree, read_json, tier_config, verify_npz,
)
import numpy as np
from stage_b_config import NPZ_WHITELIST_FIELDS, PUBLIC_CAL_CSVS, utc_now_iso, verify_file_sha256


def input_freeze():
    from observe_stage_b import LEVELS, SUBSTREAM_NAMES, verify_precommit
    frozen = verify_precommit()
    plan = UP / "plan_stageb_public.json"
    seal = read_json(UP / "observation_seal.json")
    verify_file_sha256(plan, seal["plan_sha256"])
    verify_file_sha256(UP / "observation_seal.json",
                       read_json(UP / "fits" / "fit_seal.json")["observation_seal_sha256"])
    for key in ("truth_specimens_n48", "prior_p2p0_sealed", "blind_prior_p2p0_public"):
        verify_file_sha256(ROOT / frozen[f"{key}_path"], frozen[f"{key}_sha256"])
    inputs = UP / "inputs"
    for name, record in read_json(inputs / "inputs_manifest.json")["files"].items():
        verify_file_sha256(inputs / name, record["sha256"])
    assert frozen["n_stage_b"] == 48 and len(SUBSTREAM_NAMES) == 15
    with np.load(inputs / "speckle_4d_factors.npz", allow_pickle=False) as data:
        factors = {}
        for key in data.files:
            factor = data[key]
            assert factor.ndim == 2 and factor.shape[0] == factor.shape[1]
            assert np.allclose(factor, np.tril(factor), rtol=0, atol=0)
            assert np.all(np.diag(factor) > 0)
            factors[key] = list(factor.shape)
    assert len(factors) == 6
    assert LEVELS["B1b"][:2] == ((.005, 1e-4), (.01, 3e-4))
    assert LEVELS["E2"][:2] == (.002, .005)
    assert LEVELS["B3"][:2] == (1., 3.)
    assert LEVELS["D1"][:2] == ((1., .001, .1), (3., .003, .3))
    assert LEVELS["B2a"][:2] == ((.2, .1), (.5, .3))
    assert LEVELS["B2b"][:2] == ((2e-4, 1e-4), (5e-4, 3e-4))
    atomic_json(OUT / "frozen_input_audit.json", {
        "truth_commitment": frozen, "rng_substreams": list(SUBSTREAM_NAMES),
        "cholesky_shapes": factors,
        "calibration_csv_sha256": {name: file_sha256(inputs / name) for name in PUBLIC_CAL_CSVS},
        "speckle_factors_sha256": file_sha256(inputs / "speckle_4d_factors.npz"),
        "levels": {name: LEVELS[name] for name in ("B1b", "E2", "B3", "D1", "B2a", "B2b")},
    })
    atomic_json(OUT / "upstream_before_sha256.json", {
        "utc": utc_now_iso(), "files": {**hash_tree(UP_CODE), **hash_tree(UP)},
        "scientific_dependencies": read_json(UP / "scientific_frozen_inputs.json")["before"]["scientific"],
    })


def seal_observations(phase):
    plan_path = OUT / f"plan_{phase}.json"
    records = {}
    for key in read_json(plan_path):
        npz_path = OUT / "observations" / f"{key}.npz"
        with np.load(npz_path, allow_pickle=False) as archive:
            verify_npz(archive, NPZ_WHITELIST_FIELDS)
            for field in archive.files:
                assert np.isfinite(archive[field]).all(), (key, field)
        records[key] = {
            "npz": file_sha256(npz_path),
            "diagnostic": file_sha256(OUT / "diagnostics" / f"{key}.json"),
        }
    atomic_json(OUT / f"observations_{phase}_seal.json", {
        "plan_sha256": file_sha256(plan_path), "observations": records,
    })
    return len(records)


def seal_fits(phase):
    plan_path = OUT / f"plan_{phase}.json"
    observation_seal = OUT / f"observations_{phase}_seal.json"
    sealed = read_json(observation_seal)
    verify_file_sha256(plan_path, sealed["plan_sha256"])
    records = {}
    for key, case in read_json(plan_path).items():
        path = OUT / "fits" / f"{key}.json"
        fit = read_json(path)
        assert fit["case_id"] == key and fit["upstream_key"] == case["spec"]["key"]
        assert fit["observation_sha256"] == sealed["observations"][key]["npz"]
        assert set(PRIORS) <= fit.keys()
        records[key] = file_sha256(path)
    atomic_json(OUT / f"fits_{phase}_seal.json", {
        "observation_seal_sha256": file_sha256(observation_seal), "fits": records,
    })
    return len(records)


def differences(a, b):
    verify_npz(a, NPZ_WHITELIST_FIELDS)
    verify_npz(b, NPZ_WHITELIST_FIELDS)
    return {field: float(np.max(np.abs(a[field] - b[field]))) for field in sorted(a.files)}


def check_anchor(role):
    from grading import grade
    plan = read_json(OUT / "plan_anchor.json")
    obs_seal = read_json(UP / "observation_seal.json")["records"]
    fit_seal = read_json(UP / "fits/fit_seal.json")["fits"]
    truth = read_json(UP / "private_truth_vault/truth_specimens_n48.json")["specimens"]
    with (UP / "scores_stage_b_cases.csv").open(encoding="utf-8-sig", newline="") as stream:
        legacy = {(r["key"], r["protocol"]): r for r in csv.DictReader(stream)}
    cases = {}
    counts = {}
    for case_id, case in plan.items():
        spec = case["spec"]
        key = spec["key"]
        record = {}
        up_npz = UP / "observations" / f"{key}.npz"
        verify_file_sha256(up_npz, obs_seal[key]["npz"])
        with np.load(up_npz, allow_pickle=False) as old, np.load(
            OUT / "observations" / f"{case_id}.npz", allow_pickle=False
        ) as new:
            record["six_field_max_abs_diff"] = differences(new, old)
        cases[case_id] = record
        if role == "observe":
            continue
        up_fit = UP / "fits" / f"{key}.json"
        verify_file_sha256(up_fit, fit_seal[key])
        old_fit = read_json(up_fit)
        fit = read_json(OUT / "fits" / f"{case_id}.json")
        diag = read_json(OUT / "diagnostics" / f"{case_id}.json")
        record["score"] = {}
        for prior in PRIORS:
            result = grade(fit[prior], diag, np.asarray(truth[spec["specimen_id"]]))
            old_score = legacy[key, prior]
            exact_fields = (
                "abs_L0_nm", "max_tilt_deg", "max_5roi_nm", "max_film_abs_nm",
                "min_film_margin_nm", "raw_rms",
            )
            metric_diff = {field: abs(float(old_score[field]) - result[field]) for field in exact_fields}
            same = (
                result["legacy_joint_pass"] == (old_score["joint_pass"] == "True")
                and result["geom_pass"] == (old_score["geom_pass"] == "True")
                and result["film_bound_hit"] == (old_score["film_bound_hit"] == "True")
                and result["fringe_jump"] == (old_score["fringe_jump"] == "True")
                and result["trf_accepted"] == (old_score["trf_accepted"] == "True")
                and result["trf_status"] == int(old_score["trf_status"])
                and result["solver_fallback"] == (old_score["solver_fallback"] == "True")
                and fit["seed"] == old_fit["seed"]
            )
            record["score"][prior] = {
                "legacy_status_equal": same, "metric_max_abs_diff": metric_diff,
                "parameter_max_abs_diff": float(np.max(np.abs(
                    np.asarray(fit[prior]["parameters"]) - old_fit[prior]["parameters"]
                ))),
                "legacy_joint_pass": result["legacy_joint_pass"], "primary_pass": result["pass"],
            }
            combo = f"{case['direction']}__{spec['route']}__{prior}"
            count = counts.setdefault(combo, {"n": 0, "legacy_joint": 0, "primary": 0})
            count["n"] += 1
            count["legacy_joint"] += result["legacy_joint_pass"]
            count["primary"] += result["pass"]
    maximum = max(v for rec in cases.values() for v in rec["six_field_max_abs_diff"].values())
    expected = {
        "forward__4b__A01": (46, 46), "forward__5a__A01": (41, 46),
        "reverse__4b__A01": (24, 25), "reverse__5a__A01": (20, 15),
        "forward__4b__P2p0": (45, 48), "forward__5a__P2p0": (44, 48),
        "reverse__4b__P2p0": (36, 38), "reverse__5a__P2p0": (31, 32),
    }
    scores = [score for rec in cases.values() for score in rec.get("score", {}).values()]
    metric_max = max((v for s in scores for v in s["metric_max_abs_diff"].values()), default=0.)
    param_max = max((s["parameter_max_abs_diff"] for s in scores), default=0.)
    passed = maximum == 0. and len(plan) == 192
    if role == "solve":
        passed &= (
            all(score["legacy_status_equal"] for score in scores)
            and metric_max <= 1e-10 and param_max <= 1e-10
            and counts == {k: {"n": 48, "legacy_joint": a, "primary": b} for k, (a, b) in expected.items()}
        )
    atomic_json(OUT / f"G_anchor_{role}.json", {
        "passed": passed, "cases": cases, "max_abs_diff_six_fields": maximum,
        "max_abs_diff_score_metrics": metric_max, "max_abs_diff_fitted_parameters": param_max,
        "counts": counts,
    })
    if not passed:
        raise RuntimeError(f"G_anchor_{role} failed, inspect the saved casewise evidence")
    return len(plan)


def replay():
    from worker import observe
    phase = ("anchor", "singles", "top3")
    plans = {name: read_json(OUT / f"plan_{name}.json") for name in phase}
    specs = [
        ("anchor", "forward__baseline__4b_K10__00"),
        ("anchor", "reverse__baseline__5a_K8_margin__38"),
        ("singles", "forward__F03_B3_full__4b_K10__24"),
        ("singles", "reverse__F03b_B3_3ppm_common__5a_K8_margin__16"),
        ("singles", "forward__F10_Speckle__5a_K8_margin__28"),
        ("singles", "reverse__F10_Speckle__4b_K10__47"),
        ("top3", "forward__top3__5a_K8_margin__01"),
        ("top3", "reverse__top3__4b_K10__26"),
    ]
    rows = []
    for name, key in reversed(specs):
        path = OUT / "observations" / f"{key}.npz"
        seal = read_json(OUT / f"observations_{name}_seal.json")
        verify_file_sha256(path, seal["observations"][key]["npz"])
        payload, _ = observe(plans[name][key])
        with np.load(path, allow_pickle=False) as saved:
            verify_npz(saved, NPZ_WHITELIST_FIELDS)
            assert set(payload) == NPZ_WHITELIST_FIELDS
            diff = {field: float(np.max(np.abs(payload[field] - saved[field]))) for field in sorted(saved.files)}
        rows.append({"case_id": key, "six_field_max_abs_diff": diff})
    maximum = max(v for row in rows for v in row["six_field_max_abs_diff"].values())
    atomic_json(OUT / "G_replay.json", {
        "planned_order": [key for _, key in specs], "executed_reverse_order": rows,
        "max_abs_diff": maximum, "tolerance": 1e-15, "passed": maximum <= 1e-15,
    })
    assert maximum <= 1e-15
    return len(rows)



def paired_design():
    stages = ("anchor", "singles", "top3")
    upstream_plan = read_json(UP / "plan_stageb_public.json")
    tiers = read_json(UP / "protocol_stage_b_exec_v3.json")["perturbation_tiers_and_drift"]
    anchor = {}
    configurations = {}
    air_draw_counts = {}
    air_zero_diff_npz_max = 0.
    seed_checks = 0
    nominal_exposure_error = 0.
    unchanged_realizations = 0
    field_to_factors = {
        "B1b_rel_dn_rel_dk_abs_dk": ("F01_B1b",),
        "E2_fraction": ("F02_E2",),
        "B3_cav_ref_ppm": (AIR, COMMON),
        "D1_shift_scale_angle": ("F04_D1",),
        "B2_dc_and_vibration": ("F05_B2",),
        "RF_delta_T_K_delta_d_nm": ("F06_RF",),
        "PZT_true_nm": ("F07_PZT",),
        "source_frame_fluctuation": ("F08_Lamp",),
        "wavelength_drift_nm": ("F09_WlDrift",),
        "speckle_delta_field": ("F10_Speckle",),
        "calibration_residual_pressure": ("F06_RF",),
    }
    for stage in stages:
        for case_id, case in read_json(OUT / f"plan_{stage}.json").items():
            spec = case["spec"]
            key = spec["key"]
            assert spec == upstream_plan[key] and spec["track"] == "track1_irradiance_exposure"
            assert spec["tier_name"] == TIERS[case["base_tier"]]
            cfg = tier_config(case, tiers)
            bucket = f"{case['direction']}__{spec['route']}__{case['group']}"
            if bucket not in configurations:
                configurations[bucket] = cfg
            assert configurations[bucket] == cfg
            fit = read_json(OUT / "fits" / f"{case_id}.json")
            diag = read_json(OUT / "diagnostics" / f"{case_id}.json")
            nominal = diag["nominal_scaled_sample_irradiance_W_m2"]
            assert diag["track1_irradiance_rel_diff"] == 0.
            assert np.all(np.asarray(diag["realized_selected_fields"]["sample_exposure_by_ROI_J_m2"])
                          == diag["sample_exposure_J_m2"])
            assert diag["sample_irradiance_W_m2"] == diag["sample_exposure_J_m2"]
            if stage == "anchor":
                anchor[key] = fit["seed"], diag
                continue
            seed, diag_base = anchor[key]
            assert fit["seed"] == seed, case_id
            seed_checks += 1
            nominal_exposure_error = max(nominal_exposure_error, abs(nominal - diag_base["nominal_scaled_sample_irradiance_W_m2"]))
            if case["group"] == COMMON:
                direction = case["direction"]
                group = AIR if direction == "forward" else "baseline"
                independent_id = f"{direction}__{group}__{spec['design_key']}__{spec['specimen_id']}"
                left = diag["realized_selected_fields"]["B3_cav_ref_ppm"]
                right = read_json(OUT / "diagnostics" / f"{independent_id}.json")[
                    "realized_selected_fields"]["B3_cav_ref_ppm"]
                assert abs(left[0]) == 3. and left[0] == left[1] == right[0]
                assert abs(right[1]) == 3.
                air_group = f"{direction}__{spec['route']}"
                counts = air_draw_counts.setdefault(air_group, {"same_sign": 0, "opposite_sign": 0})
                if right[0] == right[1]:
                    counts["same_sign"] += 1
                    with np.load(OUT / "observations" / f"{case_id}.npz", allow_pickle=False) as common, np.load(
                        OUT / "observations" / f"{independent_id}.npz", allow_pickle=False
                    ) as independent:
                        air_zero_diff_npz_max = max(air_zero_diff_npz_max, *differences(common, independent).values())
                else:
                    counts["opposite_sign"] += 1
            for field, factors in field_to_factors.items():
                if not set(factors).intersection(case["factors"]):
                    assert diag["realized_selected_fields"][field] == diag_base["realized_selected_fields"][field], (case_id, field)
                    unchanged_realizations += 1
    assert nominal_exposure_error == 0. and air_zero_diff_npz_max == 0.
    atomic_json(OUT / "pairing_audit.json", {
        "checked_intervention_seed_matches": seed_checks,
        "unchanged_realized_field_checks": unchanged_realizations,
        "max_abs_nominal_exposure_diff_vs_direction_anchor_J_m2": nominal_exposure_error,
        "checked_anchor_and_intervention_cases": len(anchor) + seed_checks,
        "effective_configs": configurations,
        "air_3ppm_independent_sign_counts": air_draw_counts,
        "air_3ppm_same_sign_six_field_max_abs_diff": air_zero_diff_npz_max,
    })
    return len(anchor) + seed_checks


def final_freeze():
    before = read_json(OUT / "upstream_before_sha256.json")
    after = {**hash_tree(UP_CODE), **hash_tree(UP)}
    missing = sorted(before["files"].keys() - after.keys())
    added = sorted(after.keys() - before["files"].keys())
    changed = sorted(k for k in before["files"].keys() & after.keys() if before["files"][k] != after[k])
    dependencies_changed = sorted(k for k, v in before["scientific_dependencies"].items()
                                  if not k.startswith("wiki/") and (
                                      not (ROOT / k).is_file() or file_sha256(ROOT / k) != v))
    cache = [str(path) for directory in (HERE, OUT) for path in directory.rglob("__pycache__")]
    npzs = sorted(OUT.rglob("*.npz"))
    for path in npzs:
        with np.load(path, allow_pickle=False) as data:
            verify_npz(data, NPZ_WHITELIST_FIELDS)
    obs = set()
    for phase in ("anchor", "singles", "top3"):
        plan_path = OUT / f"plan_{phase}.json"
        seal_path = OUT / f"observations_{phase}_seal.json"
        sealed = read_json(seal_path)
        fits = read_json(OUT / f"fits_{phase}_seal.json")
        verify_file_sha256(plan_path, sealed["plan_sha256"])
        verify_file_sha256(seal_path, fits["observation_seal_sha256"])
        assert set(read_json(plan_path)) == set(sealed["observations"]) == set(fits["fits"])
        for key, rec in sealed["observations"].items():
            obs_path = OUT / "observations" / f"{key}.npz"
            verify_file_sha256(obs_path, rec["npz"])
            verify_file_sha256(OUT / "diagnostics" / f"{key}.json", rec["diagnostic"])
            verify_file_sha256(OUT / "fits" / f"{key}.json", fits["fits"][key])
            obs.add(obs_path)
    assert len(npzs) == 2496 and obs == set(npzs)
    atomic_json(OUT / "upstream_after_sha256.json", {
        "utc": utc_now_iso(), "files": after, "added": added, "removed": missing, "changed": changed,
        "historical_scientific_work_dependencies_changed": dependencies_changed, "pycache": cache,
        "npz_whitelist_verified": len(npzs),
    })
    assert not (missing or added or changed or dependencies_changed or cache)
    return len(npzs)


def manifest(write=False):
    path = OUT / "manifest_sha256.json"
    if write:
        files = {**hash_tree(HERE), **hash_tree(OUT, (path,))}
        atomic_json(path, {"file_count": len(files), "files": files, "self_excluded": True})
    expected = read_json(path)
    actual = {**hash_tree(HERE), **hash_tree(OUT, (path,))}
    assert len(actual) == expected["file_count"]
    assert actual == expected["files"]
    print(f"manifest_sha256={file_sha256(path)} verified_files={len(actual)}", flush=True)
    return len(actual)
