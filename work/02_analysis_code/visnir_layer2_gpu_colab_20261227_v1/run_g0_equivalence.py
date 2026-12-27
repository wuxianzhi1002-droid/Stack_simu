import sys
sys.dont_write_bytecode = True

import argparse
import csv
from pathlib import Path
from time import perf_counter
from inputs import (CONTRACT_SHA, OPTICS_DATA, OUTPUT, atomic_json, environment, gate_calibration,
                    np, read_json, run_input_snapshot)
from compat import csv_kernel, stage
from fit import FitObjective, SCALE, STEP, bounds, fit_case, refine, score
from gpu_backend import Backend

NOMINAL = np.array([100., 0., 0., 30., 10., 40., 40., 0.])
THICK = np.array([100., .008, .005, 60., 18., 65., 65., 0.])
STARTS = np.array([[100.005, .00002, -.00002, 33., 8., 44., 36., .003],
                   [99.99, -.00004, .00003, 28., 12., 39., 45., -.006]])


def compare(a, b):
    a, b = np.asarray(a), np.asarray(b)
    absolute = float(np.max(abs(a-b)))
    scale = float(np.max(abs(b)))
    relative = absolute / max(scale, np.finfo(float).tiny)
    return {"absolute_max": absolute, "relative_max_norm": relative,
            "pass": absolute < 1e-12 and relative < 1e-12}


def local_fit(backend, obs, sigma, truth, starts, *, recipe=None, max_nfev=65, mode="off"):
    if recipe is None:
        recipe = stage.RECIPES_4[0]
    obj = FitObjective(backend, obs, sigma, terms=backend.optical_operator(mode))
    return [{**result, "metrics": score(truth, result, backend.centers)}
            for start in starts for result in [refine(obj, start, *bounds(recipe), max_nfev=max_nfev)]]


def run_route(name, route, reference):
    started = perf_counter()
    cal, sigma = gate_calibration(route)
    backend = Backend(name, route, cal)
    ideal = Backend(name, route, cal, real=False)
    original = csv_kernel.TableCalibratedResponse(ideal.waves, route, cal, design_label=ideal.ref.design, rf=True)
    unit = float(np.max(abs(ideal.to_cpu(ideal.predict(np.vstack((NOMINAL, THICK)))) -
                            np.stack([original.evaluate(p) for p in (NOMINAL, THICK)]))))
    observed = backend.to_cpu(backend.predict(NOMINAL[None]))[0]
    model_comparison = float(np.max(abs(observed-backend.ref.evaluate(NOMINAL))))
    closure = local_fit(backend, observed, sigma, NOMINAL, STARTS)
    closure_ok = all(row["accepted"] and max(row["metrics"][key] for key in (
        "center_nm", "film_nm", "five_roi_nm")) < .001 for row in closure)
    objective = FitObjective(backend, observed if reference is None else
                             np.array(reference["observation_re"])+1j*np.array(reference["observation_im"]), sigma)
    rng = np.random.default_rng(2026122701)
    delta = rng.normal(size=(64, 8)) * np.array([.03, .0005, .0005, 3., 2., 4., 4., .03])
    vectors = (NOMINAL + delta)/SCALE if reference is None else np.array(reference["scaled_candidates"])
    jac_input = vectors[0]
    energies = objective.energy(vectors.T)
    de_chunks = objective.energy_batches[-1]
    residual, jac = objective.exact_pair(jac_input)
    n = objective.jac_batches
    objective.residual(jac_input.copy())
    objective.jacobian(jac_input.copy())
    cache_ok = objective.jac_batches == n
    jac_chunks = backend.last_chunks.copy()
    if reference is None:
        scalar = [backend.to_cpu(objective.residual_device(v[None]))[0] for v in vectors]
        scalar_energy = np.mean(np.asarray(scalar)**2, axis=1)
        perturb = np.diag(STEP)
        plus_minus = [backend.to_cpu(objective.residual_device(v[None]))[0]
                      for v in np.vstack((jac_input + perturb, jac_input - perturb))]
        scalar_jac = (np.array(plus_minus[:8])-np.array(plus_minus[8:])).T/(2*STEP)
    else:
        scalar_energy, scalar_jac = reference["energy"], reference["jacobian"]
    energy_check, jac_check = compare(energies, scalar_energy), compare(jac, scalar_jac)
    finite_ok = bool(np.isfinite(energies).all() and np.isfinite(jac).all() and np.isfinite(residual).all())
    rejected = []
    for invalid in (np.nan, np.inf):
        for method in ("energy", "jacobian"):
            bad = jac_input.copy()
            bad[0] = invalid
            try:
                objective.energy(bad[:, None]) if method == "energy" else objective.jacobian(bad)
            except FloatingPointError:
                rejected.append([str(invalid), method])
    with (OPTICS_DATA / f"layer2_injections_{route}.csv").open(encoding="utf-8", newline="") as stream:
        frozen = {row["scenario"]: row for row in csv.DictReader(stream)}
    injections = {"deltaT_pos_both": {"delta_air": .04, "delta_etalon": .04},
                  "deltaT_neg_both": {"delta_air": -.04, "delta_etalon": -.04},
                  "pzt_x_10urad": {"tip_urad": 10.},
                  "pzt_y_10urad": {"tip_urad": 10., "tip_axis": 1}}
    if route == "5a":
        injections.update({f"pzt_{axis}_10urad_shared32": {"tip_urad": 10., "tip_axis": j, "shared": True}
                           for j, axis in enumerate("xy")})
    else:
        injections["spatial_cross_core"] = {"mix": "spatial"}
    results = {}
    for name_injection, kwargs in injections.items():
        terms = backend.upload(backend.ref.operator(**kwargs))
        injected = backend.to_cpu(backend.predict(NOMINAL[None], terms))[0]
        fits = local_fit(backend, injected, sigma, NOMINAL, [NOMINAL, STARTS[0]])
        win = min(fits, key=lambda f: (not f["accepted"], f["res_rms"]))
        metric = win["metrics"]
        control = frozen[name_injection]
        results[name_injection] = {"fits": fits, "winner": win, "frozen_film_nm": float(control["film_nm"]),
                                   "film_delta_nm": abs(metric["film_nm"]-float(control["film_nm"])),
                                   "gate_pass": win["accepted"] and abs(metric["film_nm"]-float(control["film_nm"])) < .001
                                   and ((metric["film_nm"] > 5) == (name_injection == "spatial_cross_core"))}
        print(route, name_injection, metric["film_nm"], flush=True)
    retries = []
    if route == "5a":
        for item in read_json(OPTICS_DATA / "pmma_thermal_trf_retries_5a.json"):
            temperature = item["dT_K"]
            if temperature not in (-.625, -.7) or item["mode"] != "air_only":
                continue
            injected = backend.to_cpu(backend.predict(THICK[None], backend.optical_operator(delta_air=temperature)))[0]
            retry, = local_fit(backend, injected, sigma, THICK, [np.array(item["retry"]["start"])],
                               recipe=stage.RECIPES_4[2], max_nfev=125)
            film = retry["metrics"]["film_nm"]
            retries.append({"temperature_K": temperature, "prior_status": item["initial_status"], "fit": retry,
                            "frozen_film_nm": item["metrics"]["film_nm"],
                            "gate_pass": retry["accepted"] and abs(film-item["metrics"]["film_nm"]) < .001
                            and (retry["metrics"]["pass"] == (temperature == -.625))})
    p_end = np.array([104.53, .0055, -.0028, 29.88, 10.41, 40.10, 39.06, 2.995])
    y_end = backend.to_cpu(backend.predict(p_end[None]))[0]
    end = fit_case(FitObjective(backend, y_end, sigma), stage.RECIPES_4[0], 2026122702)
    end["metrics"] = score(p_end, end, backend.centers)
    end["truth_observation_and_score_only"] = p_end.tolist()
    print(route, "end-to-end", end["metrics"]["pass"], end["de_seconds"], end["trf_seconds"], flush=True)
    return {"unit_max_abs": unit, "frozen_model_max_abs": model_comparison, "closure": closure,
            "injections": results, "air_only_retries": retries, "end_to_end": end,
            "energy_comparison": energy_check, "jacobian_comparison": jac_check,
            "rejected_nan_inf": rejected, "exact_cache_ok": cache_ok, "de_chunks": de_chunks,
            "jac_chunks": jac_chunks, "run_seconds": perf_counter()-started,
            "gates": {"unit": unit < 1e-12, "frozen_model": model_comparison < 1e-12, "closure": closure_ok,
                      "energy": energy_check["pass"], "jacobian": jac_check["pass"],
                      "finite": finite_ok and len(rejected) == 4 and cache_ok and jac_chunks == [17],
                      "injections": all(row["gate_pass"] for row in results.values()),
                      "retries": route != "5a" or (len(retries) == 2 and all(r["gate_pass"] for r in retries)),
                      "end_to_end": end["metrics"]["pass"]},
            "scaled_candidates": vectors.tolist(), "scaled_fd_step": STEP.tolist(),
            "energy": energies.tolist(), "jacobian": jac.tolist(), "residual": residual.tolist(),
            "observation_re": backend.to_cpu(objective.obs).real.tolist(),
            "observation_im": backend.to_cpu(objective.obs).imag.tolist(), "sigma_r": sigma.tolist()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=("numpy", "cupy"), required=True)
    parser.add_argument("--compare-cpu", type=Path)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if (args.backend == "cupy") != (args.compare_cpu is not None):
        parser.error("CuPy requires --compare-cpu; NumPy produces the reference")
    before = run_input_snapshot()
    reference = read_json(args.compare_cpu) if args.compare_cpu else None
    if reference is not None and (reference["backend"] != "numpy" or reference["contract_sha256"] != CONTRACT_SHA
                                  or reference["frozen_inputs"] != before or not reference["pass"]):
        raise ValueError("CPU comparison file is not a passing matching G0 lock")
    routes = {route: run_route(args.backend, route, reference["routes"][route] if reference else None)
              for route in ("4b", "5a")}
    unchanged = before == run_input_snapshot()
    result = {"backend": args.backend, "environment": environment(), "contract_sha256": CONTRACT_SHA,
              "inputs_unchanged": unchanged, "frozen_inputs": before, "routes": routes,
              "pass": unchanged and all(all(r["gates"].values()) for r in routes.values())}
    file = "cpu_reference_g0.json" if args.backend == "numpy" else "gpu_comparison_g0.json"
    atomic_json(args.out / file, result)
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
