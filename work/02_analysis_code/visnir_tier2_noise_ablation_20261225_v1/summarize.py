"""Paired outcomes, error quantiles and route-specific Top 3 selection."""
import csv
from collections import Counter, defaultdict
import sys

sys.dont_write_bytecode = True
from design import (
    AIR, COMMON, DOMINANT_RULE, FACTORS, OUT, PRIORS, RANK_RULE, ROUTES, TEN, TOP_RULE, UP,
    atomic_json, file_sha256, read_json,
)
from grading import HARD, OVERLAP, grade
import numpy as np
from score_stage_b import _exact_mcnemar_p
from stage_b_config import utc_now_iso, verify_file_sha256, wilson_ci_95, write_csv

ERRORS = (
    "abs_L0_nm", "max_5roi_nm", *(f"ROI{i}_abs_nm" for i in range(5)),
    *(f"{name}_abs_nm" for name in ("PMMA", "PSS", "SOC", "TiO2")),
    "max_film_abs_nm", "max_tilt_deg",
)
MODES = ("pass", *HARD, *(mode for mode in OVERLAP if mode not in HARD))
DIRECTIONS = ("forward", "reverse")
IDS = tuple(f"{i:02d}" for i in range(48))


def verified_plan(phase):
    plan_path = OUT / f"plan_{phase}.json"
    seal_path = OUT / f"observations_{phase}_seal.json"
    obs = read_json(seal_path)
    fits = read_json(OUT / f"fits_{phase}_seal.json")
    verify_file_sha256(plan_path, obs["plan_sha256"])
    verify_file_sha256(seal_path, fits["observation_seal_sha256"])
    plan = read_json(plan_path)
    assert set(plan) == set(obs["observations"]) == set(fits["fits"])
    for key in plan:
        verify_file_sha256(OUT / "diagnostics" / f"{key}.json", obs["observations"][key]["diagnostic"])
        verify_file_sha256(OUT / "fits" / f"{key}.json", fits["fits"][key])
    return plan


def collect(phases):
    plan = {}
    for phase in phases:
        plan.update(verified_plan(phase))
    truth_path = UP / "private_truth_vault" / "truth_specimens_n48.json"
    verify_file_sha256(truth_path, read_json(UP / "truth_commitment_pre_obs.json")["truth_specimens_n48_sha256"])
    vault = read_json(truth_path)
    rows = []
    groups = defaultdict(dict)
    for key, case in plan.items():
        spec = case["spec"]
        sid = spec["specimen_id"]
        fit = read_json(OUT / "fits" / f"{key}.json")
        diag = read_json(OUT / "diagnostics" / f"{key}.json")
        cav, ref = diag["realized_selected_fields"]["B3_cav_ref_ppm"]
        for prior in PRIORS:
            metrics = grade(fit[prior], diag, np.asarray(vault["specimens"][sid]))
            metrics.update({f"{name}_abs_nm": abs(metrics[f"delta_{name}_nm"])
                            for name in ("PMMA", "PSS", "SOC", "TiO2")})
            row = {
                "case_id": key, "upstream_key": spec["key"], "route": spec["route"],
                "direction": case["direction"], "group": case["group"], "prior": prior,
                "specimen_id": sid, "stratum": vault["strata_by_id"][sid],
                "air_cavity_ppm": cav, "air_reference_ppm": ref, "air_diff_ppm": cav - ref,
                **metrics,
            }
            rows.append(row)
            groups[case["direction"], spec["route"], prior, case["group"]][sid] = row
    assert all(tuple(sorted(members)) == IDS for members in groups.values())
    return rows, groups


def paired(base, changed):
    lost = int(np.sum(base & ~changed))
    gained = int(np.sum(~base & changed))
    return {
        "n": len(base), "baseline_pass_count": int(base.sum()), "changed_pass_count": int(changed.sum()),
        "both_pass": int(np.sum(base & changed)), "both_fail": int(np.sum(~base & ~changed)),
        "baseline_pass_changed_fail": lost,
        "baseline_fail_changed_pass": gained, "delta_count": gained - lost,
        "delta_pp": (gained - lost) / len(base) * 100 if len(base) else None,
        "mcnemar_exact_p": _exact_mcnemar_p(lost, gained) if len(base) else None,
    }


def outcomes(group, ids=IDS):
    return np.asarray([group[sid]["pass"] for sid in ids], dtype=bool)


def group_summaries(groups):
    rows = []
    for (direction, route, prior, group), changed in groups.items():
        base = groups[direction, route, prior, "baseline"]
        change = paired(outcomes(base), outcomes(changed))
        k, n = change["changed_pass_count"], change["n"]
        lo, hi = wilson_ci_95(k, n)
        dominant = Counter(row["dominant"] for row in changed.values())
        assert sum(dominant.values()) == n and dominant["pass"] == k
        rec = {
            "direction": direction, "route": route, "prior": prior, "group": group,
            "pass_count": k, "pass_rate": k / n, "wilson95_low": lo, "wilson95_high": hi,
            **change,
            "oriented_effect_pp": change["delta_pp"] * (-1 if direction == "forward" else 1),
            **{mode: sum(row[mode] for row in changed.values()) for mode in OVERLAP},
            **{mode: sum(row[mode] for row in changed.values()) for mode in HARD if mode not in OVERLAP},
            "legacy_film_bound_hit": sum(row["film_bound_hit"] for row in changed.values()),
            **{f"dominant_{mode}": dominant[mode] for mode in MODES},
        }
        for field in ERRORS:
            vals = np.asarray([row[field] for row in changed.values()])
            baseline = np.asarray([row[field] for row in base.values()])
            median, q95 = np.quantile(vals, [0.5, 0.95])
            rec[f"{field}_median"] = float(median)
            rec[f"{field}_q95"] = float(q95)
            rec[f"{field}_q95_delta_from_base"] = float(q95 - np.quantile(baseline, 0.95))
        rows.append(rec)
    return rows


def ranks(summary):
    rows = []
    for direction in DIRECTIONS:
        for route in ROUTES:
            for prior in PRIORS:
                candidates = [row for row in summary if (
                    row["direction"], row["route"], row["prior"]
                ) == (direction, route, prior) and row["group"] in TEN]
                ordered = sorted(candidates, key=lambda row: (
                    row["delta_count"] if direction == "forward" else -row["delta_count"],
                    TEN.index(row["group"]),
                ))
                assert len(ordered) == 10
                rows.extend({"rank": i, **row} for i, row in enumerate(ordered, 1))
    return rows


def score_singles():
    rows, groups = collect(("anchor", "singles"))
    ranking = ranks(group_summaries(groups))
    selected = {route: [r["group"] for r in ranking if (
        r["direction"], r["route"], r["prior"]
    ) == ("forward", route, "A01") and r["rank"] <= 3] for route in ROUTES}
    atomic_json(OUT / "top3_selection.json", {
        "utc": utc_now_iso(), "selected": selected, "ranking_rule": RANK_RULE,
        "selection_rule": TOP_RULE, "registration_sha256": file_sha256(OUT / "registered_design.json"),
        "fit_seal_sha256": file_sha256(OUT / "fits_singles_seal.json"),
        "ranks": [{k: r[k] for k in ("direction", "route", "prior", "rank", "group", "delta_count")} for r in ranking],
    })
    return len(rows)


def bootstrap_indices(groups):
    """Pair draws by specimen across conditions, keeping original stratum sizes."""
    rng = np.random.default_rng(2026122299)
    strata = defaultdict(list)
    group = groups["forward", "4b", "A01", "baseline"]
    for i, sid in enumerate(IDS):
        strata[group[sid]["stratum"]].append(i)
    return np.concatenate([rng.choice(indices, size=(10000, len(indices))) for indices in strata.values()], axis=1)


def percentile95(values):
    finite = values[np.isfinite(values)]
    return [float(v) for v in np.quantile(finite, (0.025, 0.975))] if finite.size else [None, None]


def interaction(groups, samples):
    rows = []
    for route in ROUTES:
        for prior in PRIORS:
            tf = {group: outcomes(groups["forward", route, prior, group]).astype(int)
                  for group in ("baseline", "top3", *TEN)}
            tr = {group: outcomes(groups["reverse", route, prior, group]).astype(int)
                  for group in ("baseline", "top3")}
            total = tf["baseline"] - tr["baseline"]
            singles = sum(tf["baseline"] - tf[factor] for factor in TEN)
            residual = total - singles
            top_loss = tf["baseline"] - tf["top3"]
            top_gain = tr["top3"] - tr["baseline"]
            denominator = int(total.sum())
            den_bs = total[samples].sum(axis=1)
            # An explanation or recovery ratio is defined only for a positive joint loss.
            valid = den_bs > 0
            n_valid = int(valid.sum())
            rows.append({
                "route": route, "prior": prior, "tier1_pass": int(tf["baseline"].sum()),
                "tier2_pass": int(tr["baseline"].sum()),
                "joint_loss_count": denominator, "joint_loss_pp": float(total.mean() * 100),
                "joint_loss_bootstrap95_pp": percentile95(total[samples].mean(axis=1) * 100),
                "ten_forward_sum_count": int(singles.sum()), "ten_forward_sum_pp": float(singles.mean() * 100),
                "ten_forward_sum_bootstrap95_pp": percentile95(singles[samples].mean(axis=1) * 100),
                "nonadditive_residual_count": int(residual.sum()),
                "nonadditive_residual_pp": float(residual.mean() * 100),
                "nonadditive_residual_bootstrap95_pp": percentile95(residual[samples].mean(axis=1) * 100),
                "top3_forward_pass": int(tf["top3"].sum()),
                "top3_forward_loss_pp": float(top_loss.mean() * 100),
                "top3_explanation_pct": float(top_loss.sum() / denominator * 100) if denominator > 0 else None,
                "top3_explanation_bootstrap95_pct": percentile95(top_loss[samples].sum(axis=1)[valid] / den_bs[valid] * 100),
                "top3_reverse_pass": int(tr["top3"].sum()),
                "top3_reverse_gain_pp": float(top_gain.mean() * 100),
                "top3_recovery_pct": float(top_gain.sum() / denominator * 100) if denominator > 0 else None,
                "top3_recovery_bootstrap95_pct": percentile95(top_gain[samples].sum(axis=1)[valid] / den_bs[valid] * 100),
                "ratio_bootstrap_n_positive_denominator": n_valid,
            })
    return rows


def air_split(groups):
    rows = []
    for direction in DIRECTIONS:
        for route in ROUTES:
            for prior in PRIORS:
                members = {group: groups[direction, route, prior, group] for group in ("baseline", AIR, COMMON)}
                common1, independent3 = ("baseline", AIR) if direction == "forward" else (AIR, "baseline")
                independent = members[independent3]
                common = members[COMMON]
                draw_diff = tuple(sid for sid in IDS if independent[sid]["air_diff_ppm"] != 0.)
                draw_same = tuple(sid for sid in IDS if independent[sid]["air_diff_ppm"] == 0.)
                assert all(abs(row["air_cavity_ppm"]) == 3. and row["air_diff_ppm"] == 0.
                           for row in common.values())
                assert all(abs(independent[sid]["air_cavity_ppm"]) == 3.
                           and independent[sid]["air_cavity_ppm"] == common[sid]["air_cavity_ppm"] for sid in IDS)
                assert all(abs(independent[sid]["air_diff_ppm"]) == 6. for sid in draw_diff)
                assert all(independent[sid]["pass"] == common[sid]["pass"] for sid in draw_same)
                for effect, base, changed, ids in (
                    ("common_amplitude_1_to_3ppm", members[common1], common, IDS),
                    ("3ppm_common_to_independent", common, independent, IDS),
                    ("3ppm_common_to_independent_nonzero_differential_subset", common, independent, draw_diff),
                    ("3ppm_common_to_independent_zero_differential_subset", common, independent, draw_same),
                ):
                    rows.append({
                        "direction": direction, "route": route, "prior": prior, "effect": effect,
                        "n_zero_differential": len(draw_same), "n_nonzero_differential": len(draw_diff),
                        **paired(outcomes(base, ids), outcomes(changed, ids)),
                    })
    return rows


def score_final():
    rows, groups = collect(("anchor", "singles", "top3"))
    summary = group_summaries(groups)
    ranking = ranks(summary)
    top = read_json(OUT / "top3_selection.json")
    assert top["ranks"] == [{k: r[k] for k in ("direction", "route", "prior", "rank", "group", "delta_count")} for r in ranking]
    write_csv(OUT / "case_scores.csv", rows)
    write_csv(OUT / "combination_summary.csv", summary)
    write_csv(OUT / "factor_rankings.csv", ranking)
    write_csv(OUT / "top5_failure_decomposition.csv", [r for r in ranking if r["rank"] <= 5])
    air = air_split(groups)
    write_csv(OUT / "air_split_paired.csv", air)
    effects = interaction(groups, bootstrap_indices(groups))
    atomic_json(OUT / "interaction_and_top3.json", {
        "top3_selected": top["selected"], "effects": effects,
        "bootstrap": {"n": 10000, "seed": 2026122299, "method": "paired percentile, stratified by specimen"},
        "dominant_rule": DOMINANT_RULE,
    })
    return len(rows)
