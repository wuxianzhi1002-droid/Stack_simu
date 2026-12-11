"""Run exactly the separately approved S0 matrix, with resumable blind fits."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
import contextlib
from hashlib import sha256
import io
from itertools import product
import json
from pathlib import Path
import os
import subprocess
import sys
import time

from audit import CODE, OUT, ROOT, digest, read, write
from gate import ObservingAcquisition, environment, load_calibration, case
from inversion import K, fit_blind, fit_weights, observed_weights
from stage2_blind_solver import solve

import numpy as np

RESULT = OUT / "s0_20261210"
CHAINS = {"mc2_main_tier1_drift": ("mc2", "delayed"),
          "mc3_simultaneous_power_monitor": ("mc3", "simultaneous_power_monitor")}
ROUTES = ("orig", "mask", "rerank", "both")
WORKERS = 6

def object_hash(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()

def array_hash(value):
    return sha256(np.ascontiguousarray(value).tobytes()).hexdigest()

def observation_cases():
    for (chain, (batch, strategy)), seed in product(CHAINS.items(), range(5)):
        yield chain, seed, case(batch, seed, tier=1, strategy=strategy, c4="drift")

def observation_path(chain, seed):
    return RESULT / "observations" / f"{chain}_{seed:02}.npz"

def checkpoints():
    for chain, seed, spec in observation_cases():
        for route in ROUTES:
            yield chain, seed, spec, route, RESULT / "checkpoints" / f"{chain}_{seed:02}_{route}.json"

def qualification():
    environment()
    if K != 4 or not read(OUT / "zero.json")["passed"]:
        raise RuntimeError("S0 requires successful zero qualification and K=4")
    benchmark = read(OUT / "benchmark.json")
    for name, expected in benchmark["source_fingerprints"].items():
        if digest(CODE / name) != expected:
            raise ValueError(f"Qualified solver source changed: {name}")
    historical = read(OUT / "phase1_manifest.json")
    assert not historical["difference"]
    if not (RESULT / "frozen_before.json").is_file():
        raise RuntimeError("Run the S0-scoped audit before executing S0")
    # Compare the actual new snapshot with the preceding qualified snapshot.
    # A pre-existing bytecode delta is recorded separately, while all
    # scientific inputs must match the qualification's frozen source tree.
    reference = read(OUT / "frozen_after.json")
    current = read(RESULT / "frozen_before.json")
    changes = {key: {"qualified": reference.get(key), "s0_before": current.get(key)}
               for key in sorted(reference.keys() | current.keys())
               if current.get(key) != reference.get(key)}
    if any(not key.endswith(".pyc") for key in changes):
        raise ValueError(f"Qualification inputs changed: {changes}")
    return changes

def setup():
    global acquisition, calibrated
    acquisition = ObservingAcquisition()
    calibrated = load_calibration(acquisition.freq)["main"]

def prepare_observation(chain, seed, spec):
    path = observation_path(chain, seed)
    metadata = path.with_suffix(".json")
    if path.exists() and metadata.exists():
        row = read(metadata)
        if row["spec"] != spec or digest(path) != row["file_sha256"]:
            raise ValueError(f"Observation file invalid: {path}")
        return row
    started = time.perf_counter()
    acquisition.generate(spec)
    observed = acquisition.observed_fft
    floor = acquisition.outside_floor
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".npz.tmp")
    with temp.open("wb") as stream:
        np.savez(stream, observed=observed, floor=floor)
        stream.flush()
        os.fsync(stream.fileno())
    temp.replace(path)
    row = dict(chain=chain, seed=seed, spec=spec, spec_sha256=object_hash(spec),
               file_sha256=digest(path), observation_sha256=array_hash(observed),
               noise_floor_sha256=array_hash(floor), generation_wall_seconds=time.perf_counter()-started)
    write(metadata, row)
    return row

def fit_mask_audit(route, ref, floor):
    low_keep, low_weight, evidence = observed_weights(ref, floor, 1e9 / acquisition.freq)
    targeted = route in ("mask", "both")
    if targeted:
        ols_keep = low_keep
        wls_keep = low_keep & (low_weight > 0)
        if not np.array_equal(ols_keep, wls_keep):
            raise ValueError("Targeted OLS/WLS masks differ")
    else:
        ols_keep = np.ones_like(low_keep)
        wls_keep = fit_weights(abs(ref) / floor[:, None]) > 0
    def describe(keep):
        return dict(sha256_numpy_bool_c_order=array_hash(keep), retained_by_roi=keep.sum(axis=1).tolist(),
                    discarded_by_roi=(~keep).sum(axis=1).tolist())
    return dict(uses_shared_low_snr_mask=targeted, total_by_roi=[low_keep.shape[1]]*5,
                ols=describe(ols_keep), wls=describe(wls_keep), observed_low_snr=evidence)

def identity(chain, seed, spec, route, manifest, run_signature):
    return object_hash(dict(chain=chain, seed=seed, spec=spec, route=route, mode="real_proj",
                            observation=manifest, run_signature=run_signature, k=K))

def verify_route(row, chain, seed, spec, route, manifest, run_signature):
    assert (row["chain"], row["seed"], row["spec"], row["route"]) == (chain, seed, spec, route)
    assert row["spec_sha256"] == object_hash(spec)
    assert row["observation_sha256"] == manifest["observation_sha256"]
    assert row["noise_floor_sha256"] == manifest["noise_floor_sha256"]
    assert row["case_sha256"] == identity(chain, seed, spec, route, manifest, run_signature)
    assert row["spectral_mask"]["uses_shared_low_snr_mask"] == (route in ("mask", "both"))
    if route in ("mask", "both"):
        assert row["spectral_mask"]["ols"] == row["spectral_mask"]["wls"]
        assert row["fit"]["observed_weights"] == row["spectral_mask"]["observed_low_snr"]
    methods = row["fit"]["methods"]
    assert set(methods) == {"ols", "wls"}
    for fit in methods.values():
        assert len(fit["full_candidates"]) == (K if route in ("rerank", "both") else 1)
        assert len(fit["best"]["parameters"]) == 7

def fit_one(task):
    chain, seed, spec, route, path, manifest, signature = task
    if path.exists():
        row = read(path)
        verify_route(row, chain, seed, spec, route, manifest, signature)
        return path.name, False
    start = time.perf_counter()
    epoch_start = time.time()
    data_path = observation_path(chain, seed)
    if digest(data_path) != manifest["file_sha256"]:
        raise ValueError(f"Observation file changed: {data_path}")
    with np.load(data_path, allow_pickle=False) as data:
        observed, floor = data["observed"], data["floor"]
    if array_hash(observed) != manifest["observation_sha256"] or array_hash(floor) != manifest["noise_floor_sha256"]:
        raise ValueError(f"Observation array changed: {data_path}")
    sample, ref = observed
    ratio = (sample * ref.conj()).real / np.maximum(abs(ref), 1e-12 * abs(ref).max(axis=1, keepdims=True))**2
    masks = fit_mask_audit(route, ref, floor)
    with contextlib.redirect_stdout(io.StringIO()):
        if route == "orig":
            fit = solve(ratio, abs(ref) / floor[:, None], acquisition.mask, "real_proj",
                        calibrated_wavenumber=calibrated, scratch=RESULT)
            fit["methods"] = {m: dict(best=fit[key], full_candidates=[fit[key]],
                                     competitive_fringe_candidates=[])
                              for m, key in (("ols", "native"), ("wls", "wls"))}
        else:
            fit = fit_blind(ratio, ref, floor, acquisition.freq, calibrated, route)
    row = dict(chain=chain, seed=seed, spec=spec, route=route, spec_sha256=object_hash(spec),
               case_sha256=identity(chain, seed, spec, route, manifest, signature),
               observation_sha256=manifest["observation_sha256"], noise_floor_sha256=manifest["noise_floor_sha256"],
               spectral_mask=masks, fit=fit, wall_seconds=time.perf_counter()-start,
               pid=os.getpid(), started_epoch_s=epoch_start, finished_epoch_s=time.time())
    verify_route(row, chain, seed, spec, route, manifest, signature)
    write(path, row)
    return path.name, True

def run():
    started = time.perf_counter()
    epoch = time.time()
    changes = qualification()
    sources = {path.name: digest(path) for path in sorted(CODE.glob("*.py"))}
    signature = object_hash(dict(sources=sources, frozen_before=digest(RESULT / "frozen_before.json")))
    setup()
    manifests = {(chain, seed): prepare_observation(chain, seed, spec)
                 for chain, seed, spec in observation_cases()}
    tasks = [(*job, manifests[job[:2]], signature) for job in checkpoints()]
    # Start the expensive routes first, filling the final slots with shorter
    # original and mask fits to limit idle tail time.
    tasks.sort(key=lambda item: ROUTES.index(item[3]), reverse=True)
    fresh = []
    fit_start = time.perf_counter()
    with ProcessPoolExecutor(WORKERS, initializer=setup) as pool:
        pending = [pool.submit(fit_one, task) for task in tasks]
        for item in as_completed(pending):
            name, calculated = item.result()
            print(datetime.now(timezone.utc).isoformat(), name, "new" if calculated else "reused", flush=True)
            if calculated:
                fresh.append(name)
    elapsed = time.perf_counter() - started
    write(RESULT / "run.json", dict(
        run_signature=signature, source_fingerprints=sources, requested_workers=WORKERS,
        new_checkpoints=fresh, reused_checkpoints=len(tasks)-len(fresh),
        execution_wall_seconds=elapsed, fitting_pool_wall_seconds=time.perf_counter()-fit_start,
        execution_started_epoch_s=epoch, execution_finished_epoch_s=time.time(),
        historical_frozen_changes=changes, environment=environment()))
    print(f"Completed {len(tasks)} approved S0 fit pairs in {elapsed:.3f} s", flush=True)

def launch():
    qualification()
    args = [sys.executable, "-B", str(Path(__file__).resolve()), "run"]
    with (RESULT / "run.log").open("ab") as stream:
        worker = subprocess.Popen(args, cwd=ROOT, stdin=subprocess.DEVNULL,
                                  stdout=stream, stderr=subprocess.STDOUT,
                                  creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
    print(worker.pid, flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["launch"]:
        launch()
    elif sys.argv[1:] == ["run"]:
        run()
    else:
        raise SystemExit("Specify launch or run for the approved S0 matrix")

