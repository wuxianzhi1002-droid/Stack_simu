import sys
sys.dont_write_bytecode = True

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
from datetime import datetime, timezone
from time import perf_counter

from inputs import (CODE, OUTPUT, atomic_json, digest, environment, gate_calibration,
                    load_contract, np, read_json, run_input_snapshot, verify_commitment)
from design_n200 import OBS_FIELDS
from fit import FLAGS, FitObjective, fit_case, score

from gpu_backend import Backend, spatial_matrix, spatial_power


SMOKE_CASES = (
    "A_4b_Tier1_typical_000_A01",
    "B_4b_Tier1_typical_000_A01",
    "A_5a_Tier1_typical_000_A01",
    "A_4b_Tier1_typical_000_P2p0",
)


def select_rows(rows, shard, sample):
    index, count = map(int, shard.split("/"))
    if not 0 <= index < count:
        raise ValueError("Shard must be 0-based, e.g. 0/4")
    if sample:
        if shard != "0/1":
            raise ValueError("CPU sample uses one shard")
        targets = SMOKE_CASES if sample == 4 else SMOKE_CASES[:2]
        by_id = {r["case_id"]: r for r in rows}
        return [by_id[case] for case in targets]
    return [row for j, row in enumerate(rows) if j % count == index]


def observation_paths(out, row):
    observations = out / "observations"
    return observations / f"{row['obs_id']}.npz", observations / f"{row['obs_id']}.json"


def signature(out):
    names = ("inputs.py", "compat.py", "gpu_backend.py", "fit.py", "design_n200.py",
             "gen_truth_n200.py", "observe_n200.py", "run_g1_production.py", "profile_search.py")
    files = {name: digest(CODE / name) for name in names}
    files["frozen_inputs.json"] = digest(CODE / "frozen_inputs.json")
    files["truth_commitment.json"] = digest(out / "truth_commitment.json")
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def observation_phase(out, rows, sig):
    from observe_n200 import save_observation
    verify_commitment(out)
    truth = read_json(out / "private/truth.json")["specimens"]
    visited = set()
    for row in rows:
        if row["obs_id"] in visited:
            continue
        visited.add(row["obs_id"])
        try:
            save_observation(out, row, truth[row["sample_id"]], sig)
        except (ArithmeticError, ValueError) as exc:
            # Keep an observer failure in the denominator. A lock conflict is an infrastructure error.
            path, lock = observation_paths(out, row)
            if path.exists() or lock.exists():
                raise
            try:
                atomic_json(lock, {"signature": sig, "execution_failure": str(exc)}, exclusive=True)
            except FileExistsError:
                if read_json(lock)["signature"] != sig:
                    raise
        print("observe", row["obs_id"], flush=True)


def isolate_truth():
    def deny(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes)):
            return
        path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0])
        blocked_dirs = {"private", "private_truth_vault", "scoring_only"}
        restricted = {"gen_truth_n200.py", "observe_n200.py", "score_stage_b.py"}
        paths = (path, path.resolve())
        if any(blocked_dirs.intersection(part.casefold() for part in candidate.parts)
               or candidate.name.casefold() in restricted for candidate in paths):
            raise PermissionError("Solver cannot open private generation or scoring inputs")
    sys.addaudithook(deny)


def solve_phase(out, rows, sig, backend_name):
    isolate_truth()
    verify_commitment(out, public_only=True)
    prior = read_json(out / "public_prior.json")
    if prior["sigma_nm"] != 2:
        raise ValueError("Unexpected prior uncertainty")
    resident = {}
    operators = {}
    for row in rows:
        path, lock_path = observation_paths(out, row)
        lock = read_json(lock_path)
        if lock["signature"] != sig:
            raise ValueError(f"Stale observation {lock_path}")
        failure = lock.get("execution_failure")
        if failure is None and digest(path) != lock["sha256"]:
            raise ValueError(f"Observation SHA-256 mismatch: {path}")
        destination = out / "fits" / (row["case_id"] + ".json")
        identity = {"case": row, "observation_lock_sha256": digest(lock_path), "signature": sig,
                    "backend": backend_name}
        if destination.exists():
            existing = read_json(destination)
            if existing["identity"] != identity:
                raise ValueError(f"Checkpoint mismatch: {destination}")
            print("skip", row["case_id"], flush=True)
            continue
        if failure is None:
            began = perf_counter()
            with np.load(path, allow_pickle=False) as archive:
                if set(archive.files) != OBS_FIELDS:
                    raise ValueError(f"Unexpected observation fields: {path}")
                obs = dict(archive)
            route = row["route"]
            if route not in resident:
                resident[route] = Backend(backend_name, route, obs["cross_cal_e"])
            backend = resident[route]
            if not (np.array_equal(backend.cal, obs["cross_cal_e"]) and
                    np.array_equal(backend.waves, obs["wave_nm"]) and
                    np.array_equal(backend.ref.dd, obs["opd_nom_nm"])):
                raise ValueError("Observation references a different calibration")
            role = route, row["calibrated"]
            if role not in operators:
                operators[role] = backend.optical_operator("calibrated" if row["calibrated"] else "off")
            center = prior["centers_nm"][row["sample_id"]] if row["prior"] == "P2p0" else None
            try:
                obj = FitObjective(backend, obs["r_hat"], obs["sigma_r"], terms=operators[role], prior=center,
                                   calibrated=row["calibrated"])
                result = fit_case(obj, np.array(row["recipe_nm"]), row["seed"])
                record = {"fit": result, "diagnostic": lock["diagnostic"], "seconds": perf_counter()-began}
            except (FloatingPointError, ValueError, np.linalg.LinAlgError) as exc:
                failure = f"{type(exc).__name__}: {exc}"
        if failure is not None:
            record = {"execution_failure": failure, "diagnostic": lock.get("diagnostic", {})}
        try:
            atomic_json(destination, {"identity": identity, **record}, exclusive=True)
        except FileExistsError:
            if read_json(destination)["identity"] != identity:
                raise ValueError(f"Conflicting concurrent fit: {destination}")
        print("solve", row["case_id"], "failure" if failure else result["status"], flush=True)


def score_phase(out, rows):
    verify_commitment(out)
    truth = read_json(out / "private/truth.json")["specimens"]
    centers = load_contract()["roi_centers_mm"]
    for row in rows:
        case = read_json(out / "fits" / (row["case_id"] + ".json"))
        if "execution_failure" in case:
            flags = {key: bool(case["diagnostic"].get(key, False)) for key in FLAGS}
            flags["execution_failure"] = True
            metrics = {"pass": False, "flags": flags, "failures": flags, "film_bound_hit": None}
        else:
            metrics = score(np.array(truth[row["sample_id"]]), case["fit"], centers, case["diagnostic"])
        atomic_json(out / "scores" / (row["case_id"] + ".json"),
                    {"case": row, "metrics": metrics,
                     "fit_sha256": digest(out / "fits" / (row["case_id"] + ".json"))})


def noiseless_b(out, backend_name):
    from fit import bounds, refine
    cal, sigma = gate_calibration("4b")
    backend = Backend(backend_name, "4b", cal)
    matrix = spatial_matrix(backend.contract)
    # Independent post-projection power mapping with the same raw cross-charge reference.
    recipe = np.array([30., 10., 40., 40.])
    truth = np.r_[100., 0., 0., recipe, 0.]
    ideal = backend.ref.evaluate(truth)
    observed = (spatial_power(matrix, (ideal.real*cal)) +
                1j*spatial_power(matrix, (ideal.imag*cal))) / cal
    terms = backend.optical_operator("calibrated")
    z = backend.to_cpu(backend.predict(truth[None], terms))[0]
    obj = FitObjective(backend, observed, sigma, terms=terms)
    start = truth + np.array([.005, .00002, -.00002, 3., -2., 4., -4., .003])
    result = refine(obj, start, *bounds(recipe))
    metric = score(truth, result, backend.centers)
    model_diff = float(np.max(abs(z - observed)))
    report = {"fit": result, "metrics": metric, "independent_forward_max_abs": model_diff,
              "capture_row_sum_range": [float(matrix.sum(-1).min()), float(matrix.sum(-1).max())],
              "diagonal_range": [float(np.diagonal(matrix, axis1=1, axis2=2).min()),
                                 float(np.diagonal(matrix, axis1=1, axis2=2).max())],
              "pass": result["accepted"] and model_diff < 1e-12 and
              max(metric[x] for x in ("center_nm", "film_nm", "five_roi_nm")) < .001}
    atomic_json(out / "track_b_noiseless.json", report)
    if not report["pass"]:
        raise RuntimeError("Track B noiseless closure failed")


def package(out, file):
    from verify_readonly import verify
    verify(out)
    if file.resolve().is_relative_to(out.resolve()):
        raise ValueError("Package must be outside its sealed output directory")
    with file.open("xb") as stream, tarfile.open(fileobj=stream, mode="w:gz") as archive:
        archive.add(out, arcname=out.name)
        archive.add(CODE, arcname=CODE.as_posix(), filter=lambda item: None if "__pycache__" in item.name else item)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    parser.add_argument("--backend", choices=("numpy", "cupy"), required=True)
    samples = parser.add_mutually_exclusive_group()
    samples.add_argument("--sample-two", action="store_true")
    samples.add_argument("--sample-smoke", action="store_true")
    parser.add_argument("--shard", default="0/1")
    parser.add_argument("--phase", choices=("observe", "solve", "score"))
    parser.add_argument("--package-out", type=Path)
    args = parser.parse_args()
    sample = 4 if args.sample_smoke else 2 if args.sample_two else 0
    if args.backend == "numpy" and not sample:
        parser.error("Phase 1 NumPy permits only --sample-two or --sample-smoke")
    if args.out is None:
        args.out = OUTPUT / ("g1_cpu_smoke" if args.sample_smoke else "g1_cpu_sample" if args.sample_two else "g1")
    if args.out.resolve() == (OUTPUT / "g1_cpu_sample").resolve() and not args.package_out:
        parser.error("Use a new output directory to preserve the original sealed CPU sample")
    before = run_input_snapshot()
    if args.package_out:
        package(args.out, args.package_out)
        return
    if (args.out / "manifest_sha256.json").exists():
        raise RuntimeError("This G1 run is sealed")
    if args.phase is None:
        from gen_truth_n200 import generate
        generate(args.out)
    sig = signature(args.out)
    rows = select_rows(read_json(args.out / "public_plan.json")["rows"], args.shard, sample)
    if args.phase:
        if args.phase == "observe":
            observation_phase(args.out, rows, sig)
        elif args.phase == "solve":
            solve_phase(args.out, rows, sig, args.backend)
        else:
            score_phase(args.out, rows)
        if before != run_input_snapshot():
            raise RuntimeError("Frozen inputs changed during phase")
        return
    logs = args.out / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    device = {}
    if args.backend == "cupy":
        import cupy
        device = {"cuda_runtime": cupy.cuda.runtime.runtimeGetVersion(),
                  "cuda_driver": cupy.cuda.runtime.driverGetVersion(),
                  "gpu": cupy.cuda.runtime.getDeviceProperties(0)["name"].decode()}
    atomic_json(logs / f"{stamp}_environment.json",
                {**environment(), **device, "signature": sig, "backend": args.backend, "shard": args.shard,
                 "argv": sys.argv, "frozen": before})
    if sample:
        noiseless_b(args.out, args.backend)
    for phase in ("observe", "solve", "score"):
        argv = [sys.executable, "-B", "-u", *sys.argv, "--phase", phase]
        with (logs / f"{stamp}_{phase}.log").open("xb") as stream:
            result = subprocess.run(argv, stdout=stream, stderr=subprocess.STDOUT, check=False)
        if result.returncode:
            raise RuntimeError(f"{phase} failed. Read {stream.name}")
    if args.sample_smoke:
        metrics = {row["case_id"]: read_json(args.out / "scores" / (row["case_id"] + ".json"))["metrics"]
                   for row in rows}
        passed = sum(result["pass"] for result in metrics.values())
        atomic_json(args.out / "smoke_gate.json", {
            "n_scheduled": len(rows), "n_pass": passed, "pass": passed == len(rows), "cases": metrics})
        print(f"CPU smoke comprehensive gate: {passed}/{len(rows)}", flush=True)
    atomic_json(logs / f"{stamp}_input_after.json", run_input_snapshot())
    if before != run_input_snapshot():
        raise RuntimeError("Frozen inputs changed during run")
    if args.sample_smoke and passed != len(rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
