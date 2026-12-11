"""Measure the cost of the preregistered matrix with six actual processes."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from math import ceil
from multiprocessing import get_context
from statistics import median
from time import perf_counter

import numpy as np

from audit import OUT, read, write, digest, CODE
from design import workload, cost_class, SIGMA_CAL_NM
from gate import setup, environment, case, fit_observation

ROUTES = ("orig", "mask", "rerank", "both", "complex", "map")
LIMIT_SECONDS = 3600.

def setup_wave(sync):
    setup()
    sync.wait(timeout=120.)

def assay(task):
    label, wave = task
    seed = 9 if wave == "single" else 8
    strategy = "simultaneous_power_monitor" if label in ("both", "mask", "map") else "delayed"
    spec = case("qualification_benchmark", seed, tier=1, strategy=strategy)
    mode, prior = "real_proj", None
    if label == "complex":
        spec = case("qualification_benchmark", seed, tier=1, zpd=5.)
        mode = "complex"
    if label == "map":
        # Bench-only independently specified calibration witness. No source
        # truth is read or supplied to the objective in this timing trial.
        mode = "map"
        prior = (np.arange(3, 7), np.array([30., 10.5, 40., 40.]), SIGMA_CAL_NM)
    route = "both" if label in ("complex", "map") else label
    row = fit_observation(spec, route, mode=mode, prior=prior)
    path = OUT / "checkpoints" / f"benchmark_{wave}_{label}.json"
    write(path, row)
    print(f"{wave} {label}: {row['wall_seconds']:.3f} s; PID {row['pid']}", flush=True)
    return path

def benchmark():
    if not read(OUT / "zero.json")["passed"]:
        raise RuntimeError("Zero failed; benchmark was not authorized")
    started = perf_counter()
    setup_start = perf_counter()
    setup()
    init_s = perf_counter() - setup_start
    serial = assay(("both", "single"))
    wave_start = perf_counter()
    context = get_context("spawn")
    with ProcessPoolExecutor(6, mp_context=context, initializer=setup_wave,
                             initargs=(context.Barrier(6),)) as pool:
        wave = list(pool.map(assay, ((label, "parallel") for label in ROUTES)))
    wave_s = perf_counter() - wave_start
    measured = dict(zip(ROUTES, map(read, wave), strict=True))
    if len({m["pid"] for m in measured.values()}) != 6:
        raise RuntimeError("No actual six-process wave")
    matrix = workload()
    counts = Counter(cost_class(row) for row in matrix)
    unconditional = Counter(cost_class(row) for row in matrix if not row.get("requires_passing_center"))
    groups = defaultdict(Counter)
    for row in matrix:
        groups[row["stage"]][cost_class(row)] += 1
    times = {label: row["wall_seconds"] for label, row in measured.items()}
    startup_and_tail = max(0., wave_s - max(times.values()))
    occupancy = sum(times.values()) / (6 * wave_s)
    work_s = {label: count * times[label] for label, count in counts.items()}
    ideal_balanced = sum(work_s.values()) / 6 + startup_and_tail
    # Simulate a reusable six-slot executor with longest jobs scheduled first.
    # Also report a homogeneous-wave estimate to expose scheduling sensitivity.
    worker = [0.] * 6
    for cost in sorted((times[cost_class(row)] for row in matrix), reverse=True):
        i = min(range(6), key=worker.__getitem__)
        worker[i] += cost
    plan_s = max(worker) + startup_and_tail
    grouped_s = sum(ceil(n / 6) * times[key] for key, n in counts.items()) + startup_and_tail
    lower_s = sum(times[key] * n for key, n in unconditional.items()) / 6 + startup_and_tail
    passed = plan_s <= LIMIT_SECONDS
    top = max(work_s, key=work_s.get)
    report = {
        "gate_passed": passed, "limit_seconds": LIMIT_SECONDS,
        "projected_seconds": plan_s, "balanced_lower_bound_same_cost_samples_seconds": ideal_balanced,
        "without_conditional_release_same_cost_samples_seconds": lower_s,
        "if_scheduled_by_homogeneous_route_seconds": grouped_s,
        "single_setup_seconds": init_s, "single_wall_seconds": read(serial)["wall_seconds"],
        "parallel_wave_wall_seconds": wave_s, "parallel_worker_occupancy": occupancy,
        "parallel_case_seconds": times, "parallel_startup_and_tail_seconds": startup_and_tail,
        "benchmark_wall_seconds": perf_counter() - started, "matrix_fit_pairs": len(matrix),
        "matrix_by_route": dict(counts), "matrix_by_stage": dict(groups), "matrix": matrix,
        "estimated_worker_seconds_by_cost": work_s, "dominant_cost_class": top,
        "checkpoints": {p.name: digest(p) for p in [serial, *wave]},
        "source_fingerprints": {p.name: digest(p) for p in sorted(CODE.glob("*.py"))},
        "environment": environment(),
        "limitations": [
            "One mixed wave samples execution on this host once; concurrent contention and solver iteration counts vary with observations.",
            "Generation and fit timing measured together; formal paired acquisition caching may avoid repeated generation.",
            "MAP witness measures cost only. The calibration witness is independently specified for the benchmark.",
            "Complex candidate search uses the real projection at reduced resolution and joint complex native refinement.",
        ],
        "optional_reductions_requiring_approval": [
            "Preserve five paired seeds and first run S0 only; stage S1 center, S2 and S3 separately based on remaining budget.",
            "For S1 and S3 compare K=2 with K=4 against identical observations in a new benchmark before reducing candidate count.",
            "Retain all S2 signs and noise pairings, but qualify the two legacy estimators in a separate budget if needed.",
        ],
    }
    write(OUT / "benchmark.json", report)
    print({k: v for k, v in report.items() if k not in ("matrix", "checkpoints", "source_fingerprints")}, flush=True)
    if not passed:
        print("Gate closed: no formal S0-S3 runs authorized.", flush=True)

