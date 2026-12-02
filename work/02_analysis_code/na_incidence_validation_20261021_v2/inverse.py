"""Blind one-parameter known-film diagnostic; never reads generator truth."""
import time
import numpy as np
from scipy.optimize import differential_evolution, least_squares


def fit_gap(model, observed, config, seed):
    xp = model.xp
    target = xp.asarray(observed)
    bounds = config['fit_bounds_gap_um']
    times = {}
    count = 0

    def energies(population):
        nonlocal count
        population = np.asarray(population).reshape(1, -1)
        prediction = model.predict(population[0])
        count += population.shape[1]
        return model.host(xp.mean((prediction-target)**2, axis=-1))

    start = time.monotonic()
    global_fit = differential_evolution(energies, [bounds], seed=seed,
        popsize=config['fit_de_popsize'], maxiter=config['fit_de_maxiter'],
        vectorized=True, updating='deferred', polish=False, tol=1e-8, atol=0)
    times['global_seconds'] = time.monotonic()-start
    cached_key, cached = None, None
    h = config['fit_fd_gap_um']

    def evaluate(x):
        nonlocal cached_key, cached, count
        key = np.asarray(x, dtype=np.float64).tobytes()
        if key != cached_key:
            predictions = model.predict([float(x[0]), float(x[0])+h, float(x[0])-h])
            residual = predictions[0]-target
            jacobian = (predictions[1]-predictions[2])/(2*h)
            cached = (model.host(residual), model.host(jacobian)[:, None])
            cached_key = key
            count += 3
        return cached

    start = time.monotonic()
    local = least_squares(lambda x: evaluate(x)[0], global_fit.x,
        jac=lambda x: evaluate(x)[1], bounds=([bounds[0]], [bounds[1]]),
        max_nfev=config['fit_local_max_nfev'], xtol=1e-12, ftol=1e-12, gtol=1e-10)
    times['local_seconds'] = time.monotonic()-start
    residual = evaluate(local.x)[0]
    return dict(gap_um=float(local.x[0]), residual_rms=float(np.sqrt(np.mean(residual**2))),
        residual_max=float(np.max(abs(residual))), de_success=bool(global_fit.success),
        de_message=str(global_fit.message), local_success=bool(local.success),
        local_message=local.message, evaluated_candidates=count, **times)
