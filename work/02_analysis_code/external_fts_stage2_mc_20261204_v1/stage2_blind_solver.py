"""Truth-free seven-parameter inversion using the frozen DE v3 search."""
import json
import os
from pathlib import Path
import sys
import tempfile
from time import perf_counter

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent / "michelson_5roi_tilt001_20261129_v1"))

import numpy as np
from scipy.fft import rfftfreq
from scipy.ndimage import uniform_filter1d
from scipy.optimize import least_squares

from fit_seven_de_v3 import (
    DECIMATION, LOCAL_LIMIT, initialize, global_search, objective, save,
)
from fit_seven_v1 import (
    GEOMETRY, STEP_M, PointModel, LOWER, UPPER, SCALE, load, rms,
)


def local_search_robust(residual, result, seeds, output):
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
                            max_nfev=200, ftol=1e-9, xtol=1e-9, gtol=1e-9)
        runs.append({
            "candidate": index, "source": source, "start": (x * SCALE).tolist(),
            "start_rms": initial_error, "parameters": (fit.x * SCALE).tolist(),
            "rmse": rms(fit.fun), "success": bool(fit.success), "status": int(fit.status),
            "message": str(fit.message), "nfev": int(fit.nfev),
        })
        save(output / "local_candidates.json", runs)
        print(f"Local {index:02d}/{len(selected)} ({source}): RMS {rms(fit.fun):.8g}, "
              f"status {fit.status}", flush=True)
    return min(runs, key=lambda row: row["rmse"]), runs


def solve(ratio_obs, snr_ref, mask, estimator_mode, *, scratch, wls=True):
    started = perf_counter()
    mask = np.asarray(mask,dtype=bool)
    wave = 1e9/rfftfreq(2*(mask.size-1), STEP_M)[mask]
    ratio_obs = np.asarray(ratio_obs)
    snr_ref = np.asarray(snr_ref)
    if (ratio_obs.shape != (5,wave.size) or snr_ref.shape != ratio_obs.shape
        or not np.isfinite(ratio_obs).all() or not np.isfinite(snr_ref).all()):
        raise ValueError("Invalid blind observation")
    geometry = load(GEOMETRY)
    residual = objective(PointModel(wave[::DECIMATION],geometry),ratio_obs[:,::DECIMATION])

    def energy(x):
        return float(np.mean(residual(x)**2))

    with tempfile.TemporaryDirectory(dir=scratch) as directory:
        path = Path(directory)
        population, seeds = initialize(energy,path)
        evolved = global_search(energy,population,path)
        local, candidates = local_search_robust(residual, evolved, seeds, path)
        initialization = (population*SCALE).tolist()
        history = json.loads((path/"global.json").read_text(encoding="utf-8"))
    model = PointModel(wave,geometry)
    fit = least_squares(
        objective(model, ratio_obs), np.asarray(local["parameters"]) / SCALE,
        bounds=(LOWER / SCALE, UPPER / SCALE),
        max_nfev=200, ftol=1e-9, xtol=1e-9, gtol=1e-9,
    )
    theta = fit.x * SCALE
    native = dict(parameters=theta.tolist(), success=bool(fit.success),
                  status=int(fit.status), rmse=rms(fit.fun), nfev=int(fit.nfev))
    weighted = None
    if wls:
        # Smooth snr_ref across 51 neighboring frequency bins (~0.5 nm) to decorrelate weight
        # amplitude fluctuations |R_obs| from ratio denominator noise 1/|R_obs| (eliminates -0.25 nm bias).
        snr_smooth = uniform_filter1d(snr_ref, size=51, axis=1)
        usable = snr_smooth >= 2.0
        weights = np.where(usable, np.clip(snr_smooth, 0.0, 100.0), 0.0)
        if np.count_nonzero(usable) < 0.1 * snr_ref.size:
            weights = np.clip(snr_smooth, 0.5, 100.0)
        weights /= np.median(weights[weights > 0.0])

        def weighted_residual(x):
            return ((model.evaluate(x * SCALE) - ratio_obs) * weights).ravel()

        starts = [theta / SCALE]
        starts.extend(np.asarray(candidate["parameters"]) / SCALE for candidate in candidates)
        best_start = min(starts, key=lambda x: rms(weighted_residual(x)))
        fit = least_squares(
            weighted_residual, best_start, bounds=(LOWER / SCALE, UPPER / SCALE),
            max_nfev=100, ftol=1e-8, xtol=1e-8, gtol=1e-8,
        )
        theta = fit.x*SCALE
        weighted = dict(success=bool(fit.success), status=int(fit.status),
                        nfev=int(fit.nfev), rmse=rms(fit.fun))
    return dict(estimator_mode=estimator_mode,theta_ols=native["parameters"],
                theta_wls=theta.tolist(),native=native,wls=weighted,search=history,
                initial_population=initialization,local_candidates=candidates,
                seconds=perf_counter()-started)

