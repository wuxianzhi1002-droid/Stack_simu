"""Blind population DE + two independent local basins; no truth or old fits loaded."""
import time
import numpy as np
from scipy.optimize import differential_evolution, least_squares

LOW = np.array([100., 20., 1., 30., 30.])
HIGH = np.array([100.5, 40., 20., 50., 50.])
SCALE = np.array([.1, 10., 10., 10., 10.])
FD = np.array([1e-6, 1e-4, 1e-4, 1e-4, 1e-4])


def fit(model, observed, seed, iteration_limit=16):
    xp = model.xp
    target = xp.asarray(observed)
    center = (LOW+HIGH)/2
    lower, upper = (LOW-center)/SCALE, (HIGH-center)/SCALE
    count = 0

    def energy(z):
        nonlocal count
        z = np.asarray(z).reshape(5, -1).T
        predicted = model.predict_parameters(center+z*SCALE)
        count += len(z)
        return model.host(xp.mean((predicted-target)**2, axis=-1))

    start = time.monotonic()
    global_fit = differential_evolution(energy, list(zip(lower, upper)), seed=seed,
        popsize=8, maxiter=iteration_limit, vectorized=True, updating='deferred',
        polish=False, tol=1e-8, atol=0)
    global_seconds = time.monotonic()-start
    print('GLOBAL', seed, global_seconds, global_fit.fun, flush=True)
    cache_key, cache_value = None, None

    def evaluate(z):
        nonlocal count, cache_key, cache_value
        z = np.asarray(z, dtype=np.float64)
        key = z.tobytes()
        if cache_key != key:
            p = center+z*SCALE
            batch = np.repeat(p[None], 11, axis=0)
            for j in range(5):
                batch[1+2*j, j] += FD[j]
                batch[2+2*j, j] -= FD[j]
            prediction = model.predict_parameters(batch)
            jacobian = xp.stack([(prediction[1+2*j]-prediction[2+2*j])/(2*FD[j])*SCALE[j]
                for j in range(5)], axis=-1)
            cache_value = (model.host(prediction[0]-target), model.host(jacobian))
            cache_key = key; count += 11
        return cache_value

    start = time.monotonic()
    solutions = []
    # A fresh global optimum and a bounds-only center, never a generation parameter.
    for initial in [global_fit.x, np.zeros(5)]:
        local = least_squares(lambda z: evaluate(z)[0], initial,
            jac=lambda z: evaluate(z)[1], bounds=(lower, upper),
            max_nfev=50, xtol=1e-12, ftol=1e-12, gtol=1e-10)
        residual, jacobian = evaluate(local.x)
        singular = np.linalg.svd(jacobian, compute_uv=False)
        solutions.append(dict(parameters=(center+local.x*SCALE).tolist(),
            rms=float(np.sqrt(np.mean(residual**2))), maximum=float(np.max(abs(residual))),
            local_success=bool(local.success), local_message=local.message,
            nfev=int(local.nfev), singular_values=singular.tolist(),
            initial=(center+initial*SCALE).tolist()))
    best = min(solutions, key=lambda r: r['rms'])
    return dict(best=best, local_solutions=solutions, global_success=bool(global_fit.success),
        global_message=global_fit.message, global_seconds=global_seconds,
        local_seconds=time.monotonic()-start, evaluated_candidates=count, seed=seed)
