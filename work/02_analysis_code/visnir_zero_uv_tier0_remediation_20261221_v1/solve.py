"""Solve role: observation/plan only, with public profile, DE and bounded TRF."""
from common import *
from scipy.optimize import differential_evolution, least_squares
from scipy.stats import qmc
from functools import lru_cache
from common_unified import _PROFILE_FN
from kernel import Nominal

NPOP, NGEN, LOCAL_N, POLISH_N, NFEV = 64, 45, 14, 3, 160
FIT = OUT / "fits"
FIT_SEED = SEED + 1


def packed(z):
    return np.r_[z.real.ravel(), z.imag.ravel()]


@lru_cache(maxsize=24)
def models(w_tuple, route, rf):
    w = np.array(w_tuple)
    return optical(w), Nominal(w, route, rf=rf), Nominal(w, route, rf=rf, order=1536 if rf else 112)


def fit(w, y, weight, route, rf, *, profile_n=1600):
    model, exact, refined = models(tuple(w), route, rf)
    dl = np.full(len(w), .5 if route == "legacy_nir" else .2)
    bounds = (LO/SCALE, HI/SCALE)
    def fast(x):
        return packed((model.evaluate_complex(x*SCALE, linewidth_fwhm_nm=dl) - y) * weight)
    def precise(x):
        return packed((exact.eval(x*SCALE) - y) * weight)
    def energy(x):
        r = fast(x)
        return float(np.mean(r*r))
    films = qmc.scale(qmc.LatinHypercube(d=4, seed=FIT_SEED).random(48), LO[3:-1], HI[3:-1])
    films = np.vstack([RECIPES_4, LO[3:-1]+.25, HI[3:-1]-.25, films])
    profile = _PROFILE_FN(model, y, weight, LO, HI, films, dl, "Gaussian", scale=SCALE,
                          n_L=profile_n, n_dz=profile_n, n_pick_L=45, n_tilt_eval=36)
    rng = np.random.default_rng(FIT_SEED)
    pop = rng.uniform(*bounds, size=(NPOP, 8))
    n = min(len(profile), NPOP//2)
    pop[:n] = [p for _, p in profile[:n]]
    initial = pop.copy()
    history = []
    def callback(intermediate_result):
        history.append(float(intermediate_result.fun))
    de = differential_evolution(energy, list(zip(*bounds)), init=pop, maxiter=NGEN,
                                seed=FIT_SEED, updating="deferred", polish=False, atol=0., tol=1e-8,
                                callback=callback)
    starts = [("profile", p) for _, p in profile] + [
        ("DE", de.population[i]) for i in np.argsort(de.population_energies, kind="stable")[:10]]
    starts = [("public_nominal", NOMINAL/SCALE)] + sorted(starts, key=lambda s: energy(s[1]))
    selected = [next(s for s in starts if s[0] == "DE"), starts[0]]
    bins = {(round(float(x[0]*SCALE[0]), 3), round(float(x[-1]*SCALE[-1]), 3)) for _, x in selected}
    for src, x in starts[1:]:
        key = (round(float(x[0]*SCALE[0]), 3), round(float(x[-1]*SCALE[-1]), 3))
        if key not in bins:
            selected.append((src, x))
            bins.add(key)
        if len(selected) == LOCAL_N:
            break
    def local(fun, src, x, tolerance):
        opt = least_squares(fun, x, bounds=bounds, method="trf", max_nfev=NFEV,
                            gtol=tolerance, xtol=tolerance, ftol=tolerance)
        return dict(source=src, start=(x*SCALE).tolist(), parameters=(opt.x*SCALE).tolist(),
                    rmse=float(np.sqrt(np.mean(opt.fun**2))), cost=float(opt.cost), optimality=float(opt.optimality),
                    active_mask=opt.active_mask.tolist(), nfev=int(opt.nfev), njev=int(opt.njev),
                    status=int(opt.status), success=bool(opt.success), message=str(opt.message))
    fast_fits = [local(fast, src, x, 1e-10) for src, x in selected]
    ranked = sorted(fast_fits, key=lambda r: r["rmse"])
    finalists = []
    for r in ranked:
        p = np.array(r["parameters"])
        if not any(np.max(np.abs((p - q)/SCALE)) < .005 for _, q in finalists):
            finalists.append((r["source"], p))
        if len(finalists) == POLISH_N:
            break
    exact_fits = [local(precise, src, p/SCALE, 2e-13) for src, p in finalists]
    accepted = [f for f in exact_fits if f["success"]]
    best = min(accepted or exact_fits, key=lambda r: r["rmse"])
    p = np.array(best["parameters"])
    pred = exact.eval(p)
    refined_pred = refined.eval(p)
    delta = pred-y
    return dict(best=best, final_accepted=bool(accepted), fast=fast_fits, exact=exact_fits,
                max_exact_refinement=np.max(np.abs(refined_pred-pred)),
                residual_real=delta.real.tolist(), residual_imag=delta.imag.tolist(),
                DE=dict(initial_population_scaled=initial.tolist(), final_population_scaled=de.population.tolist(),
                        final_energy=de.population_energies.tolist(), objective_by_generation=history,
                        nfev=int(de.nfev), nit=int(de.nit), success=bool(de.success), message=str(de.message),
                        budget_exhausted=bool(de.nit == NGEN and not de.success)),
                budget=dict(de_pop=NPOP, de_generations=NGEN, local_max_nfev=NFEV,
                            max_fast_starts=LOCAL_N, max_exact_starts=POLISH_N))


def run():
    FIT.mkdir(exist_ok=True)
    plan = read_json(OUT / "plan.json")
    obs = read_json(OUT / "observation_seal.json")
    assert file_sha256(OUT / "plan.json") == obs["plan"]
    solver_inputs = {f: file_sha256(HERE / f) for f in ("solve.py", "common.py", "kernel.py")}
    fits = {}
    for key, spec in plan.items():
        path = OUT / "observations" / f"{key}.npz"
        output = FIT / f"{key}.json"
        sha = file_sha256(path)
        assert sha == obs["observations"][key]["observation"]
        context = dict(observation=sha, solver=solver_inputs, plan=obs["plan"],
                       numpy=np.__version__, scipy=sys.modules["scipy"].__version__, python=sys.version)
        if not output.exists() or read_json(output).get("inputs") != context:
            with np.load(path, allow_pickle=False) as obs_data:
                assert set(obs_data.files) == {"wave_nm", "r_hat", "sigma_r", "frames_e", "opd_nom_nm", "cross_cal_e"}
                w, y, sigma = (obs_data[n] for n in ("wave_nm", "r_hat", "sigma_r"))
            weight = 1. / sigma
            weight /= np.median(weight)
            result = fit(w, y, weight, spec["route"], spec["gate"] != "A")
            atomic_json(output, {"inputs": context, **result})
        fits[key] = file_sha256(output)
        result = read_json(output)
        print(key, result["best"]["rmse"], result["final_accepted"], flush=True)
    atomic_json(OUT / "fit_seal.json", {"obs_seal": file_sha256(OUT / "observation_seal.json"), "fits": fits})


if __name__ == "__main__":
    run()
