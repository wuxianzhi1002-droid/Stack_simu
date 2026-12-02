"""Five-ROI joint inversion using differential evolution and bounded least squares."""
import argparse
import json
from pathlib import Path
import time

import numpy as np
from scipy.fft import rfftfreq
from scipy.optimize import differential_evolution, least_squares
from scipy.signal import find_peaks
from scipy.stats import qmc

from fit_seven_v1 import (
    BANDS, GEOMETRY, INSTRUMENT, LOWER, NAMES, OBSERVATION, SCALE, STEP_M, UPPER,
    PointModel, hash_file, load, projection, read_reference, refine, rms,
)

SEED = 20261011
POPULATION = 56
GENERATIONS = 40
DECIMATION = 24
PROFILE_CELLS = 500
LOCAL_LIMIT = 12
LOCAL_NFEV = 100


def save(path, record):
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def objective(model, observed):
    def residual(scaled):
        return (model.evaluate(scaled * SCALE) - observed).ravel()
    return residual


def initialize(energy, output):
    lower = LOWER / SCALE
    upper = UPPER / SCALE
    population = np.random.default_rng(SEED).uniform(lower, upper, (POPULATION, len(NAMES)))
    step = (UPPER[0] - LOWER[0]) / PROFILE_CELLS
    gaps = LOWER[0] + (np.arange(PROFILE_CELLS) + 0.5) * step
    fractions = qmc.LatinHypercube(d=4, seed=SEED).random(3)
    films = qmc.scale(fractions, LOWER[3:], UPPER[3:])
    profiles, seeds = [], []
    for film in films:
        physical = np.column_stack([gaps, np.zeros((len(gaps), 2)),
                                    np.broadcast_to(film, (len(gaps), len(film)))])
        scaled = physical / SCALE
        costs = np.array([energy(candidate) for candidate in scaled])
        minima = np.r_[find_peaks(-costs)[0], 0, len(costs) - 1]
        order = minima[np.argsort(costs[minima], kind="stable")[:4]]
        seeds.extend(scaled[order])
        profiles.append(costs)
    population[:len(seeds)] = seeds
    np.savez_compressed(output / "initialization.npz", population=population * SCALE,
                        profile_seeds=np.array(seeds) * SCALE, profile_gap_um=gaps,
                        profile_films_nm=films, profile_mse=np.array(profiles))
    return population, seeds


def global_search(energy, population, output):
    history = [{"generation": 0, "mse": min(energy(x) for x in population)}]

    def track(intermediate_result):
        history.append({"generation": int(intermediate_result.nit),
                        "mse": float(intermediate_result.fun)})
        print(f"DE {intermediate_result.nit:02d}/{GENERATIONS}, "
              f"best RMS {np.sqrt(intermediate_result.fun):.8g}", flush=True)

    result = differential_evolution(
        energy, list(zip(LOWER / SCALE, UPPER / SCALE)), init=population, seed=SEED,
        maxiter=GENERATIONS, tol=1e-8, atol=0, updating="deferred", polish=False,
        callback=track,
    )
    save(output / "global.json", {
        "parameters": (result.x * SCALE).tolist(), "mse": float(result.fun),
        "success": bool(result.success), "message": str(result.message),
        "generations": int(result.nit), "nfev": int(result.nfev), "history": history,
        "population": (result.population * SCALE).tolist(),
        "population_mse": result.population_energies.tolist(),
    })
    return result


def local_search(residual, result, seeds, output):
    order = np.argsort(result.population_energies, kind="stable")[:8]
    candidates = [("de", x) for x in result.population[order]]
    candidates.extend(("profile", x) for x in seeds)
    initial_rms = [rms(residual(x)) for _, x in candidates]
    ordered = sorted(zip(candidates, initial_rms), key=lambda row: row[1])
    selected, used_bins = [], set()
    # Give the best evolved candidate its own slot even when a profile
    # candidate in the same 0.01 um bin has a smaller starting residual.
    best_de = next(row for row in ordered if row[0][0] == "de")
    best_profile = next(row for row in ordered if row[0][0] == "profile")
    for (source, candidate), error in [best_de, best_profile, *ordered]:
        key = round(float(candidate[0] * SCALE[0]), 2)
        if key in used_bins and not (len(selected) == 1 and source == "profile"):
            continue
        used_bins.add(key)
        selected.append((source, candidate, error))
        if len(selected) == LOCAL_LIMIT:
            break

    runs = []
    for index, (source, x, initial_error) in enumerate(selected, 1):
        fit = least_squares(residual, x, bounds=(LOWER / SCALE, UPPER / SCALE),
                            max_nfev=LOCAL_NFEV, ftol=1e-9, xtol=1e-9, gtol=1e-9)
        runs.append({
            "candidate": index, "source": source, "start": (x * SCALE).tolist(),
            "start_rms": initial_error, "parameters": (fit.x * SCALE).tolist(),
            "rmse": rms(fit.fun), "success": bool(fit.success), "status": int(fit.status),
            "message": str(fit.message), "nfev": int(fit.nfev),
        })
        save(output / "local_candidates.json", runs)
        print(f"Local {index:02d}/{len(selected)} ({source}): RMS {rms(fit.fun):.8g}, "
              f"status {fit.status}", flush=True)
    best = min(runs, key=lambda row: row["rmse"])
    if not best["success"]:
        raise RuntimeError("The lowest-residual local fit did not reach a stopping criterion")
    return best


def fit_native(model, observed, band_masks, start):
    fits = {}
    for label, keep in band_masks.items():
        error = objective(model, observed)
        mask = np.tile(keep, observed.shape[0])
        fit = least_squares(lambda x: error(x)[mask], np.array(start) / SCALE,
                            bounds=(LOWER / SCALE, UPPER / SCALE), max_nfev=LOCAL_NFEV,
                            ftol=1e-9, xtol=1e-9, gtol=1e-9)
        if not fit.success:
            raise RuntimeError(f"Native-grid fit {label}: {fit.message}")
        fits[label] = {"parameters": (fit.x * SCALE).tolist(), "rmse": rms(fit.fun),
                       "status": int(fit.status), "nfev": int(fit.nfev)}
    return fits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    observation_hash = hash_file(OBSERVATION)
    if observation_hash != load(OBSERVATION.with_name("report.json"))["data_sha256"]:
        raise ValueError("Incorrect input NPZ hash")
    geometry = load(GEOMETRY)
    with np.load(OBSERVATION, allow_pickle=False) as archive:
        opd = archive["opd_m"]
        if len(opd) != 200001 or not np.allclose(np.diff(opd), STEP_M, rtol=0, atol=5e-17):
            raise ValueError("Unexpected acquisition grid")
        mask = np.all(archive["mask_4x"] & archive["mask_8x"], axis=0)
        wave = 1e9 / rfftfreq(len(opd) - 1, STEP_M)[mask]
        observations = {m: archive[f"ratio_{m}x"][:, mask] for m in (4, 8)}
        reference_archives = {m: (archive[f"reference_ac_{m}x"], archive[f"reference_spectrum_{m}x"])
                              for m in (4, 8)}
    band_masks = {key: (wave >= lo) & (wave <= hi) for key, (lo, hi) in BANDS.items()}
    full = band_masks["full"]
    residual = objective(PointModel(wave[full][::DECIMATION], geometry),
                         observations[8][:, full][:, ::DECIMATION])

    def energy(x):
        error = residual(x)
        return float(np.mean(error * error))

    population, seeds = initialize(energy, out)
    result = global_search(energy, population, out)
    best = local_search(residual, result, seeds, out)
    model = PointModel(wave, geometry)
    native = fit_native(model, observations[8], band_masks, best["parameters"])

    spline, slow_opd, knots, reference_hashes = read_reference()
    reference = (knots, spline, slow_opd)
    with np.load(INSTRUMENT, allow_pickle=False) as archive:
        instrument = (archive["internal_nm"], archive["electron_weight"])

    project, reference_match8 = projection(8, opd, reference_archives[8], mask,
                                           reference, instrument, geometry)
    finite, curves = {}, {}
    for label, keep in band_masks.items():
        print(f"Fitting finite OPD: {label}", flush=True)
        finite[label], curves[label] = refine(project, model, native[label]["parameters"],
                                              observations[8], keep)
    del project
    project, reference_match4 = projection(4, opd, reference_archives[4], mask,
                                           reference, instrument, geometry)
    grid_checks = {}
    for label, keep in band_masks.items():
        fit4 = project(finite[label]["parameters"])
        grid_checks[label] = {
            "same_parameters_rms_4x": rms((fit4 - observations[4])[:, keep]),
            "prediction_rms_difference_4x_8x": rms((fit4 - curves[label])[:, keep]),
        }
    np.savez_compressed(out / "fit_arrays.npz", wavelength_nm=wave, observed=observations[8],
                        full_fit=curves["full"], trim_fit=curves["trim"])
    record = {
        "parameters": NAMES, "bands_nm": BANDS, "lower": LOWER.tolist(), "upper": UPPER.tolist(),
        "seed": SEED, "population_size": POPULATION, "generation_budget": GENERATIONS,
        "profile_cells": PROFILE_CELLS, "decimation": DECIMATION, "local_nfev": LOCAL_NFEV,
        "source_sha256": hash_file(Path(__file__)),
        "point_model_source_sha256": hash_file(Path(__file__).with_name("fit_seven_v1.py")),
        "observation_sha256": observation_hash, "geometry_sha256": hash_file(GEOMETRY),
        "instrument_sha256": hash_file(INSTRUMENT), "pec_nodes_sha256": reference_hashes,
        "stage_artifact_sha256": {name: hash_file(out / name) for name in
                                  ("initialization.npz", "global.json", "local_candidates.json",
                                   "fit_arrays.npz")},
        "selected_local_candidate": best["candidate"], "selected_local_source": best["source"],
        "point_fit": native, "finite_scan_8x": finite,
        "reference_match_8x": reference_match8, "reference_match_4x": reference_match4,
        "grid_checks": grid_checks, "elapsed_seconds": time.perf_counter() - started,
    }
    path = out / "fit.json"
    save(path, record)
    (out / "fit.sha256").write_text(hash_file(path) + "  fit.json\n", encoding="utf-8")


if __name__ == "__main__":
    main()
