"""Guarded Phase 1 execution, per-observation resume and independent scoring."""
from collections import defaultdict
from concurrent.futures import TimeoutError
import contextlib
import csv
import hashlib
import io
from itertools import groupby
import json
import multiprocessing as mp
from time import perf_counter

import numpy as np

from gate import environment, case, load_calibration, solve
from audit import CODE, OUT, read, write, digest
from inversion import ACCEPTANCE, ERROR_UNITS, LOWER, UPPER, fit_blind
from acquisition_phase1 import RegisteredAcquisition, LEVELS
from design import TIGHT, workload
from physics_chain import FIT_DE03_JSON, SCORE_DE03_JSON

REASONS = ("nonconvergence", "film_near_boundary", "seven_parameter_disagreement", "competing_fringe")

def setup():
    global acquisition, wave_cal
    acquisition = RegisteredAcquisition()
    wave_cal = load_calibration(acquisition.freq)["main"]

def inputs(row, center):
    stage, group, seed = (row[k] for k in ("stage", "group", "seed"))
    if stage == "S0":
        strategy = "simultaneous_power_monitor" if group.startswith("mc3") else "delayed"
        return case(stage, seed, strategy=strategy), None
    if stage == "S2":
        configured = {k: levels[1] if row["middle_interference"] else np.zeros_like(levels[1]).tolist()
                      for k, levels in LEVELS.items()}
        configured.update(C4a=TIGHT["C4a"], C4b=TIGHT["C4b"], C4c=LEVELS["C4c"][1])
        return case(stage, seed, strategy="delayed", zpd=row["zpd"]), configured
    configured = dict(center, **row["change"]) if group == "conditional_release" else row["values"]
    strategy = group if group in ("M1", "M2") else "delayed"
    return case(stage, seed, strategy=strategy), configured

def prior_calibration(seed, offset, group, sigma):
    # Calibration generation is isolated from inversion. Pair the measurement
    # error across the +/- systematic offsets and both prior selections.
    true_films = np.asarray(read(SCORE_DE03_JSON)["generated"], dtype=float)[3:7]
    rng = np.random.default_rng(np.random.SeedSequence([20261209, seed, 3]))
    calibrated = true_films + rng.normal(0., .15, size=4) + offset
    idx = np.array([1]) if group == "pss_only" else np.arange(4)
    return idx + 3, calibrated[idx], sigma

def make_blind_fits(rows, center):
    representative = rows[0]
    spec, configured = inputs(representative, center)
    started = perf_counter()
    if representative["stage"] == "S0":
        acquisition.generate(spec)
        observed = acquisition.observed_fft
        acquisition_audit = {}
    else:
        observed, acquisition_audit = acquisition.generate_registered(spec, configured)
    fp = hashlib.sha256(observed.tobytes()).hexdigest()
    sample, ref = observed
    sample_floor, ref_floor = acquisition.outside_floors[:, :, None]
    ratio = sample * ref.conj() / np.maximum(abs(ref), 1e-12 * abs(ref).max(axis=1, keepdims=True))**2
    sigma_spec = np.hypot(sample_floor, abs(ratio) * ref_floor) / np.maximum(abs(ref), 1e-30) / np.sqrt(2.)
    records = []
    for row in rows:
        mode, route = row["mode"], row["route"]
        fit_start = perf_counter()
        with contextlib.redirect_stdout(io.StringIO()):
            if route == "orig":
                result = solve(ratio.real, abs(ref) / ref_floor, acquisition.mask, mode,
                               calibrated_wavenumber=wave_cal, scratch=OUT)
                methods = {}
                for method, original in (("ols", "native"), ("wls", "wls")):
                    best = result[original]
                    methods[method] = dict(best=best, full_candidates=[best], competitive_fringe_candidates=[])
                result["methods"] = methods
                prior = None
            else:
                y = ratio if mode == "complex" else ratio.real
                if mode == "phase_corr_cal":
                    y = acquisition.estimate(observed, mode, "main")
                prior = prior_calibration(row["seed"], row["bias_nm"], row["group"], row["sigma_cal_nm"]) if mode == "map" else None
                result = fit_blind(y, ref, ref_floor[:, 0], acquisition.freq, wave_cal, route,
                                   complex_fit=mode == "complex", prior=prior,
                                   sigma_spec=sigma_spec if prior is not None else None)
        records.append(dict(case=row, observation_sha256=fp, fit=result, fit_seconds=perf_counter()-fit_start,
                            d_cal_nm=prior[1].tolist() if prior is not None else None))
    return dict(records=records, acquisition=acquisition_audit, wall_seconds=perf_counter()-started)

def checkpoint(task):
    key, rows, center, signature = task
    path = OUT / "checkpoints" / f"formal_{hashlib.sha256(key.encode()).hexdigest()[:20]}.json"
    if path.exists():
        record = read(path)
        if record["key"] != key or signature != record["signature"] or [
            entry["case"] for entry in record["records"]
        ] != rows:
            raise ValueError(f"Stale or invalid formal checkpoint {path}")
        return path
    result = make_blind_fits(rows, center)
    write(path, dict(result, key=key, signature=signature))
    return path

def make_tasks(rows, center, signature):
    def key(row):
        fields = {k: v for k, v in row.items() if k not in ("mode", "route", "bias_nm", "sigma_cal_nm")}
        if row["stage"] == "S3":
            fields.pop("group")
        return json.dumps(fields, sort_keys=True)
    for k, group in groupby(sorted(rows, key=key), key=key):
        yield k, list(group), center, signature

def score(paths, filename):
    hashes = {path.name: digest(path) for path in paths}
    write(OUT / filename, hashes)
    true = np.asarray(read(SCORE_DE03_JSON)["generated"], dtype=float)
    opt = np.asarray(read(FIT_DE03_JSON)["finite_scan_8x"]["full"]["parameters"], dtype=float)
    output, monitor = [], []
    for path in paths:
        if digest(path) != hashes[path.name]:
            raise ValueError(f"Sealed checkpoint changed: {path}")
        checkpoint_row = read(path)
        for row in checkpoint_row["records"]:
            methods = row["fit"]["methods"]
            p = {method: np.asarray(data["best"]["parameters"][:7]) for method, data in methods.items()}
            disagree = bool(np.any(abs(p["ols"] - p["wls"]) * ERROR_UNITS >= ACCEPTANCE))
            for method, data in methods.items():
                estimate = p[method]
                e_true, e_opt = ((estimate - ref) * ERROR_UNITS for ref in (true, opt))
                bounds = np.minimum(estimate[3:] - LOWER[3:], UPPER[3:] - estimate[3:])
                flags = dict(nonconvergence=not data["best"]["success"],
                             film_near_boundary=bool(np.any(bounds <= .05)),
                             seven_parameter_disagreement=disagree,
                             competing_fringe=bool(data["competitive_fringe_candidates"]))
                acc = bool(np.all(abs(e_true) < ACCEPTANCE))
                blind = not any(flags.values())
                result = dict(row["case"], method=method, theta_true=true.tolist(), theta_opt=opt.tolist(),
                              estimated=estimate.tolist(), error_vs_theta_true=e_true.tolist(),
                              error_vs_theta_opt=e_opt.tolist(), acc_strict=acc,
                              acc_strict_theta_opt=bool(np.all(abs(e_opt) < ACCEPTANCE)),
                              blind_strict_ok=blind, reasons=[k for k, active in flags.items() if active],
                              joint_strict=acc and blind, observation_sha256=row["observation_sha256"],
                              **flags)
                c4 = checkpoint_row["acquisition"].get("C4ab")
                if c4 is not None:
                    result.update({f"C4ab_{key}": value for key, value in c4.items()})
                if row["case"]["mode"] == "complex":
                    result["delta_opd_net_nm"] = data["best"]["parameters"][7]
                    result["injected_linear_net_opd_nm"] = checkpoint_row["acquisition"]["linear_net_nm"]
                    result["injected_net_with_ghost_projection_nm"] = checkpoint_row["acquisition"]["net_with_ghost_projection_nm"]
                output.append(result)
            mon = checkpoint_row["acquisition"].get("monitor")
            if mon:
                for index, (lo, hi) in enumerate(mon["bands_Hz"]):
                    monitor.append(dict(seed=row["case"]["seed"], monitor=row["case"]["group"],
                                        A1=row["case"]["values"]["A1"], f_low_Hz=lo, f_high_Hz=hi,
                                        gray_rms=mon["gray_residual_rms"][index],
                                        color_rms=mon["color_residual_rms"][index]))
    return output, monitor

def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        key = {k: row[k] for k in ("stage", "group", "mode", "route", "method", "values", "change",
                                   "zpd", "middle_interference", "bias_nm") if k in row}
        groups[json.dumps(key, sort_keys=True)].append(row)
    keys = {"joint_accuracy_pass_rate": "acc_strict", "blind_quality_pass_rate": "blind_strict_ok",
            "joint_accept_rate": "joint_strict", **{name: name for name in REASONS}}
    return [dict(json.loads(key), n=len(group),
                 **{name: sum(r[field] for r in group) / len(group) for name, field in keys.items()})
            for key, group in groups.items()]

def write_csv(name, rows):
    if not rows:
        return
    fields = list(dict.fromkeys(k for row in rows for k in row))
    path = OUT / name
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        writer.writerows({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                          for k, v in row.items()} for row in rows)
    temporary.replace(path)

def main():
    environment()
    gate = read(OUT / "benchmark.json")
    if not gate["gate_passed"] or gate["projected_seconds"] > 3600.:
        raise RuntimeError("The benchmark gate is closed")
    if not read(OUT / "zero.json")["passed"]:
        raise RuntimeError("Zero gate is closed")
    sources = {p.name: digest(p) for p in sorted(CODE.glob("*.py"))}
    for name, fingerprint in gate["source_fingerprints"].items():
        if sources.get(name) != fingerprint:
            raise RuntimeError(f"Benchmarked source changed: {name}")
    signature = hashlib.sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest()
    started = perf_counter()
    paths = []
    matrix = workload()
    center = None
    with mp.get_context("spawn").Pool(6, initializer=setup) as pool:
        def run(rows):
            tasks = list(make_tasks(rows, center, signature))
            pending = pool.imap_unordered(checkpoint, tasks, chunksize=1)
            for _ in tasks:
                remaining = 3600. - (perf_counter() - started)
                if remaining <= 0:
                    raise TimeoutError("Formal deadline reached")
                paths.append(pending.next(timeout=remaining))
        centers = [r for r in matrix if r["group"] == "center"]
        run(centers)
        center_scores, _ = score(paths, "phase1_centers_blind_seal.json")
        by_workpoint = defaultdict(list)
        for row in center_scores:
            by_workpoint[(row["values"]["C5"], row["values"]["C2a"])].append(row)
        for row in centers:
            vals = row["values"]
            selected = by_workpoint[(vals["C5"], vals["C2a"])]
            if len(selected) == 10 and all(r["joint_strict"] for r in selected):
                center = vals
                break
        run([r for r in matrix if r["group"] != "center" and (
            center is not None or not r.get("requires_passing_center")
        )])
    rows, monitor = score(paths, "phase1_blind_seal.json")
    write_csv("phase1_all_cases.csv", rows)
    write_csv("phase1_monitor_residuals.csv", monitor)
    write(OUT / "phase1_summary.json", {
        "wall_seconds": perf_counter()-started, "passing_center": center,
        "release_evaluation_performed": center is not None,
        "groups": summarize(rows), "acceptance": ACCEPTANCE.tolist(),
        "reasons": REASONS, "primary_reference": "theta_true",
    })

if __name__ == "__main__":
    main()

