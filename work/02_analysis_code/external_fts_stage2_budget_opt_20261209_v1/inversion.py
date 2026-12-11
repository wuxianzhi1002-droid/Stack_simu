"""Blind inverse using observed ratios and independent frequency/noise calibration."""
from time import perf_counter
from pathlib import Path
import tempfile

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.optimize import least_squares

from audit import OUT, read
from stage2_blind_solver import (
    CalibratedPointModel, HybridPointModel, DECIMATION, GEOMETRY,
    LOWER, UPPER, SCALE, load, rms, initialize, global_search,
    local_search_robust, verify_exact, fit_weights,
)

ACCEPTANCE = np.array([1.0, .002, .002, .5, .5, .5, .5])
ERROR_UNITS = np.array([1000, 1, 1, 1, 1, 1, 1])
K = 4
ORDER_UM = .150

def observed_weights(ref, floor, wave, threshold=2.):
    smooth = uniform_filter1d(abs(ref), size=51, axis=-1)
    snr = smooth / floor[:, None]
    keep = snr >= threshold
    valleys = []
    for center in (203., 285.):
        window = abs(wave - center) < 1.
        shoulders = (abs(wave - center) >= 1.) & (abs(wave - center) <= 3.)
        level = np.median(smooth[:, shoulders], axis=1)
        bad = window & (smooth < .2 * level[:, None])
        valleys.append({"center_nm": center, "removed_by_roi": bad.sum(axis=1).tolist()})
        keep &= ~bad
    audit = {"snr_threshold": threshold,
             "snr_1p5_bin_count_by_roi": (snr >= 1.5).sum(axis=1).tolist(),
             "snr_2p0_bin_count_by_roi": (snr >= 2.).sum(axis=1).tolist(),
             "retained_by_roi": keep.sum(axis=1).tolist(), "valleys": valleys}
    if not np.all(keep.any(axis=1)):
        raise ValueError("An ROI has no usable reference bins")
    weights = np.clip(snr, 0., 100.)
    return keep, weights / np.median(weights[keep]), audit

def separated(rows, limit, field):
    chosen = []
    for row in rows:
        if all(abs(row[field][0] - other[field][0]) >= ORDER_UM for other in chosen):
            chosen.append(row)
            if len(chosen) == limit:
                break
    return chosen

def fit_blind(ratio, ref, floor, freq, calibrated, route, *, complex_fit=False, prior=None, sigma_spec=None):
    start = perf_counter()
    keep, weights, weight_audit = observed_weights(ref, floor, 1e9 / freq)
    wave = 1e9 / calibrated
    geometry = load(GEOMETRY)
    masked = route in ("both", "mask")
    rerank = route in ("both", "rerank")
    if not masked:
        keep = np.ones_like(keep)
        weights = fit_weights(abs(ref) / floor[:, None])
    # The reduced search uses the real projection. Complex native refinement
    # jointly estimates the perturbation relative to the empty-arm zero.
    def residual(model, observed, valid, weight, f, with_phase, use_prior=False):
        def fun(x):
            predicted = model.evaluate(x[:7] * SCALE)
            if with_phase:
                predicted = predicted * np.exp(-2j * np.pi * f * (x[7] * 1e-9))
            error = ((predicted - observed) * weight)[valid]
            if with_phase:
                return np.r_[error.real, error.imag]
            if use_prior:
                indices, calibration, sigma = prior
                return np.r_[error, ((x[:7] * SCALE)[indices] - calibration) / sigma]
            return error
        return fun

    sl = slice(None, None, DECIMATION)
    coarse = HybridPointModel(1e9 / freq[sl], wave[:, sl], geometry)
    coarse_fun = residual(coarse, ratio[:, sl].real, keep[:, sl], 1., freq[sl], False)
    with tempfile.TemporaryDirectory(dir=OUT) as directory:
        path = Path(directory)
        energy = lambda x: float(np.mean(coarse_fun(x)**2))
        population, seeds = initialize(energy, path)
        evolved = global_search(energy, population, path)
        local, coarse_rows = local_search_robust(coarse_fun, evolved, seeds, path)
        history = read(path / "global.json")
    timings = {"coarse_search": perf_counter() - start}
    initial = coarse_rows
    if rerank:
        # Include DE and profile endpoints plus alternate raw population/profile
        # points. Coarse polishing can collapse neighboring seeds into one basin.
        raw = [("de_raw", x) for x in evolved.population]
        raw.extend(("profile_raw", x) for x in seeds)
        raw_rows = [{"source": source, "parameters": (x * SCALE).tolist(),
                     "rmse": rms(coarse_fun(x))} for source, x in raw]
        ranked = sorted([*coarse_rows, *raw_rows], key=lambda row: row["rmse"])
        initial = separated(ranked, 12, "parameters")
        if len(initial) < K:
            raise ValueError(f"Only {len(initial)} separated fringe candidates")
    model_start = perf_counter()
    hybrid = HybridPointModel(1e9 / freq, wave, geometry)
    exact = CalibratedPointModel(wave, geometry)
    timings["full_models"] = perf_counter() - model_start
    bounds = (LOWER / SCALE, UPPER / SCALE)
    if complex_fit:
        bounds = (np.r_[bounds[0], -30.], np.r_[bounds[1], 30.])
    result = {}
    for method, weight in (("ols", 1.), ("wls", weights)):
        t = perf_counter()
        if prior is not None:
            weight = 1. / (np.median(sigma_spec[keep]) if method == "ols" else sigma_spec)
        hfun = residual(hybrid, ratio, keep, weight, freq, complex_fit, prior is not None)
        efun = residual(exact, ratio, keep, weight, freq, complex_fit, prior is not None)
        starts = initial if rerank else [local]
        if method == "wls" and not rerank:
            starts = [result["ols"]["best"], *coarse_rows]
        ranking = []
        for row in starts:
            x = np.asarray(row["parameters"][:7]) / SCALE
            if complex_fit:
                x = np.r_[x, row["parameters"][7] if len(row["parameters"]) == 8 else 0.]
            ranking.append({"source": row["source"], "x_scaled": x.tolist(), "full_hybrid_rmse": rms(hfun(x))})
        ranking.sort(key=lambda row: row["full_hybrid_rmse"])
        timings[method + "_rerank"] = perf_counter() - t
        runs = []
        for row in ranking[:K if rerank else 1]:
            t = perf_counter()
            fit = least_squares(hfun, row["x_scaled"], bounds=bounds,
                                max_nfev=200 if method == "ols" else 100,
                                ftol=1e-8, xtol=1e-8, gtol=1e-8)
            hybrid_s = perf_counter() - t
            t = perf_counter()
            if complex_fit:
                error = efun(fit.x)
                # Apply the same bounded exact polishing when the model
                # substitution changes the residual appreciably.
                polished = np.max(abs(error - fit.fun)) > 1e-5 or not fit.success
                fin = least_squares(efun, fit.x, bounds=bounds, max_nfev=5,
                                    ftol=1e-8, xtol=1e-8, gtol=1e-8) if polished else fit
                final = {"parameters": (fin.x * np.r_[SCALE, 1.]).tolist(),
                         "rmse": rms(efun(fin.x)), "success": bool(fin.success),
                         "status": int(fin.status), "nfev": int(fin.nfev),
                         "exact_polished": polished,
                         "hybrid": {"status": int(fit.status), "nfev": int(fit.nfev)}}
            else:
                # Model-difference RMS in spectral-ratio units for the inherited
                # exact-verification threshold, even when using a MAP merit.
                if prior is None:
                    _, final = verify_exact(fit, efun, bounds)
                else:
                    exact_error = efun(fit.x)
                    needs_exact = not fit.success or rms((exact_error - fit.fun)[:keep.sum()] / np.broadcast_to(weight, keep.shape)[keep]) > 1e-5
                    polished = least_squares(efun, fit.x, bounds=bounds, max_nfev=5,
                                             ftol=1e-8, xtol=1e-8, gtol=1e-8) if needs_exact else fit
                    final = {"parameters": (polished.x * SCALE).tolist(),
                             "rmse": rms(efun(polished.x)), "success": bool(polished.success),
                             "status": int(polished.status), "nfev": int(polished.nfev),
                             "hybrid": {"status": int(fit.status), "nfev": int(fit.nfev)},
                             "exact_polished": needs_exact}
            runs.append(dict(final, source=row["source"], start=row,
                             hybrid_seconds=hybrid_s, exact_seconds=perf_counter() - t))
        converged = [row for row in runs if row["success"]]
        best = min(converged or runs, key=lambda row: row["rmse"])
        competitors = [row for row in converged
                       if row["rmse"] <= 1.05 * best["rmse"]
                       and abs(row["parameters"][0] - best["parameters"][0]) >= ORDER_UM]
        result[method] = {"best": best, "full_ranking": ranking, "full_candidates": runs,
                          "competitive_fringe_candidates": competitors}
    return dict(methods=result, initial=(population * SCALE).tolist(), search=history,
                coarse_candidates=coarse_rows, timings=timings,
                observed_weights=weight_audit, seconds=perf_counter() - start)

