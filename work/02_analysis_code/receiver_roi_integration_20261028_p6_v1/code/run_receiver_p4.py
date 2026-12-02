"""Resumable P4 M0 blind inversion for the receiver-integration task.

Only complete P3 observations enter this program. Truth/generation records and
previous fits are deliberately outside its interface. One invocation advances
one bounded block and persists DE state at generation boundaries.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import time
import traceback
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.optimize._differentialevolution import DifferentialEvolutionSolver

from inverse_backend_v2 import FD, HI, LO, NAMES, SCALE, UnknownFilm
from qualification_v2 import qualify

TASK = "TASK_RECEIVER_ROI_INTEGRATION_20261027_01"
VERSION = "receiver_roi_integration_20261028_p6_v1"
P3_VERSION = "v4r18_accel_v4"
CASES = {
    "A_D47": {"kind": "A", "fiber_diameter_m": 47e-6, "pupil_diameter_m": 5.08e-3,
              "offset_xy_m": [0.0, 0.0], "defocus_m": 0.0},
    "B0": {"kind": "B0"},
    "A_Yp": {"kind": "A", "fiber_diameter_m": 50e-6, "pupil_diameter_m": 5.08e-3,
             "offset_xy_m": [0.0, 1.25e-6], "defocus_m": 0.0},
}
SEEDS = (2026102601, 2026102602)
MAX_GENERATIONS = 1000
POPULATION_SIZE = 56
SOFT_BUDGET_SECONDS = 3300.0


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def atomic_json(path: Path, value) -> None:
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False,
                               allow_nan=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def notify(out: Path, started: float, stage: str, **fields) -> None:
    payload = {"task_id": TASK, "version": VERSION, "stage": stage,
               "elapsed_seconds": time.monotonic() - started, **fields}
    atomic_json(out / "progress.json", payload)
    print(json.dumps(payload, ensure_ascii=False, allow_nan=False), flush=True)


def read_p3_input(case_id: str, observation: Path, report_path: Path,
                  continuation_path: Path):
    if case_id not in CASES:
        raise ValueError(f"case not authorized: {case_id}")
    observation = observation.resolve()
    report_path = report_path.resolve()
    continuation_path = continuation_path.resolve()
    c = json.loads(continuation_path.read_text(encoding="utf-8"))
    r = json.loads(report_path.read_text(encoding="utf-8"))
    if c.get("task_id") != TASK or c.get("version") != P3_VERSION:
        raise RuntimeError("P3 continuation identity mismatch")
    if c.get("case_id") != case_id or c.get("stage") != "P3" or c.get("status") != "complete":
        raise RuntimeError("P3 continuation is not a completed matching spectrum")
    if r.get("task_id") != TASK or r.get("version") != P3_VERSION or r.get("case_id") != case_id:
        raise RuntimeError("P3 report identity mismatch")
    if r.get("stage") != "P3" or r.get("status") != "complete":
        raise RuntimeError("P3 report not complete/holdout-qualified")
    if int(r.get("roi_count", -1)) != 5 or int(r.get("output_points_per_roi", -1)) != 20001:
        raise RuntimeError("P3 report shape mismatch")
    if list(r.get("wavelength_nm", [])) != [200.0, 600.0]:
        raise RuntimeError("P3 wavelength range mismatch")
    obs_sha = sha(observation)
    if c.get("full_spectrum_sha256") != obs_sha:
        raise RuntimeError("P3 continuation does not bind the selected observation")
    if c.get("spectrum_report_sha256") != sha(report_path):
        raise RuntimeError("P3 continuation does not bind the selected report")
    if r.get("spectral_fullband_sha256") != obs_sha:
        raise RuntimeError("P3 report does not bind the selected observation")
    with np.load(observation, allow_pickle=False) as z:
        required = {"wavelength_nm", "spectra", "sample_detector", "reference_detector"}
        if not required.issubset(z.files):
            raise RuntimeError(f"P3 NPZ missing required arrays: {sorted(required-set(z.files))}")
        axis = z["wavelength_nm"].copy()
        obs = z["spectra"].copy()
        sample = z["sample_detector"].copy()
        reference = z["reference_detector"].copy()
    expected_axis = np.linspace(200.0, 600.0, 20001, dtype=np.float64)
    if axis.dtype != np.float64 or not np.array_equal(axis, expected_axis):
        raise RuntimeError("P3 wavelength axis is not the frozen 20001-point grid")
    if obs.dtype != np.float64 or obs.shape != (5, 20001) or not np.isfinite(obs).all():
        raise RuntimeError("P3 observation has invalid shape/type/finiteness")
    if not np.isfinite(sample).all() or not np.isfinite(reference).all() or np.any(reference <= 0):
        raise RuntimeError("P3 detector arrays invalid")
    closure = float(np.max(np.abs(obs - sample / reference)))
    if closure > 1e-12:
        raise RuntimeError(f"sample/reference ratio closure failed: {closure}")
    holds = r.get("holdouts")
    holdout_max = r.get("holdout_max_abs_R")
    if (not isinstance(holds, list) or len(holds) != 8 or
            not all(np.isfinite(x.get("max_abs_R", np.nan)) for x in holds) or
            not np.isfinite(holdout_max)):
        raise RuntimeError("P3 holdout evidence missing/invalid")
    holdout_max = float(holdout_max)
    if holdout_max > 2e-5:
        raise RuntimeError(f"P3 holdout gate failed: {holdout_max}")
    return obs, axis, {"observation": str(observation), "observation_sha256": obs_sha,
                       "report": str(report_path), "report_sha256": sha(report_path),
                       "continuation": str(continuation_path),
                       "continuation_sha256": sha(continuation_path),
                       "p3_holdout_max_abs_R": holdout_max,
                       "sample_reference_ratio_max_abs": closure}


def package_files(root: Path):
    manifest_path = root / "package_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("task_id") != TASK or manifest.get("version") != VERSION:
        raise RuntimeError("P4 package manifest identity mismatch")
    for rel, expected in manifest["files"].items():
        p = root / rel
        if not p.is_file() or sha(p) != expected:
            raise RuntimeError(f"P4 package hash mismatch: {rel}")
    return sha(manifest_path), manifest


def profile_candidates(g, out: Path, notify_fn):
    grid = np.linspace(95.0, 105.0, 501, dtype=np.float64)
    templates = ([.2, .8, .7, .3], [.8, .2, .3, .7], [.5, .5, .5, .5])
    profiles, params, starts = [], [], []
    for k, fraction in enumerate(templates):
        films = LO[3:] + np.asarray(fraction, dtype=np.float64) * (HI[3:] - LO[3:])
        candidates = np.column_stack((grid, np.zeros((len(grid), 2)),
                                      np.tile(films, (len(grid), 1))))
        costs = g.energies(candidates)
        profiles.append(costs)
        params.append(candidates)
        minima = [i for i in range(1, 500)
                  if costs[i] <= costs[i - 1] and costs[i] <= costs[i + 1]] + [0, 500]
        for rank, i in enumerate(sorted(minima, key=lambda j: costs[j])[:4], 1):
            starts.append({"source": f"film_template_{k+1}_profile_minimum_{rank}",
                           "parameters": candidates[i].tolist(), "mse": float(costs[i]),
                           "grid_index": int(i)})
        notify_fn("profile_scan", template=k + 1, templates=3,
                  grid_points=len(grid), selected_profile_starts=len(starts))
    np.savez_compressed(out / "profile_scan.npz", L_grid_um=grid,
                         parameters=np.stack(params), mse=np.stack(profiles))
    atomic_json(out / "profile_starts.json", starts)
    return starts


def select_pool(items, limit=12):
    order = sorted(range(len(items)), key=lambda i: items[i]["mse"])
    selected, records = [], []
    for rank, idx in enumerate(order, 1):
        item = items[idx]
        u = np.asarray(item["parameters"], dtype=np.float64)
        duplicate = any(np.array_equal(u, np.asarray(items[j]["parameters"], dtype=np.float64))
                        for j in selected)
        accepted = not duplicate and len(selected) < limit
        if accepted:
            selected.append(idx)
        records.append({"rank_by_MSE": rank, "pool_index": idx,
                        "source": item["source"], "MSE": float(item["mse"]),
                        "parameters": u.tolist(), "accepted": accepted,
                        "rejection_reason": ("exact_duplicate" if duplicate else
                                             (None if accepted else "candidate_cap_12"))})
    return [items[i] for i in selected], records


def save_de_checkpoint(out: Path, case_id: str, seed: int, input_hashes: dict,
                       population: np.ndarray, generation: int, rng_state: dict,
                       energies: np.ndarray, converged: bool, elapsed: float):
    np.savez_compressed(out / "de_checkpoint.npz", population=population,
                        population_energies=energies)
    atomic_json(out / "de_checkpoint.json", {
        "task_id": TASK, "version": VERSION, "case_id": case_id, "seed": seed,
        "stage": "DE", "completed_generations": generation,
        "max_generations": MAX_GENERATIONS, "rng_bit_generator_state": rng_state,
        "input_hashes": input_hashes, "converged": bool(converged),
        "elapsed_seconds_accumulated": elapsed,
    })


def finalize_de(out: Path, case_id: str, seed: int, input_hashes: dict,
                population: np.ndarray, energies: np.ndarray, generation: int,
                converged: bool, elapsed: float) -> dict:
    """Materialize the immutable DE result from a completed solver/checkpoint."""
    population = np.asarray(population, dtype=np.float64)
    energies = np.asarray(energies, dtype=np.float64)
    if population.shape != (POPULATION_SIZE, 7) or energies.shape != (POPULATION_SIZE,):
        raise RuntimeError("completed DE state has invalid population dimensions")
    if not (np.isfinite(population).all() and np.isfinite(energies).all()):
        raise RuntimeError("completed DE state contains non-finite values")
    np.savez_compressed(out / "global_population.npz", population=population,
                        population_energies=energies)
    best = int(np.argmin(energies))
    result = {
        "task_id": TASK, "version": VERSION, "case_id": case_id, "seed": seed,
        "parameters": population[best].tolist(), "MSE": float(energies[best]),
        "generations": int(generation), "converged": bool(converged),
        "stop_reason": "scipy_convergence_criterion" if converged else f"generation_limit_{MAX_GENERATIONS}",
        "success": bool(converged),
        "message": "converged by SciPy population-energy criterion" if converged
                   else "maximum generation count reached without convergence",
        "population": population.tolist(), "population_energies": energies.tolist(),
        "initialization_sha256": sha(out / "initialization.npz"),
        "input_hashes": input_hashes, "elapsed_seconds": float(elapsed),
    }
    atomic_json(out / "global.json", result)
    return result


def run_de(g, out: Path, case_id: str, seed: int, input_hashes: dict,
           started: float, soft_budget: float, progress):
    checkpoint_json = out / "de_checkpoint.json"
    checkpoint_npz = out / "de_checkpoint.npz"
    prior_cont = out / "continuation.json"
    generation0 = 0
    total_de_seconds = 0.0
    if checkpoint_json.exists() or checkpoint_npz.exists():
        if not (checkpoint_json.is_file() and checkpoint_npz.is_file()):
            raise RuntimeError("partial DE checkpoint pair; preserve and diagnose")
        state = json.loads(checkpoint_json.read_text(encoding="utf-8"))
        for key, value in {"task_id": TASK, "version": VERSION, "case_id": case_id,
                           "seed": seed, "stage": "DE", "input_hashes": input_hashes}.items():
            if state.get(key) != value:
                raise RuntimeError(f"DE checkpoint identity mismatch: {key}")
        with np.load(checkpoint_npz, allow_pickle=False) as z:
            population = z["population"].copy()
            saved_energies = z["population_energies"].copy()
        if population.shape != (POPULATION_SIZE, 7) or not np.isfinite(population).all():
            raise RuntimeError("DE checkpoint population invalid")
        generation0 = int(state["completed_generations"])
        total_de_seconds = float(state["elapsed_seconds_accumulated"])
        if bool(state.get("converged")) or generation0 >= MAX_GENERATIONS:
            finalize_de(out, case_id, seed, input_hashes, population,
                        saved_energies, generation0, bool(state.get("converged")),
                        total_de_seconds)
            return "complete", generation0, total_de_seconds
        rng = np.random.default_rng()
        rng.bit_generator.state = state["rng_bit_generator_state"]
        init_population = population
    else:
        start_rng = np.random.default_rng(seed)
        population = start_rng.uniform(LO, HI, size=(POPULATION_SIZE, 7))
        extra = start_rng.uniform(LO, HI, size=(4, 7))
        np.savez_compressed(out / "initialization.npz", population=population,
                             extra_local_starts=extra)
        np.save(out / "extra_local_starts.npy", extra, allow_pickle=False)
        rng = np.random.default_rng(seed)
        init_population = population
        atomic_json(out / "initialization.json", {
            "task_id": TASK, "version": VERSION, "case_id": case_id,
            "seed": seed, "method": "fresh independent bounds-uniform population and local starts",
            "population_size": POPULATION_SIZE, "population_shape": [POPULATION_SIZE, 7],
            "rng": "NumPy default_rng(seed)", "population_sha256": sha(out / "initialization.npz"),
            "input_hashes": input_hashes})

    solver = DifferentialEvolutionSolver(
        lambda x: g.energies(x.T), list(zip(LO, HI)), rng=rng,
        maxiter=MAX_GENERATIONS - generation0, tol=1e-8, atol=0.0,
        updating="deferred", vectorized=True, polish=False,
        init=init_population, popsize=8)
    de_started = time.monotonic()
    generation = generation0
    trace_path = out / "de_trace.jsonl"
    while generation < MAX_GENERATIONS:
        if time.monotonic() - started >= soft_budget:
            converged = solver.converged()
            physical_pop = solver._scale_parameters(solver.population)
            save_de_checkpoint(out, case_id, seed, input_hashes, physical_pop,
                               generation, solver.random_number_generator.bit_generator.state,
                               solver.population_energies, converged,
                               total_de_seconds + time.monotonic() - de_started)
            atomic_json(prior_cont, {"task_id": TASK, "version": VERSION,
                        "case_id": case_id, "seed": seed, "status": "paused_soft_budget",
                        "stage": "DE", "completed_generations": generation,
                        "total_generations": MAX_GENERATIONS,
                        "input_hashes": input_hashes})
            return "paused", generation, total_de_seconds + time.monotonic() - de_started
        try:
            best_x, best_energy = next(solver)
        except StopIteration:
            break
        generation += 1
        rel_spread = float(np.std(solver.population_energies) /
                           max(abs(float(np.mean(solver.population_energies))), 1e-300))
        converged = bool(solver.converged())
        trace_row = {"generation": generation, "max_generations": MAX_GENERATIONS,
                     "relative_energy_spread": rel_spread,
                     "converged_by_scipy_criterion": converged,
                     "best_MSE": float(best_energy),
                     "elapsed_seconds": time.monotonic() - started}
        with trace_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(trace_row, allow_nan=False) + "\n")
        progress("global_DE", generation=generation, total=MAX_GENERATIONS,
                 relative_energy_spread=rel_spread, converged=converged)
        if converged or generation >= MAX_GENERATIONS:
            break
    elapsed = total_de_seconds + time.monotonic() - de_started
    final_pop = solver._scale_parameters(solver.population)
    energies = solver.population_energies.copy()
    finalize_de(out, case_id, seed, input_hashes, final_pop, energies, generation,
                bool(solver.converged()), elapsed)
    return "complete", generation, elapsed


def run(args):
    root = Path(__file__).resolve().parent.parent
    out = Path(args.output).resolve()
    if args.case_id not in CASES or args.seed not in SEEDS:
        raise ValueError("case or pre-registered seed not authorized")
    if args.soft_budget <= 0 or args.soft_budget > SOFT_BUDGET_SECONDS:
        raise ValueError("soft budget must be in (0,3300] seconds")
    if not out.is_dir():
        raise FileNotFoundError(f"output directory must be created by launcher: {out}")
    started = time.monotonic()
    progress = lambda stage, **kw: notify(out, started, stage, case_id=args.case_id,
                                          seed=args.seed, **kw)
    package_sha, package = package_files(root)
    obs, axis, input_hashes = read_p3_input(args.case_id, Path(args.observation),
                                           Path(args.spectrum_report),
                                           Path(args.continuation))
    known_path = root / "data/known.json"
    known = json.loads(known_path.read_text(encoding="utf-8"))
    forbidden = {"gap_um", "beta_x_deg", "beta_y_deg", "hsq_nm", "pss_nm",
                 "soc_nm", "tio2_nm", "case", "truth", "film_nm"}
    if forbidden.intersection(known):
        raise RuntimeError("known-only P4 configuration contains unknown/truth fields")
    input_hashes.update({"known_config_sha256": sha(known_path),
                         "instrument_json_sha256": sha(root / "data/instrument.json"),
                         "instrument_npz_sha256": sha(root / "data/instrument.npz"),
                         "reference_calibration_sha256": sha(root / "data/reference_calibration.npz"),
                         "p4_package_manifest_sha256": package_sha})
    state_path = out / "continuation.json"
    if state_path.exists():
        old = json.loads(state_path.read_text(encoding="utf-8"))
        if old.get("task_id") != TASK or old.get("version") != VERSION:
            raise RuntimeError("P4 continuation identity mismatch")
        if old.get("case_id") != args.case_id or old.get("seed") != args.seed:
            raise RuntimeError("P4 continuation case/seed mismatch")
        if old.get("input_hashes") != input_hashes:
            raise RuntimeError("P4 continuation input hashes changed")
        if old.get("status") == "complete":
            raise RuntimeError("this case/seed is already complete; refusing duplicate fit")
    else:
        atomic_json(state_path, {"task_id": TASK, "version": VERSION,
                    "case_id": args.case_id, "seed": args.seed,
                    "status": "initializing", "stage": "qualification",
                    "input_hashes": input_hashes})
    progress("initializing", p3_holdout_max_abs_R=input_hashes["p3_holdout_max_abs_R"])
    g = UnknownFilm(config=known, backend="cuda", chunk=2)
    g.b.set_observations(obs)
    if not (np.array_equal(g.b.host(g.b.axis), axis) and g.b.observed.shape == (5, 20001)):
        raise RuntimeError("M0 axis/shape differs from selected P3 observation")
    qualification_path = out / "qualification.json"
    if not qualification_path.exists():
        q0 = g.forward_candidates
        qualification = qualify(g, out)
        if not qualification.get("passed"):
            raise RuntimeError("off-truth CPU/GPU M0 qualification failed")
        qualification["qualification_forward_candidates"] = g.forward_candidates - q0
        qualification["task_id"] = TASK
        qualification["p4_version"] = VERSION
        atomic_json(qualification_path, qualification)
    else:
        qualification = json.loads(qualification_path.read_text(encoding="utf-8"))
        if qualification.get("passed") is not True or qualification.get("task_id") != TASK:
            raise RuntimeError("qualification record is not a matching passed record")

    if (out / "global.json").is_file():
        de = json.loads((out / "global.json").read_text(encoding="utf-8"))
        if de.get("task_id") != TASK or de.get("version") != VERSION or de.get("input_hashes") != input_hashes:
            raise RuntimeError("saved DE output identity mismatch")
        generations = int(de["generations"])
        de_seconds = float(de["elapsed_seconds"])
    else:
        status, generations, de_seconds = run_de(
            g, out, args.case_id, args.seed, input_hashes, started, args.soft_budget, progress)
        if status == "paused":
            progress("paused_soft_budget", generation=generations,
                     total=MAX_GENERATIONS, DE_seconds_accumulated=de_seconds)
            return 75
        de = json.loads((out / "global.json").read_text(encoding="utf-8"))
    if not (out / "local_candidates.json").exists():
        rng = np.random.default_rng(args.seed)
        population = rng.uniform(LO, HI, size=(POPULATION_SIZE, 7))
        extra = rng.uniform(LO, HI, size=(4, 7))
        if not (out / "extra_local_starts.npy").is_file():
            raise RuntimeError("local-start record missing after DE; refusing to regenerate")
        saved_extra = np.load(out / "extra_local_starts.npy", allow_pickle=False)
        if not np.array_equal(extra, saved_extra):
            raise RuntimeError("fresh local starts do not match pre-registered seed")
        items = [{"source": f"DE_best_{rank+1}",
                  "parameters": de["population"][i]}
                 for rank, i in enumerate(np.argsort(de["population_energies"])[:8])]
        items.extend({"source": f"fresh_random_local_{i+1}",
                      "parameters": extra[i].tolist()} for i in range(4))
        profile = profile_candidates(g, out, progress)
        items.extend(profile)
        costs = g.energies(np.asarray([x["parameters"] for x in items], dtype=np.float64))
        for item, cost in zip(items, costs):
            item["mse"] = float(cost)
        chosen, ranked = select_pool(items, limit=12)
        atomic_json(out / "candidate_selection.json", {
            "deduplication": "exact seven-parameter vector",
            "candidate_pool_count": len(items), "selected_count": len(chosen),
            "max_local_fits": 12, "selected": chosen, "ranked_pool": ranked})
        atomic_json(out / "local_candidates.json", {"completed": [], "pending": chosen})

    local = json.loads((out / "local_candidates.json").read_text(encoding="utf-8"))
    selection = json.loads((out / "candidate_selection.json").read_text(encoding="utf-8"))
    selected = selection["selected"]
    completed = local.get("completed", []) if isinstance(local, dict) else local
    done_sources = {x["start_source"] for x in completed}
    local_started = time.monotonic()
    for i, item in enumerate(selected, 1):
        if item["source"] in done_sources:
            continue
        if time.monotonic() - started >= args.soft_budget:
            atomic_json(out / "continuation.json", {"task_id": TASK, "version": VERSION,
                        "case_id": args.case_id, "seed": args.seed,
                        "status": "paused_soft_budget", "stage": "local",
                        "completed_local_fits": len(completed), "selected_local_fits": len(selected),
                        "input_hashes": input_hashes})
            progress("paused_soft_budget", stage_detail="local", completed=len(completed), total=len(selected))
            return 75
        start = np.asarray(item["parameters"], dtype=np.float64)
        fit = least_squares(lambda x: g.evaluate_local(x)[0], start / SCALE,
                            jac=lambda x: g.evaluate_local(x)[1],
                            bounds=(LO / SCALE, HI / SCALE), max_nfev=100,
                            ftol=1e-11, xtol=1e-11, gtol=1e-10)
        residual, jac = g.evaluate_local(fit.x)
        row = {"rank": i, "start_source": item["source"],
               "start_parameters": start.tolist(),
               "parameters": (fit.x * SCALE).tolist(), "success": bool(fit.success),
               "status": int(fit.status), "nfev": int(fit.nfev),
               "njev": int(fit.njev) if fit.njev is not None else None,
               "message": str(fit.message),
               "RMSE": float(np.sqrt(np.mean(residual ** 2))),
               "max_abs_residual": float(np.max(np.abs(residual))),
               "scaled_Jacobian_singular_values": np.linalg.svd(jac, compute_uv=False).tolist()}
        completed.append(row)
        done_sources.add(item["source"])
        atomic_json(out / "local_candidates.json", {"completed": completed,
                    "pending": [x for x in selected if x["source"] not in done_sources]})
        progress("local_fit", candidate=i, total=len(selected), RMSE=row["RMSE"],
                 success=row["success"], nfev=row["nfev"])

    completed.sort(key=lambda x: x["RMSE"])
    best = completed[0]
    prediction = g.b.host(g.predict(np.asarray(best["parameters"])[None])[0])
    observed = g.b.host(g.b.observed)
    residual = prediction - observed
    np.savez_compressed(out / "joint_spectra.npz", wavelength_nm=axis,
                         observed=observed, predicted=prediction, residual=residual)
    summary = {"task_id": TASK, "version": VERSION, "stage": "P4_M0_complete",
               "case_id": args.case_id, "seed": args.seed, "best": best,
               "local_candidate_count": len(completed), "DE_converged": bool(de["converged"]),
               "DE_stop_reason": de["stop_reason"], "DE_generations": int(de["generations"]),
               "DE_seconds_accumulated": float(de_seconds),
               "total_elapsed_seconds_this_block": time.monotonic() - started,
               "forward_candidate_count": int(g.forward_candidates),
               "spatial_forward_calls": 0, "observation_shape": list(observed.shape),
               "wavelength_range_nm": [float(axis[0]), float(axis[-1])],
               "finite_arrays": bool(np.isfinite(observed).all() and
                                      np.isfinite(prediction).all() and
                                      np.isfinite(residual).all()),
               "input_hashes": input_hashes,
               "interpretation_limit": "Noiseless conditional M0 recovery; finite search is not experimental accuracy or a global uniqueness certificate."}
    atomic_json(out / "summary.json", summary)
    atomic_json(out / "continuation.json", {"task_id": TASK, "version": VERSION,
                "case_id": args.case_id, "seed": args.seed, "status": "complete",
                "stage": "P4_M0", "completed_local_fits": len(completed),
                "selected_local_fits": len(selected), "input_hashes": input_hashes,
                "summary_sha256": sha(out / "summary.json"),
                "joint_spectra_sha256": sha(out / "joint_spectra.npz")})
    progress("complete", RMSE=best["RMSE"], DE_converged=de["converged"],
             generations=de["generations"], local_fits=len(completed))
    return 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--case-id", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--observation", required=True)
    p.add_argument("--spectrum-report", required=True)
    p.add_argument("--continuation", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--soft-budget", type=float, default=SOFT_BUDGET_SECONDS)
    args = p.parse_args()
    out = Path(args.output).resolve()
    try:
        return run(args)
    except Exception as e:
        if out.is_dir():
            atomic_json(out / "failure.json", {"task_id": TASK, "version": VERSION,
                        "case_id": args.case_id, "seed": args.seed, "status": "failed",
                        "exception_type": type(e).__name__, "error": str(e),
                        "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    raise SystemExit(main())
