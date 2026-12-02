"""Same finite proxy search + candidate-specific spatial defect correction.

This preserves the current scientific inversion, not a new DE certification.
All proxy and exact physical evaluations, response and residual construction
run on the chosen backend; SciPy control flow and diagnostic writing use CPU.
"""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares

LO = np.array([95., -.005, -.005]); HI = np.array([105., .005, .005])
SCALE = np.array([.1, .001, .001])


def fit_proxy(backend, start, fixed_L=None, correction=None):
    xp = backend.xp
    correction = xp.zeros_like(backend.observed) if correction is None else correction
    def fun(x):
        u = x*SCALE if fixed_L is None else np.r_[fixed_L, x*.001]
        return backend.host((backend.proxy_device(u)+correction-backend.observed).ravel())
    if fixed_L is None:
        initial = np.clip(start, LO+1e-9, HI-1e-9)/SCALE; bounds = (LO/SCALE, HI/SCALE)
    else:
        initial = np.clip(np.asarray(start)[1:]/.001, -4.9999, 4.9999); bounds = (-5., 5.)
    fit = least_squares(fun, initial, bounds=bounds, diff_step=1e-5, max_nfev=65,
                        ftol=1e-11, xtol=1e-11, gtol=1e-10)
    u = fit.x*SCALE if fixed_L is None else np.r_[fixed_L, fit.x*.001]
    return u, dict(nfev=int(fit.nfev), success=bool(fit.success), RMSE=float(np.sqrt(np.mean(fun(fit.x)**2))))


def search(backend, notify=lambda *args: None):
    xp = backend.xp; grid = np.linspace(95., 105., 501)
    costs = xp.empty(501, dtype=xp.float64)
    for i in range(0,len(grid),4):
        gaps=grid[i:i+4]; candidates=np.column_stack((gaps,np.zeros_like(gaps),np.zeros_like(gaps)))
        predicted=backend.proxy_batch_device(candidates)
        costs[i:i+len(gaps)] = xp.mean((predicted-backend.observed[None])**2,axis=(1,2))
        if i % 100 == 0: notify('proxy_grid', i, 501)
    cost = backend.host(costs)
    minima = [i for i in range(1, 500) if cost[i] <= cost[i-1] and cost[i] <= cost[i+1]]+[0, 500]
    chosen = sorted(minima, key=lambda i: cost[i])[:8]
    starts = [[grid[i], 0., 0.] for i in chosen]+[
        [95.2, -.004, .004], [97.4, .004, -.004], [99.6, -.003, -.003],
        [100.4, .003, .003], [102.6, -.004, .002], [104.8, .002, -.004]]
    rows = []
    for i, start in enumerate(starts):
        u, info = fit_proxy(backend, start)
        rows.append(dict(start=list(start), parameters=u.tolist(), **info)); notify('proxy_fit', i+1, len(starts))
    rows.sort(key=lambda r: r['RMSE']); candidates = []
    for row in rows:
        u = np.array(row['parameters'])
        if all(abs(u[0]-v[0]) > .01 for v in candidates): candidates.append(u)
    return candidates, rows, grid, cost


def refine(backend, start, label, output, fixed_L=None, iterations=5, notify=lambda *args: None):
    output = Path(output); xp = backend.xp
    u = np.asarray(start, dtype=float).copy(); history = []
    if fixed_L is not None: u[0] = fixed_L
    for i in range(iterations):
        exact = backend.predict_device(u, lambda a,b,c: notify(label, a,b,c))
        residual = exact-backend.observed
        row = dict(iteration=i, parameters=u.tolist(), RMSE=float(xp.sqrt(xp.mean(residual**2))),
                   max_abs_R=float(xp.max(abs(residual))))
        history.append(row)
        (output/(label+'_iterations.json')).write_text(json.dumps(history, indent=2), encoding='utf-8')
        if row['max_abs_R'] < 2e-7: break
        correction = exact-backend.proxy_device(u)
        new, info = fit_proxy(backend, u, fixed_L, correction)
        row['proxy_step'] = info; row['step'] = (new-u).tolist()
        if np.linalg.norm((new-u)/SCALE) < 1e-7: break
        u = new
    final = backend.predict_device(u); residual = final-backend.observed
    result = dict(parameters=u.tolist(), history=history, RMSE=float(xp.sqrt(xp.mean(residual**2))),
                  max_abs_R=float(xp.max(abs(residual))), fixed_L_um=fixed_L,
                  method='Spatial residual defect correction, frozen proxy iteration; GPU compute backend')
    np.savez_compressed(output/(label+'_spectra.npz'), wavelength_nm=backend.axis,
                        observed=backend.host(backend.observed), predicted=backend.host(final), residual=backend.host(residual))
    (output/(label+'.json')).write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result
