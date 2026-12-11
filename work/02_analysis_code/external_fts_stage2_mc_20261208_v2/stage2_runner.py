"""Build blind observations and commit one atomic checkpoint per case."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

for thread_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[thread_var] = "1"
sys.dont_write_bytecode = True


from stage2_noise_generator import Acquisition, OUT, CODE, WORKPOINT, cases, case
from stage2_blind_solver import solve
from fit_seven_v1 import OBSERVATION, GEOMETRY, INSTRUMENT, hash_file
from spectral_acquisition import SPECTRAL
from instrument_calibration import CALIBRATION, load_calibration


def atomic_bytes(path, content):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as stream:
        temp = Path(stream.name)
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def atomic_json(path, record):
    atomic_bytes(path,(json.dumps(record,indent=2,allow_nan=False)+"\n").encode())



FORMAL = ("mc1", "mc2", "mc3", "mc4", "finite_audit")
MAX_WALL_S = 18000.0


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint():
    from physics_chain import FIT_DE03_JSON, EQ99X_CSV
    sources = [WORKPOINT, SPECTRAL, CALIBRATION, OBSERVATION, GEOMETRY, INSTRUMENT, FIT_DE03_JSON, EQ99X_CSV]
    sources.extend(sorted(CODE.glob("*.py")))
    for name in ("physics_chain", "stage1_bias_sweep", "stage1_random_covariance",
                 "fit_seven_de_v3", "fit_seven_v1", "fit_gap_v1"):
        sources.append(Path(sys.modules[name].__file__))
    return {str(p.relative_to(CODE.parents[2]).as_posix()): hash_file(p) for p in sources}


def signature_of(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode("utf-8")).hexdigest()


def init_worker():
    global acquisition, instrument_frequency
    acquisition = Acquisition()
    instrument_frequency = load_calibration(acquisition.freq)


def fit_case(spec, zero=False):
    started = perf_counter()
    obs, diagnostics = acquisition.generate(spec, zero=zero)
    gen_seconds = perf_counter() - started
    calibrated = instrument_frequency[spec["point"]]
    fits = [solve(*o, calibrated_wavenumber=calibrated, scratch=OUT) for o in obs]
    return {"case": spec, "generation_seconds": gen_seconds, "seconds": perf_counter() - started,
            "diagnostics": diagnostics, "fits": fits}


def execute(spec, signature, audit=False):
    source = OUT / "checkpoints" / (spec["case_id"] + ".json")
    if audit:
        from finite_audit import finite_fit
        original = read_json(source)
        if original["signature"] != signature or original["case"] != spec:
            raise ValueError(f"Stale source checkpoint: {source}")
        observations, _ = acquisition.generate(spec)
        audits = {fit["estimator_mode"]: finite_fit(acquisition, spec, obs, fit, instrument_frequency[spec["point"]])
                  for obs, fit in zip(observations, original["fits"], strict=True)}
        atomic_json(OUT / "finite_audit" / source.name, dict(
            case_id=spec["case_id"], signature=signature,
            checkpoint_sha256=hash_file(source), estimators=audits))
    else:
        result = fit_case(spec)
        atomic_json(source, dict(result, signature=signature))
        print(spec["case_id"], round(result["seconds"], 3), flush=True)


def workload():
    sizes = {batch: len(cases(batch)) for batch in FORMAL}
    fits = {batch: sum(3 if spec["zpd"] is not None else 1 for spec in cases(batch))
            for batch in FORMAL if batch != "finite_audit"}
    return sizes, fits


def prereq(mode, signature):
    path = OUT / (mode + ".json")
    if not path.is_file():
        raise RuntimeError(f"Required {mode} run is missing")
    report = read_json(path)
    if report["signature"] != signature or not report["passed"]:
        raise RuntimeError(f"{mode} prerequisite failed or code changed")
    return report


def qualification(batch, workers, files, signature, resume):
    path = OUT / (batch + ".json")
    if path.exists() and resume:
        record = read_json(path)
        if record["signature"] == signature:
            print(f"{batch}: existing report, pass={record['passed']}", flush=True)
            return int(not record["passed"])
        raise RuntimeError(f"Stale qualification report: {path}")
    if batch == "benchmark":
        prereq("zero", signature)
    startup = perf_counter()
    init_worker()
    startup = perf_counter() - startup
    if batch == "zero":
        report = fit_case(case(batch, 0, factor="E1"), zero=True)
        target = acquisition.bundle["theta_opt"]
        fit = report["fits"][0]
        abs_dL = {key: float(abs(fit[key][0] - target[0]) * 1000) for key in ("theta_ols", "theta_wls")}
        report.update(abs_dL_nm=abs_dL, forward_validation=acquisition.acq.audit(),
                      passed=max(abs_dL.values()) < .05)
    else:
        report = fit_case(case(batch, 0, strategy="simultaneous_power_monitor"))
        sizes, fit_counts = workload()
        fit_time = report["fits"][0]["seconds"]
        # Optimistic six-way projection: use single-worker time for each fit and
        # exclude process startup, contention, I/O, old finite closure, 8x fits.
        projected = (sum(fit_counts.values()) * fit_time
                     + sum(sizes[k] for k in fit_counts) * report["generation_seconds"]) / workers
        converged = all(fit["native"]["success"] and fit["wls"]["success"] for fit in report["fits"])
        report.update(batch_sizes=sizes, nonlinear_fit_counts=fit_counts,
                      projected_wall_s_ideal=projected, projection_workers=workers, max_wall_s=MAX_WALL_S,
                      main_case_both_solvers_converged=converged,
                      passed=projected <= MAX_WALL_S and converged)
    report.update(startup_seconds=startup, signature=signature, input_sha256=files,
                  python=sys.version, threads={key: os.environ[key] for key in
                          ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")})
    atomic_json(path, report)
    print(batch, {k: report[k] for k in ("passed", "seconds")}, flush=True)
    if batch == "zero":
        print("Zero abs_dL_nm:", report["abs_dL_nm"], flush=True)
    else:
        print("Projected minutes:", report["projected_wall_s_ideal"] / 60., flush=True)
    return int(not report["passed"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", required=True, choices=(*FORMAL, "smoke", "zero", "benchmark"))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if sys.version_info[:3] != (3, 12, 4) or args.workers < 1:
        parser.error("Use Python 3.12.4 and a positive worker count")
    OUT.mkdir(parents=True, exist_ok=True)
    files = fingerprint()
    signature = signature_of(files)
    if args.batch in ("zero", "benchmark"):
        return qualification(args.batch, args.workers, files, signature, args.resume)
    prereq("zero", signature)
    prereq("benchmark", signature)
    if args.batch != "smoke":
        prereq("smoke", signature)
    started = perf_counter()
    audit = args.batch == "finite_audit"
    work = cases(args.batch)
    pending = []
    for spec in work:
        name = spec["case_id"] + ".json"
        source = OUT / "checkpoints" / name
        path = OUT / ("finite_audit" if audit else "checkpoints") / name
        if not path.exists():
            pending.append(spec)
            continue
        if not args.resume:
            raise FileExistsError(f"Use --resume for {path}")
        record = read_json(path)
        valid = (record["checkpoint_sha256"] == hash_file(source) if audit else record["case"] == spec)
        if record["signature"] != signature or not valid:
            raise ValueError(f"Stale checkpoint: {path}")

    if pending:
        with ProcessPoolExecutor(max_workers=args.workers, initializer=init_worker) as pool:
            futures = [pool.submit(execute, spec, signature, audit) for spec in pending]
            for future in futures:
                future.result()
    duration = perf_counter() - started
    if args.batch == "smoke":
        scenarios = [read_json(OUT / "checkpoints" / (spec["case_id"] + ".json")) for spec in work]
        passed = all(s["diagnostics"]["main_detector_saturation_count"] == 0 and
                     all(f["native"]["success"] and f["wls"]["success"] for f in s["fits"])
                     for s in scenarios)
        atomic_json(OUT / "smoke.json", dict(signature=signature, passed=passed, wall_s=duration))
        if not passed:
            raise RuntimeError("Smoke convergence/saturation gate failed")
    print(f"{args.batch}: {len(pending)} new cases in {duration:.3f} s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
