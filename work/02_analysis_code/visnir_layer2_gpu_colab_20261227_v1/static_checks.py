import sys
sys.dont_write_bytecode = True

import argparse
import ast
from pathlib import Path

from inputs import CODE, OUTPUT, atomic_json, digest, read_json, run_input_snapshot


def audit(out):
    checks = {}
    for path in sorted(CODE.glob("*.py")):
        source = path.read_text(encoding="utf-8")
        parsed = ast.parse(source, filename=path.as_posix(), feature_version=(3, 12))
        compile(parsed, path.as_posix(), "exec")
        leaders = parsed.body[:2]
        if len(leaders) != 2 or ast.unparse(leaders[0]) != "import sys" or \
                ast.unparse(leaders[1]) != "sys.dont_write_bytecode = True":
            raise ValueError(f"Absent bytecode guard: {path}")
        for node in ast.walk(parsed):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "getattr":
                if any("trapz" in ast.unparse(item) for item in node.args[2:]):
                    raise ValueError(f"Eager NumPy fallback: {path}")
        checks[path.name] = digest(path)
    notebook = next(CODE.glob("*.ipynb"))
    raw = read_json(notebook)
    assert len(raw["cells"]) == 4
    for cell in raw["cells"]:
        compile("".join(cell["source"]), cell["id"], "exec")
    from compat import NumPyCompatibility, np
    from observe_n200 import observer
    from run_g1_production import isolate_truth
    for route, cal in (("4b", False), ("4b", True), ("5a", False)):
        assert callable(observer(route, cal))
    # Exercise the NumPy 2.x fallback with a namespace deliberately lacking trapz.
    evaluator = next(node for node in ast.parse((CODE / "inputs.py").read_text(encoding="utf-8")).body
                     if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "trapezoid")
    from types import SimpleNamespace
    modern = SimpleNamespace(trapezoid=lambda *a: 3)
    scope = {"np": modern}
    exec(compile(ast.Module(body=[evaluator], type_ignores=[]), "<synthetic_numpy2>", "exec"), scope)
    assert scope["trapezoid"]() == 3
    assert NumPyCompatibility().trapz(np.array([0., 1.])) == .5
    from scipy.optimize import differential_evolution
    sizes = []
    def vectorized(x):
        sizes.append(x.shape[1])
        return np.sum(x*x, axis=0)
    differential_evolution(vectorized, [(-1., 1.)]*8, seed=11, vectorized=True,
                           updating="deferred", popsize=8, maxiter=1, polish=False)
    assert sizes == [64, 64]
    frozen = run_input_snapshot()
    from fit import FitObjective, bounds
    from profile_search import ProfileSearch
    from compat import stage
    from gpu_backend import Backend
    from run_g0_equivalence import compare
    from inputs import gate_calibration
    reference = read_json(OUTPUT / "cpu_reference_g0.json")
    consistency = {}
    alias_probes = {}
    for route, data in reference["routes"].items():
        cal, sigma = gate_calibration(route)
        backend = Backend("numpy", route, cal)
        observed = np.array(data["observation_re"]) + 1j*np.array(data["observation_im"])
        objective = FitObjective(backend, observed, sigma)
        vector = np.array(data["scaled_candidates"])
        energies = compare(objective.energy(vector.T), data["energy"])
        jacobian = compare(objective.jacobian(vector[0]), data["jacobian"])
        if not (energies["pass"] and jacobian["pass"]):
            raise ValueError(f"Current CPU backend differs from G0 reference: {route}")
        consistency[route] = {"B64_energies": energies, "B17_jacobian": jacobian}
        # Exercise the actual frozen Gaussian profile and analytic model with old
        # NumPy aliases absent, while keeping the real local NumPy/SciPy libraries.
        aliases = {name: getattr(np, name) for name in ("trapz", "in1d", "row_stack") if hasattr(np, name)}
        for name in aliases:
            delattr(np, name)
        try:
            recipe = stage.RECIPES_4[0]
            search = ProfileSearch(objective)
            candidates, _ = search.profile(recipe, *bounds(recipe), 11, (64, 64, 4, 4, 8, 1, 1))
            assert candidates and np.isfinite(search.residual(candidates[0][1])).all()
            alias_probes[route] = {"removed": sorted(aliases), "profile_seeds": len(candidates)}
        finally:
            for name, value in aliases.items():
                setattr(np, name, value)
    # Exercise retry policy without creating a scientific case or using truth.
    from unittest.mock import patch
    from types import SimpleNamespace
    import fit
    retry_checks = {}
    for name, accepted, raw in (("residual", True, .046), ("status", False, .01)):
        calls = []
        def attempt(objective, proxy, recipe, low, high, seed, profile, *, enhanced):
            calls.append({"seed": seed, "budget": list(profile), "enhanced": enhanced})
            return {"accepted": True if enhanced else accepted, "raw_rms": .008 if enhanced else raw,
                    "res_rms": 1. if enhanced else 2., "profile_seconds": 0., "de_seconds": 0.,
                    "fast_seconds": 0., "trf_seconds": 0.}
        args = SimpleNamespace(energy_batches=[], jac_batches=0)
        with patch.object(fit, "ProfileSearch", return_value=SimpleNamespace(mix_condition=None)):
            with patch.object(fit, "_fit_attempt", side_effect=attempt):
                result = fit.fit_case(args, stage.RECIPES_4[0], 111)
        assert len(calls) == 2 and calls[1]["enhanced"] and result["selected_attempt"] == 1
        assert calls[1]["budget"][:2] == [4800, 3200] and calls[1]["budget"][4:] == [84, 52, 6]
        retry_checks[name] = {"calls": calls, "trigger": result["retry_triggers"]}
    isolate_truth()
    smoke = OUTPUT / "g1_cpu_smoke/final"
    score_target = smoke / "private/truth.json"
    permitted = (smoke / "public_plan.json", smoke / "public_prior.json",
                 next((smoke / "observations").glob("*.npz")), CODE / "profile_search.py")
    forbidden = (
        score_target, score_target.resolve(),
        smoke / "private" / ".." / "private" / "truth.json",
        smoke / "PRIVATE" / "truth.json", OUTPUT / "g1_cpu_sample/private/truth.json",
        Path("work/04_results_and_datasets/visnir_stage_b_screening_20261223_v2/private_truth_vault/t.json"),
        smoke / "scoring_only/report.json", CODE / "gen_truth_n200.py", CODE / "observe_n200.py")
    for path in permitted:
        with path.open("rb") as src:
            if not src.read(1):
                raise ValueError(f"Public solver input unexpectedly empty: {path}")
    for target in forbidden:
        try:
            target.read_bytes()
        except PermissionError:
            continue
        raise ValueError(f"Solver truth probe was not denied: {target}")
    report = {"python_asts": checks, "notebook_sha256": digest(notebook), "notebook_code_cells": 4,
              "protected_input_count": len(frozen), "numpy2_trapz_absent_simulation": True,
              "frozen_observer_adapted_ast_routes": ["4b off", "4b calibrated", "5a off"],
              "solver_truth_read_probes_denied": len(forbidden),
              "solver_public_read_probes_passed": len(permitted), "numpy_alias_path_probes": alias_probes, "enhanced_retry_policy_probes": retry_checks, "current_cpu_reference_recheck": consistency, "local_scipy_de_batch_sizes": sizes,
              "scipy_1_16_actual_runtime": False, "numpy_2_actual_runtime": False, "cuda_actual_runtime": False}
    atomic_json(out / "static_checks.json", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUTPUT)
    audit(parser.parse_args().out)
