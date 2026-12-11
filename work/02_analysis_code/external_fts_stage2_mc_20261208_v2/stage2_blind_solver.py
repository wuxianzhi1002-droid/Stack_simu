"""Truth-free seven-parameter inversion using the frozen DE v3 search."""
import json
import os
from pathlib import Path
import sys
import tempfile
from time import perf_counter

for thread_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[thread_var] = "1"
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent / "michelson_5roi_tilt001_20261129_v1"))

import numpy as np
from scipy.fft import rfftfreq
from scipy.ndimage import uniform_filter1d
from scipy.optimize import least_squares, lsq_linear
from scipy.special import j1

from fit_seven_de_v3 import (
    DECIMATION, LOCAL_LIMIT, initialize, global_search, objective, save,
)
from fit_seven_v1 import (
    GEOMETRY, STEP_M, PointModel, LOWER, UPPER, SCALE, load, rms,
)



# Report all seven errors in nm (gap/film) and degrees (angles).
# These are model-assay limits, not an experimental tolerance specification.
ACCEPTANCE = np.array([100., .002, .002, 1., 1., 1., 1.])
ERROR_UNITS = np.array([1000., 1., 1., 1., 1., 1., 1.])


class CalibratedPointModel(PointModel):
    """Evaluate the phase on per-ROI grids, optionally sharing coarse film terms."""
    def __init__(self, wave_by_roi, geometry, *, film_wave=None):
        wave_by_roi = np.asarray(wave_by_roi)
        self.roi_grid_shape = wave_by_roi.shape
        flat_wave = wave_by_roi.reshape(-1)
        if film_wave is None:
            super().__init__(flat_wave, geometry)
            self.roi_q = self.q.reshape(self.roi_grid_shape)
        else:
            super().__init__(film_wave, geometry)
            self.roi_q = PointModel(flat_wave, geometry).q.reshape(self.roi_grid_shape)
        self.film_grid_shape = (-1, self.roi_grid_shape[1])
        if self.roi_grid_shape[0] != len(self.centers):
            raise ValueError("Calibrated grids do not match the ROI centers")

    def evaluate(self, params):
        # The film axis has one shared row in coarse search, and one row
        # per ROI during exact full-spectrum refinement.
        q = self.roi_q
        slope = np.tan(np.deg2rad(params[1:3]))
        local = 1000 * params[0] + self.centers @ slope
        radius = self.radius_nm * np.linalg.norm(slope)
        phase = np.exp(1j * local[:, None] * q)
        phase_m = phase.copy()
        dc, terms = self.film_terms(tuple(params[3:]))
        result = np.broadcast_to(dc.reshape(self.film_grid_shape), self.roi_grid_shape).copy()
        for m, coefficient in enumerate(terms, 1):
            z = m * q * radius
            average = np.ones_like(z)
            np.divide(2 * j1(z), z, out=average, where=np.abs(z) > 1e-14)
            result += (coefficient.reshape(self.film_grid_shape) * average * phase_m).real
            phase_m *= phase
        return result


class HybridPointModel(CalibratedPointModel):
    """Shared 1D film response with per-ROI phase and pupil averaging."""
    def __init__(self, wave_nominal, wave_by_roi, geometry):
        super().__init__(wave_by_roi, geometry, film_wave=wave_nominal)


def fit_weights(snr_ref):
    """Smooth weights only within the original frozen frequency sequence."""
    snr_smooth = uniform_filter1d(snr_ref, size=51, axis=1)
    usable = snr_smooth >= 2.
    weights = np.where(usable, np.clip(snr_smooth, 0., 100.), 0.)
    if np.count_nonzero(usable) < .1 * snr_ref.size:
        weights = np.clip(snr_smooth, .5, 100.)
    return weights / np.median(weights[weights > 0])


def residual_statistics(error, weights):
    # Bands in FFT-bin order. Report structured bias, adjacent-bin correlation,
    # and the association between the weighted objective and residual energy.
    rms_per_block = np.array([rms(part) for part in np.array_split(error, 32, axis=1)])
    left, right = error[:, :-1], error[:, 1:]
    lag_product = np.sum(left * right)
    lag_norm = np.sqrt(np.sum(left**2) * np.sum(right**2))
    flat_weights = weights.ravel()
    square = error.ravel()**2
    correlation = float(np.corrcoef(flat_weights, square)[0, 1]) if flat_weights.std() and square.std() else 0.
    return {
        "ordinary_rms": rms(error), "weighted_rms": rms(error * weights),
        "median_block_rms": float(np.median(rms_per_block)), "block_rms": rms_per_block.tolist(),
        "mean_by_roi": error.mean(axis=-1).tolist(),
        "lag_1_correlation": float(lag_product / lag_norm) if lag_norm else 0.,
        "weight_vs_squared_residual_correlation": correlation,
    }


def compare_residuals(ols, wls, weights, native, candidates, theta_wls):
    ordinary = residual_statistics(ols, weights)
    weighted = residual_statistics(wls, weights)
    o = np.asarray(native["parameters"])
    delta = np.abs(o - theta_wls) * ERROR_UNITS
    ratio = min(row["rmse"] for row in candidates)
    competitive = [
        row for row in candidates
        if row["rmse"] <= 1.05 * ratio and abs(row["parameters"][0] - o[0]) > .1
    ]
    # Diagnostic choice uses median fixed-block residual and does not read the
    # generated truth. Both estimates are always kept for pairwise assessment.
    preference = min(("ols", "wls"),
                     key=lambda k: {"ols": ordinary, "wls": weighted}[k]["median_block_rms"])
    return {"ols": ordinary, "wls": weighted, "solver_gap_delta_nm": float(delta[0]),
            "seven_solver_disagreement_scaled_max": float(np.max(delta/ACCEPTANCE)),
            "competitive_fringe_candidates": competitive, "preferred_on_common_block_score": preference,
            "masked_wls_bin_count": int(np.count_nonzero(weights == 0))}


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


# Parameter consistency at exact verification. Gap and films are in nm and
# both tilts are in degrees. These limits gate short polishing, not MC acceptance.
EXACT_SHIFT_LIMITS = np.array([.01, 1e-5, 1e-5, .005, .005, .005, .005])
EXACT_SHORT_NFEV = 5
EXACT_PREDICTION_RMS_LIMIT = 1e-5


def linearized_exact_shift(hybrid_fit, exact_error, bounds):
    """Bounded linear response to replacing the hybrid spectrum by the exact spectrum."""
    q, r = np.linalg.qr(hybrid_fit.jac, mode="reduced")
    model_change = exact_error - hybrid_fit.fun
    delta = lsq_linear(r, -(q.T @ model_change),
                       bounds=(bounds[0] - hybrid_fit.x, bounds[1] - hybrid_fit.x))
    return delta.x * SCALE * ERROR_UNITS


def verify_exact(fit, exact_residual, bounds):
    """Re-evaluate the full exact objective; polish only when it matters."""
    x_hybrid = fit.x
    exact_before = exact_residual(x_hybrid)
    model_rms_delta = rms(exact_before - fit.fun)
    shift = linearized_exact_shift(fit, exact_before, bounds)
    needs_polish = (not fit.success or model_rms_delta > EXACT_PREDICTION_RMS_LIMIT
                    or np.any(abs(shift) > EXACT_SHIFT_LIMITS))
    parameters = x_hybrid
    error = exact_before
    finish = None
    if needs_polish:
        polished = least_squares(exact_residual, x_hybrid, bounds=bounds, max_nfev=EXACT_SHORT_NFEV,
                                 ftol=1e-8, xtol=1e-8, gtol=1e-8)
        merit_accepted = rms(polished.fun) <= rms(exact_before) + 1e-15
        if merit_accepted:
            parameters, error = polished.x, polished.fun
        finish = {"status": int(polished.status), "success": bool(polished.success),
                  "nfev": int(polished.nfev), "merit_accepted": merit_accepted}
    physical = parameters * SCALE
    quality = bool(fit.success) if finish is None else finish["success"] and finish["merit_accepted"]
    status = int(fit.status) if finish is None else finish["status"]
    return physical, {
        "parameters": physical.tolist(), "success": quality, "status": status,
        "nfev": int(fit.nfev), "rmse": rms(error),
        "hybrid": {"parameters": (x_hybrid * SCALE).tolist(), "rmse": rms(fit.fun),
                   "status": int(fit.status), "success": bool(fit.success), "nfev": int(fit.nfev)},
        "exact_verification": {
            "pre_polish_rmse": rms(exact_before), "final_rmse": rms(error),
            "hybrid_vs_exact_weighted_prediction_rms": model_rms_delta,
            "linearized_parameter_shift": shift.tolist(),
            "final_minus_hybrid_shift": ((parameters - x_hybrid) * SCALE * ERROR_UNITS).tolist(),
            "parameter_shift_thresholds": EXACT_SHIFT_LIMITS.tolist(),
            "exact_polish": finish,
        },
    }


def solve(ratio_obs, snr_ref, mask, estimator_mode, *, calibrated_wavenumber, scratch, wls=True):
    started = perf_counter()
    mask = np.asarray(mask,dtype=bool)
    nominal = rfftfreq(2*(mask.size-1), STEP_M)[mask]
    calibrated = np.asarray(calibrated_wavenumber)
    if (calibrated.shape != (5, nominal.size) or not np.isfinite(calibrated).all()
        or not np.all(np.diff(calibrated, axis=-1) > 0)
        or not np.all(np.abs(calibrated - nominal) < .5 / (2*(mask.size-1)*STEP_M))):
        raise ValueError("Invalid independent per-ROI wavenumber calibration")
    wave = 1e9 / calibrated
    ratio_obs = np.asarray(ratio_obs)
    snr_ref = np.asarray(snr_ref)
    if (ratio_obs.shape != wave.shape or snr_ref.shape != ratio_obs.shape
        or not np.isfinite(ratio_obs).all() or not np.isfinite(snr_ref).all()):
        raise ValueError("Invalid blind observation")
    geometry = load(GEOMETRY)
    wave_nominal = 1e9 / nominal
    coarse = HybridPointModel(wave_nominal[::DECIMATION], wave[:, ::DECIMATION], geometry)
    residual = objective(coarse, ratio_obs[:, ::DECIMATION])

    def energy(x):
        return float(np.mean(residual(x)**2))

    with tempfile.TemporaryDirectory(dir=scratch) as directory:
        path = Path(directory)
        population, seeds = initialize(energy,path)
        evolved = global_search(energy,population,path)
        local, candidates = local_search_robust(residual, evolved, seeds, path)
        initialization = (population*SCALE).tolist()
        history = json.loads((path/"global.json").read_text(encoding="utf-8"))
    coarse_seconds = perf_counter() - started
    native_start = perf_counter()
    n_bins = wave.shape[1]
    if n_bins != 53334:
        raise ValueError("Full-spectrum Stage 2 expects 53,334 bins per ROI")
    hybrid = HybridPointModel(wave_nominal, wave, geometry)
    model = CalibratedPointModel(wave, geometry)
    bounds = (LOWER / SCALE, UPPER / SCALE)
    fit = least_squares(
        objective(hybrid, ratio_obs), np.asarray(local["parameters"]) / SCALE,
        bounds=bounds, max_nfev=200, ftol=1e-9, xtol=1e-9, gtol=1e-9,
    )
    theta, native = verify_exact(fit, objective(model, ratio_obs), bounds)
    native_seconds = perf_counter() - native_start
    wls_start = perf_counter()
    weighted = None
    if wls:
        weights = fit_weights(snr_ref)

        def hybrid_weighted(x):
            return ((hybrid.evaluate(x * SCALE) - ratio_obs) * weights).ravel()

        def exact_weighted(x):
            return ((model.evaluate(x * SCALE) - ratio_obs) * weights).ravel()

        starts = [theta / SCALE]
        starts.extend(np.asarray(candidate["parameters"]) / SCALE for candidate in candidates)
        best_start = min(starts, key=lambda x: rms(hybrid_weighted(x)))
        fit = least_squares(
            hybrid_weighted, best_start, bounds=bounds,
            max_nfev=100, ftol=1e-8, xtol=1e-8, gtol=1e-8,
        )
        theta, weighted = verify_exact(fit, exact_weighted, bounds)
    wls_seconds = perf_counter() - wls_start if wls else 0.0
    ols_error = model.evaluate(np.asarray(native['parameters'])) - ratio_obs
    wls_error = model.evaluate(theta) - ratio_obs
    diagnostics = compare_residuals(ols_error, wls_error, fit_weights(snr_ref), native, candidates, theta)
    return dict(diagnostics=diagnostics, estimator_mode=estimator_mode,theta_ols=native["parameters"],
                theta_wls=theta.tolist(),native=native,wls=weighted,search=history,
                initial_population=initialization,local_candidates=candidates, bins_per_roi=n_bins,
                timing_seconds={"coarse_search": coarse_seconds, "full_ols": native_seconds,
                                "full_wls": wls_seconds},
                seconds=perf_counter()-started)

