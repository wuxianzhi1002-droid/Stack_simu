"""Validate and seal the 40 approved S0 checkpoints before reference scoring."""
from collections import defaultdict
import csv
from hashlib import sha256
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from s0_run import (
    CHAINS, ROUTES, RESULT, CODE, OUT, digest, read, write, checkpoints, verify_route,
    observation_cases, observation_path, array_hash, object_hash,
)
from design import workload
from inversion import ACCEPTANCE, ERROR_UNITS, LOWER, UPPER, observed_weights, fit_weights
from instrument_calibration import CALIBRATION
from fit_seven_v1 import NAMES
from physics_chain import FIT_DE03_JSON, SCORE_DE03_JSON

REASONS = ("nonconvergence", "film_near_boundary", "seven_parameter_disagreement", "competing_fringe")
REFS = ("theta_true", "theta_opt")

def validate_observations():
    out = {}
    with np.load(CALIBRATION, allow_pickle=False) as file:
        freq = file["nominal_wavenumber_m_inv"]
    for chain, seed, spec in observation_cases():
        path = observation_path(chain, seed)
        row = read(path.with_suffix(".json"))
        assert row["chain"] == chain and row["seed"] == seed
        assert row["spec"] == spec and row["spec_sha256"] == object_hash(spec)
        assert row["file_sha256"] == digest(path)
        with np.load(path, allow_pickle=False) as file:
            observed, floor = file["observed"], file["floor"]
        assert observed.shape == (2, 5, len(freq)) and floor.shape == (5,)
        assert np.isfinite(observed).all() and np.isfinite(floor).all() and (floor > 0).all()
        assert array_hash(observed) == row["observation_sha256"]
        assert array_hash(floor) == row["noise_floor_sha256"]
        low_keep, low_weights, evidence = observed_weights(observed[1], floor, 1e9 / freq)
        legacy_wls = fit_weights(abs(observed[1]) / floor[:, None]) > 0
        def describe(keep):
            return dict(sha256_numpy_bool_c_order=array_hash(keep), retained_by_roi=keep.sum(axis=1).tolist(),
                        discarded_by_roi=(~keep).sum(axis=1).tolist())
        out[chain, seed] = dict(manifest=row, observed_evidence=evidence,
                               shared_ols=describe(low_keep), shared_wls=describe(low_keep & (low_weights > 0)),
                               legacy_ols=describe(np.ones_like(low_keep)), legacy_wls=describe(legacy_wls))
    assert len(out) == 10 and len({v["manifest"]["observation_sha256"] for v in out.values()}) == 10
    return out

def seal_blind():
    run = read(RESULT / "run.json")
    assert run["requested_workers"] == 6
    for name, expected in run["source_fingerprints"].items():
        assert digest(CODE / name) == expected
    assert run["run_signature"] == object_hash(dict(sources=run["source_fingerprints"],
                                                    frozen_before=digest(RESULT / "frozen_before.json")))
    observations = validate_observations()
    expected_paths, hashes = set(), {}
    for chain, seed, spec, route, path in checkpoints():
        expected_paths.add(path.name)
        fingerprint = digest(path)
        entry = read(path)
        observation = observations[chain, seed]
        verify_route(entry, chain, seed, spec, route, observation["manifest"], run["run_signature"])
        mask = entry["spectral_mask"]
        assert mask["observed_low_snr"] == observation["observed_evidence"]
        style = "shared" if route in ("mask", "both") else "legacy"
        for solver in ("ols", "wls"):
            assert mask[solver] == observation[f"{style}_{solver}"]
        if style == "shared":
            assert mask["ols"] == mask["wls"]
        for method in entry["fit"]["methods"].values():
            candidates = method["full_candidates"]
            assert all(np.isfinite(candidate["parameters"]).all() and np.isfinite(candidate["rmse"])
                       for candidate in candidates)
            converged = [row for row in candidates if row["success"]]
            assert method["best"] == min(converged or candidates, key=lambda row: row["rmse"])
        hashes[path.name] = fingerprint
    assert {p.name for p in (RESULT / "checkpoints").glob("*.json")} == expected_paths
    assert len(hashes) == 40
    payload = dict(scope="S0 only", expected_cases=40, observation_count=10,
                   observation_manifest={f"{chain}/{seed}": value["manifest"]
                                         for (chain, seed), value in observations.items()}, checkpoints=hashes)
    seal_path = RESULT / "blind_seal.json"
    if seal_path.exists() and read(seal_path) != payload:
        raise ValueError("Existing blind seal differs")
    if not seal_path.exists():
        write(seal_path, payload)
    return payload, run

def score(seal):
    references = {
        "theta_true": np.asarray(read(SCORE_DE03_JSON)["generated"], dtype=float),
        "theta_opt": np.asarray(read(FIT_DE03_JSON)["finite_scan_8x"]["full"]["parameters"], dtype=float),
    }
    rows = []
    for name, fingerprint in seal["checkpoints"].items():
        path = RESULT / "checkpoints" / name
        assert digest(path) == fingerprint
        entry = read(path)
        methods = entry["fit"]["methods"]
        estimates = {m: np.array(record["best"]["parameters"]) for m, record in methods.items()}
        disagreement = bool(np.any(abs(estimates["ols"] - estimates["wls"]) * ERROR_UNITS >= ACCEPTANCE))
        for name, method in methods.items():
            estimate = estimates[name]
            best = method["best"]
            film_dist = np.minimum(estimate[3:] - LOWER[3:], UPPER[3:] - estimate[3:])
            flags = dict(nonconvergence=not best["success"],
                         film_near_boundary=bool(np.any(film_dist <= .05)),
                         seven_parameter_disagreement=disagreement,
                         competing_fringe=bool(method["competitive_fringe_candidates"]))
            blind = not any(flags.values())
            row = {k: entry[k] for k in ("chain", "seed", "route", "case_sha256", "observation_sha256", "wall_seconds")}
            masks = entry["spectral_mask"]
            row.update(scope="S0 only", method=name, estimate=estimate.tolist(), **flags,
                       blind_strict_ok=blind, reasons=[reason for reason, flag in flags.items() if flag],
                       mask_profile="shared_observed_low_snr" if masks["uses_shared_low_snr_mask"] else "original",
                       mask_sha256=masks[name]["sha256_numpy_bool_c_order"],
                       mask_retained_by_roi=masks[name]["retained_by_roi"],
                       mask_discarded_by_roi=masks[name]["discarded_by_roi"])
            for reference, truth in references.items():
                error = (estimate - truth) * ERROR_UNITS
                accurate = bool(np.all(abs(error) < ACCEPTANCE))
                row[reference] = truth.tolist()
                row[f"error_vs_{reference}"] = error.tolist()
                row[f"acc_strict_{reference}"] = accurate
                row[f"joint_strict_{reference}"] = accurate and blind
            rows.append(row)
    assert len(rows) == 80
    return rows

def summary(rows, seal):
    by_group = defaultdict(list)
    for row in rows:
        by_group[row["chain"], row["route"], row["method"]].append(row)
    comparable = {(r["chain"], r["seed"], r["method"]): r for r in rows if r["route"] == "orig"}
    groups = []
    for (chain, route, method), group in by_group.items():
        assert sorted(row["seed"] for row in group) == list(range(5))
        for ref in REFS:
            error = np.abs([row[f"error_vs_{ref}"] for row in group])
            acc = sum(row[f"acc_strict_{ref}"] for row in group)
            blind = sum(row["blind_strict_ok"] for row in group)
            joint = sum(row[f"joint_strict_{ref}"] for row in group)
            pairs = [(comparable[chain, row["seed"], method][f"joint_strict_{ref}"], row[f"joint_strict_{ref}"])
                     for row in group]
            groups.append(dict(chain=chain, route=route, method=method, reference=ref, n=len(group),
                               joint_accuracy_pass_count=acc, joint_accuracy_pass_rate=acc/len(group),
                               blind_quality_pass_count=blind, blind_quality_pass_rate=blind/len(group),
                               joint_accept_count=joint, joint_accept_rate=joint/len(group),
                               reason_rates={k: sum(row[k] for row in group)/len(group) for k in REASONS},
                               abs_error_median=np.median(error, axis=0).tolist(),
                               abs_error_q95=np.quantile(error, .95, axis=0, method="linear").tolist(),
                               mask_retained_points_by_seed={str(row["seed"]): sum(row["mask_retained_by_roi"]) for row in group},
                               mask_discarded_points_by_seed={str(row["seed"]): sum(row["mask_discarded_by_roi"]) for row in group},
                               joint_accept_gains_vs_orig=sum(not before and after for before, after in pairs),
                               joint_accept_losses_vs_orig=sum(before and not after for before, after in pairs)))
    assert len(groups) == 32
    return dict(scope="S0 only", primary_reference="theta_true", scored_observations=10,
                checkpoint_count=len(seal["checkpoints"]), csv_rows=len(rows), parameter_order=NAMES,
                error_units=["nm", "deg", "deg", "nm", "nm", "nm", "nm"],
                acceptance=ACCEPTANCE.tolist(), groups=groups,
                limitations=[
                    "Five paired seeds per chain. Q95 is a descriptive linear sample quantile.",
                    "orig and mask have one refined candidate per method, limiting competing fringe detection.",
                    "The legacy routes retain their original WLS effective-point selection; mask and both share the OLS/WLS low-SNR mask.",
                ])

def timing(seal, run):
    entries = [read(RESULT / "checkpoints" / name) for name in seal["checkpoints"]]
    stats = {}
    for route in ROUTES:
        matching = [row["wall_seconds"] for row in entries if row["route"] == route]
        stats[route] = dict(n=len(matching), mean_s=float(np.mean(matching)),
                            median_s=float(np.median(matching)), min_s=min(matching), max_s=max(matching))
    edges = sorted(edge for row in entries for edge in ((row["started_epoch_s"], 1), (row["finished_epoch_s"], -1)))
    concurrency, peak, weighted_s = 0, 0, 0.
    last_epoch = edges[0][0]
    for epoch, delta in edges:
        weighted_s += (epoch - last_epoch) * concurrency
        last_epoch = epoch
        concurrency += delta
        peak = max(peak, concurrency)
    assert concurrency == 0 and peak <= 6
    old = read(OUT / "benchmark.json")
    cost = {"both": stats["both"]["mean_s"],
            "complex": old["parallel_case_seconds"]["complex"],
            "map": old["parallel_case_seconds"]["map"]}
    cost_origin = {"both": "this S0 run, mean over all ten observations",
                   "complex": "earlier six-process qualification, one noisy complex witness",
                   "map": "earlier six-process qualification, one noisy MAP all-four calibration witness"}
    estimates = {}
    for stage in ("S1", "S2", "S3"):
        planned = [row for row in workload() if row["stage"] == stage and not row.get("requires_passing_center")]
        counts = {key: sum(("both" if row["mode"] in ("real_proj", "phase_corr_cal") else row["mode"]) == key
                           for row in planned) for key in cost}
        details = {name: sum(row["group"] == name for row in planned) for name in sorted({row["group"] for row in planned})}
        jobs = sorted([cost[key] for key, n in counts.items() for _ in range(n)], reverse=True)
        slots = [0.] * 6
        for seconds in jobs:
            i = slots.index(min(slots))
            slots[i] += seconds
        estimates[stage] = dict(paired_fit_count=len(planned), group_counts=details, cost_class_counts=counts,
                                predicted_wall_s=max(slots) + old["parallel_startup_and_tail_seconds"],
                                balanced_work_over_six_s=sum(jobs)/6)
    return dict(scope="S0 only", completed_fit_pairs=40, completed_observations=10,
                actual_execution_wall_seconds=run["execution_wall_seconds"],
                actual_fitting_pool_wall_seconds=run["fitting_pool_wall_seconds"],
                actual_first_to_last_fit_wall_seconds=edges[-1][0]-edges[0][0],
                worker_seconds=weighted_s, peak_fit_concurrency=peak,
                distinct_fit_pids=len({r["pid"] for r in entries}),
                mean_fit_concurrency=weighted_s/(edges[-1][0]-edges[0][0]),
                route_single_case_timing=stats, future_cost_seconds=cost,
                future_cost_origins=cost_origin, future_stages=estimates,
                timing_assumption="Six reusable concurrent slots, greedily scheduled longest estimate first, plus original mixed-wave startup/tail. S1 has center+M1/M2 only. Reference-estimator and MAP costs extrapolate proxies. Generation, variation in iteration counts and pairing placement can shift real time.",
                reused_checkpoints_in_latest_session=run["reused_checkpoints"])

def main():
    seal, run = seal_blind()
    rows = score(seal)
    path = RESULT / "s0_all_cases.csv"
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows({k: json.dumps(v) if isinstance(v, list) else v for k,v in row.items()} for row in rows)
    temp.replace(path)
    write(RESULT / "s0_summary.json", summary(rows, seal))
    write(RESULT / "s0_timing_and_estimates.json", timing(seal, run))
    print("Validated 40 checkpoints and scored 80 S0 estimates.", flush=True)

if __name__ == "__main__":
    main()

