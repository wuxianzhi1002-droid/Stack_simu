import sys
sys.dont_write_bytecode = True

from time import perf_counter
from inputs import np
from compat import stage
from scipy.optimize import differential_evolution, least_squares
from scipy.stats import qmc
from profile_search import BUDGETS, ProfileSearch, basin

STEP = np.array([1e-6, 1e-6, 1e-6, 1e-5, 1e-5, 1e-5, 1e-5, 1e-6])
SCALE = stage.SCALE
FLAGS = ("execution_failure", "saturation_failure", "missing_channel", "demod_ill_conditioned",
         "track_mismatch", "psd_violation", "solver_fallback", "fringe_jump")


def bounds(recipe):
    low, high = stage.LO.copy(), stage.HI.copy()
    low[3:7] = np.maximum(.5, recipe - 15)
    high[3:7] = recipe + 15
    return low, high


class FitObjective:
    def __init__(self, backend, observation, sigma, *, terms=None, prior=None, calibrated=False):
        self.backend = backend
        self.xp = xp = backend.xp
        self.obs = xp.asarray(observation, dtype=xp.complex128)
        if not np.isfinite(observation).all() or not np.isfinite(sigma).all() or (np.asarray(sigma) < 0).any():
            raise ValueError("Nonfinite complex observation or invalid sigma")
        self.weight = xp.asarray(1 / np.hypot(sigma, .01), dtype=xp.float64)
        self.prior = None if prior is None else xp.asarray(prior, dtype=xp.float64)
        self.scale = xp.asarray(SCALE)
        self.host_obs = np.asarray(observation, dtype=np.complex128)
        self.host_weight = 1/np.hypot(sigma, .01)
        self.host_prior = None if prior is None else np.asarray(prior, dtype=np.float64)
        self.calibrated = calibrated
        self.terms = terms
        self.key = None
        self.pair = None
        self.jac_batches = 0
        self.energy_batches = []

    def residual_device(self, vectors, *, single_batch=False):
        xp = self.xp
        p = xp.asarray(vectors, dtype=xp.float64) * self.scale
        dif = (self.backend.predict(p, self.terms, single_batch=single_batch) - self.obs) * self.weight
        result = xp.concatenate((dif.real.reshape(len(p), -1), dif.imag.reshape(len(p), -1)), axis=1)
        if self.prior is not None:
            result = xp.concatenate((result, (p[:, 3:7] - self.prior) / 2), axis=1)
        return result

    def energy(self, scipy_vectors):
        vectors = np.atleast_2d(scipy_vectors.T)
        residuals = self.residual_device(vectors)
        energies = self.backend.to_cpu(self.xp.mean(residuals**2, axis=1))
        self.energy_batches.append(self.backend.last_chunks.copy())
        if not np.isfinite(energies).all():
            raise FloatingPointError("DE encountered NaN/Inf")
        return energies

    def exact_pair(self, vector):
        vector = np.ascontiguousarray(vector, dtype=np.float64)
        key = vector.tobytes()
        if key != self.key:
            d = np.diag(STEP)
            batch = np.vstack((vector, vector + d, vector - d))
            result = self.residual_device(batch, single_batch=True)
            xp = self.xp
            jac = (result[1:9] - result[9:17]).T / (2 * xp.asarray(STEP))
            packed = self.backend.to_cpu(xp.column_stack((result[0], jac)))
            if not np.isfinite(packed).all():
                raise FloatingPointError("TRF encountered NaN/Inf")
            self.key = key
            self.pair = packed[:, 0], packed[:, 1:]
            self.jac_batches += 1
        return self.pair

    def residual(self, vector):
        return self.exact_pair(vector)[0]

    def jacobian(self, vector):
        return self.exact_pair(vector)[1]


def refine(objective, start, low, high, *, max_nfev=65):
    lo, hi = low/SCALE, high/SCALE
    start = np.clip(start/SCALE, lo+1e-12, hi-1e-12)
    result = least_squares(objective.residual, start, jac=objective.jacobian,
                           bounds=(lo, hi), method="trf", max_nfev=max_nfev,
                           gtol=2e-10, xtol=2e-12, ftol=2e-12)
    length = objective.host_obs.size
    raw = (result.fun[:length] + 1j*result.fun[length:2*length])/objective.host_weight.ravel()
    return {"start": (start*SCALE).tolist(), "fit": (result.x*SCALE).tolist(),
            "raw_rms": float(np.sqrt(np.mean(abs(raw)**2))), "low": low.tolist(), "high": high.tolist(),
            "status": int(result.status), "accepted": bool(result.success),
            "nfev": result.nfev, "optimality": float(result.optimality),
            "res_rms": float(np.sqrt(np.mean(result.fun**2))), "termination": result.message}


def _rank_basins(candidates, limit):
    chosen = []
    seen = set()
    for source, parameters in candidates:
        key = basin(parameters)
        if key not in seen:
            chosen.append((source, parameters))
            seen.add(key)
        if len(chosen) == limit:
            break
    return chosen


def _fit_attempt(objective, proxy, recipe, low, high, seed, spec, *, enhanced):
    n_l, n_dz, n_pick, n_tilt, count, generations, n_exact = spec
    began = perf_counter()
    profiled, films = proxy.profile(recipe, low, high, seed, spec)
    if len(profiled) < count//2:
        raise ValueError("ROI-0 profile returned fewer than half a population")
    profile_seconds = perf_counter()-began
    initial = qmc.scale(qmc.LatinHypercube(8, seed=seed).random(count), low, high)
    inserted = min(len(profiled), count//2)
    initial[:inserted] = np.stack([x*SCALE for _, x in profiled[:inserted]])
    began = perf_counter()
    de = differential_evolution(objective.energy, list(zip(low/SCALE, high/SCALE)),
                                init=initial/SCALE, popsize=count//8, seed=seed, maxiter=generations,
                                tol=1e-8, atol=0., updating="deferred", vectorized=True, polish=False)
    objective.backend.synchronize()
    de_seconds = perf_counter()-began
    began = perf_counter()
    de_rank = np.argsort(de.population_energies, kind="stable")
    de_first = ("DE_1", de.population[de_rank[0]]*SCALE)
    public = np.r_[100., 0., 0., recipe, 0.]
    choices = [(f"DE_{k+2}", de.population[i]*SCALE) for k, i in enumerate(de_rank[1:14])]
    choices.extend((f"profile_{k+1}", x*SCALE) for k, (_, x) in enumerate(profiled))
    strict_costs = objective.energy(np.stack([p/SCALE for _, p in choices]).T)
    ranked = [choices[k] for k in np.argsort(strict_costs, kind="stable")]
    profile_ranked = [item for item in ranked if item[0].startswith("profile_")]
    profile_reserved = _rank_basins(profile_ranked, 4)
    selected = _rank_basins([("public_nominal", public), de_first, *profile_reserved, *ranked], 10)
    fast_runs = [proxy.fast_fit(source, p, low, high) for source, p in selected]
    fast_seconds = perf_counter()-began
    best_fast = sorted(fast_runs, key=lambda row: row["res_rms"])
    # Different seeds can converge to the same analytic optimum. Fill any vacated
    # strict slots from the original, separately evaluated profile and DE basins.
    polished_seeds = [(r["source"]+"_fast", np.array(r["fit"])) for r in best_fast]
    fallback_seeds = [(r["source"]+"_unpolished", np.array(r["start"])) for r in best_fast]
    if not enhanced:
        reserved_de_bin = basin(de_first[1])
        polished_seeds = [item for item in polished_seeds if basin(item[1]) != reserved_de_bin]
        fallback_seeds = [item for item in fallback_seeds if basin(item[1]) != reserved_de_bin]
    shortlist = _rank_basins([*polished_seeds, *fallback_seeds], n_exact)
    if len(shortlist) != n_exact:
        raise ValueError("Insufficient distinct basins for the exact-TRF shortlist")
    strict_starts = shortlist if enhanced else [*shortlist, de_first]
    strict_runs = []
    began = perf_counter()
    for source, start in strict_starts:
        local = refine(objective, start, low, high, max_nfev=120)
        strict_runs.append({"source": source, **local})
    objective.backend.synchronize()
    trf_seconds = perf_counter()-began
    winner = min(strict_runs, key=lambda row: (not row["accepted"], row["res_rms"]))
    return {**winner, "local_runs": strict_runs, "fast_runs": fast_runs,
            "strict_seed_ranking": [{"source": a, "start": p.tolist(), "energy": float(e)}
                                    for (a, p), e in zip(choices, strict_costs)],
            "profile_candidates": [{"energy": float(e), "parameters": (p*SCALE).tolist()} for e, p in profiled],
            "profile_film_candidates": films.tolist(), "profile_inserted": inserted,
            "profile_seconds": profile_seconds, "de_seconds": de_seconds,
            "fast_seconds": fast_seconds, "trf_seconds": trf_seconds,
            "budget": {"n_L": n_l, "n_dz": n_dz, "n_pick_L": n_pick, "n_tilt_eval": n_tilt,
                       "population": count, "generations": generations, "exact_fast_starts": n_exact},
            "de_nit": de.nit, "de_success": bool(de.success), "de_message": de.message,
            "de_energy": float(de.fun), "seed": seed, "de_population": (de.population*SCALE).tolist(),
            "de_population_energies": de.population_energies.tolist(), "initial_population": initial.tolist()}


def fit_case(objective, recipe, seed):
    low, high = bounds(recipe)
    proxy = ProfileSearch(objective)
    attempts = [_fit_attempt(objective, proxy, recipe, low, high, seed, BUDGETS[0], enhanced=False)]
    first = attempts[0]
    triggers = []
    if not first["accepted"]:
        triggers.append("trf_rejected")
    if first["raw_rms"] > .045:
        triggers.append("raw_rms_gt_0.045")
    if triggers:
        retry_seed = int(np.random.SeedSequence([seed, 1]).generate_state(1)[0])
        attempts.append(_fit_attempt(objective, proxy, recipe, low, high, retry_seed, BUDGETS[1], enhanced=True))
    selected = min(range(len(attempts)), key=lambda i: (not attempts[i]["accepted"], attempts[i]["res_rms"]))
    winner = attempts[selected]
    times = {key: sum(a[key] for a in attempts) for key in (
        "profile_seconds", "de_seconds", "fast_seconds", "trf_seconds")}
    return {**winner, **times, "solver_fallback": not winner["accepted"], "attempts": attempts,
            "selected_attempt": selected, "retry_triggers": triggers,
            "coarse_mix_condition": proxy.mix_condition, "de_chunks": objective.energy_batches,
            "jac_b17_evaluations": objective.jac_batches}

def score(truth, fit, centers_mm, diagnostic=None):
    actual = np.asarray(fit["fit"])
    delta = actual - truth
    region = 1000*delta[0] + 1e6*centers_mm @ (
        np.tan(np.deg2rad(actual[1:3])) - np.tan(np.deg2rad(truth[1:3])))
    flags = {name: bool((diagnostic or {}).get(name, False)) for name in FLAGS}
    flags["fringe_jump"] = bool(abs(1000*delta[0]) > stage.FRINGE_JUMP_NM or flags["fringe_jump"])
    flags["solver_fallback"] = bool(fit.get("solver_fallback", False))
    films = abs(delta[3:7])
    errors = {"center_nm": float(abs(1000*delta[0])), "film_nm": float(max(films)),
              "five_roi_nm": float(max(abs(region))), "max_tilt_deg": float(max(abs(delta[1:3]))),
              "film_each_nm": films.tolist(), "roi_signed_nm": region.tolist(),
              "tilt_signed_deg": delta[1:3].tolist(), "dz_signed_nm": float(1000*delta[7])}
    old_bound = np.minimum(actual[3:7]-stage.LO[3:7], stage.HI[3:7]-actual[3:7])
    low, high = np.asarray(fit["low"]), np.asarray(fit["high"])
    new_bound = np.minimum(actual[3:7]-low[3:7], high[3:7]-actual[3:7])
    failed = {"center": errors["center_nm"] >= 1, "tilt": errors["max_tilt_deg"] >= .002,
              "five_roi": errors["five_roi_nm"] > 2.5, "film": errors["film_nm"] >= 5,
              "trf_rejected": not fit["accepted"], **flags}
    return {**errors, "flags": flags, "failures": failed, "legacy_min_film_margin_nm": float(min(old_bound)),
            "film_bound_hit": bool(np.any(old_bound <= stage.GATE_FILM_BOUND_MARGIN_NM)),
            "new_min_film_margin_nm": float(min(new_bound)),
            "new_film_bound_hit": bool(np.any(new_bound <= .05)),
            "pass": not any(failed.values())}
