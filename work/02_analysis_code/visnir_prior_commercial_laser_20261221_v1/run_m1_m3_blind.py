"""Strict anti-leakage blind acquisition, inversion, and post-seal scoring for M1 and M3."""
from __future__ import annotations

import argparse
import io
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from scipy.stats import qmc

from common_unified import (
    OUT_DIR,
    V4_OUT,
    atomic_bytes,
    atomic_json,
    file_sha256,
    read_json,
    score_single_estimate,
    simulate_acquisition_unified,
    snapshot_frozen_inputs,
    solve_blind_unified,
    summarize_scored_rows,
    write_csv,
)

# Reproducible seeds (matched to frozen upstream studies for direct comparability)
TRUTH_SEED_4L = 2026121601
PRIOR_Z_SEED_4L = 2026121602
NOISE_SEED_4L = 2026121603
LIMITS_4L = np.array([[13.0, 4.0, 21.0, 18.0], [88.0, 21.0, 75.0, 78.0]], dtype=float)

BARC_TRUTH_SEED = 2026121604
BARC_PRIOR_Z_SEED = 2026121605

M1_4L_CONFIGS = (
    "Opt250_0p05nm",
    "VisNIR_400_900_0p20nm",
    "VisNIR_400_900_0p05nm",
    "PureNIR_700_1650_0p50nm",
    "PureNIR_700_1650_0p05nm",
)
M1_5L_CONFIGS = (
    "BARC_Opt250_0p05nm",
    "BARC_VisNIR_400_900_0p20nm",
)
M3_CONFIGS = (
    "C1_K10",
    "C1_K8",
    "C2_K10_zoned",
    "C2_K8_zoned",
    "C2_K10_0p05nm",
    "C2_K8_0p05nm",
)

BLIND_DIR = OUT_DIR / "blind_m1_m3"


def generate_4l_samples() -> list[dict]:
    """24 wide cross-regime LHS blind samples (PMMA 13-88, PSS 4-21, SOC 21-75, TiO2 18-78 nm)."""
    u = qmc.LatinHypercube(8, seed=TRUTH_SEED_4L).random(24)
    films = qmc.scale(u[:, :4], LIMITS_4L[0], LIMITS_4L[1])
    samples = []
    for i in range(24):
        th = np.r_[100.0, -0.015 + 0.03 * u[i, 4:6], films[i], -6.0 + 12.0 * u[i, 6]]
        dT = float(-0.5 + u[i, 7])
        rng_z = np.random.default_rng(np.random.SeedSequence([PRIOR_Z_SEED_4L, i + 1]))
        z_unit = rng_z.normal(0.0, 1.0, 4)
        samples.append(
            {
                "sample_id": i,
                "theta": th.tolist(),
                "delta_T_K": dT,
                "noise_seed": NOISE_SEED_4L + i + 1,
                "prior_z_unit": z_unit.tolist(),
            }
        )
    return samples


def generate_5l_barc_samples() -> list[dict]:
    """10 frozen mid_100um blind samples + BARC uniform [40, 60] nm."""
    v4_cases = [r for r in read_json(V4_OUT / "blind_truth_table.json")["cases"] if r["regime_band"] == "mid_100um"]
    assert [r["case_id"] for r in v4_cases] == list(range(10, 20))
    samples = []
    for row in v4_cases:
        cid = int(row["case_id"])
        rng_b = np.random.default_rng(np.random.SeedSequence([BARC_TRUTH_SEED, cid]))
        barc_nm = float(rng_b.uniform(40.0, 60.0))
        th4 = np.asarray(row["theta_true"], dtype=float)
        th5 = np.insert(th4, 4, barc_nm)
        # Paired unit Gaussian direction for all 5 layers (preserve v4 standardized direction on 4 layers + fresh BARC z)
        z4 = (np.asarray(row["prior_unbiased_nm"], dtype=float) - th4[3:7]) / 0.5
        rng_zb = np.random.default_rng(np.random.SeedSequence([BARC_PRIOR_Z_SEED, cid]))
        z_barc = float(rng_zb.normal(0.0, 1.0))
        z5 = np.insert(z4, 1, z_barc)
        samples.append(
            {
                "sample_id": cid,
                "theta": th5.tolist(),
                "delta_T_K": float(row["delta_T_K"]),
                "noise_seed": 1000 + cid,
                "prior_z_unit": z5.tolist(),
            }
        )
    return samples


def build_plan_and_truth() -> tuple[dict, dict, dict]:
    designs = read_json(OUT_DIR / "m1_m3_designs.json")["designs"]
    samples_4l = generate_4l_samples()
    samples_5l = generate_5l_barc_samples()

    plan, truth, priors = {}, {}, {}

    def add_group(module: str, configs: tuple[str, ...], samples: list[dict], stack: str, prior_sigmas: dict[str, float]):
        for cname in configs:
            d = designs[cname]
            for s in samples:
                sid = int(s["sample_id"])
                key = f"{module}__{cname}__{sid:02d}"
                th = np.asarray(s["theta"], dtype=float)
                z = np.asarray(s["prior_z_unit"], dtype=float)
                plan[key] = {
                    "module": module,
                    "config": cname,
                    "stack": stack,
                    "material": d["material"],
                    "sample_id": sid,
                    "noise_seed": int(s["noise_seed"]),
                    "wave_nm": d["wavelengths_nm"],
                    "linewidth_fwhm_nm": d["linewidth_fwhm_nm"],
                    "prior_sigmas": prior_sigmas,
                }
                truth[key] = {
                    "theta": s["theta"],
                    "delta_T_K": s["delta_T_K"],
                    "prior_z_unit": s["prior_z_unit"],
                }
                priors[key] = {
                    rname: (th[3:-1] + sig * z).tolist() for rname, sig in prior_sigmas.items()
                }

    add_group("M1", M1_4L_CONFIGS, samples_4l, "four", {"A11": 0.5})
    add_group("M1_BARC", M1_5L_CONFIGS, samples_5l, "five", {"A11": 0.5})
    add_group("M3", M3_CONFIGS, samples_4l, "four", {"P2p0": 2.0, "A11": 0.5})
    return plan, truth, priors


def obs_path(key: str) -> Path:
    return BLIND_DIR / "observe" / f"{key}.npz"


def fit_path(key: str) -> Path:
    return BLIND_DIR / "fit" / f"{key}.json"


def _write_npz_atomic(path: Path, **arrays) -> None:
    buf = io.BytesIO()
    np.savez_compressed(buf, **arrays)
    atomic_bytes(path, buf.getvalue())


def _worker_observe(args: tuple) -> tuple[str, dict]:
    key, spec, tr = args
    p = obs_path(key)
    try:
        t0 = time.perf_counter()
        acq = simulate_acquisition_unified(
            np.asarray(spec["wave_nm"], float),
            np.asarray(tr["theta"], float),
            stack=spec["stack"],
            material=spec["material"],
            broad=True,
            linewidth_fwhm_nm=np.asarray(spec["linewidth_fwhm_nm"], float),
            seed=int(spec["noise_seed"]),
            delta_T_K=float(tr["delta_T_K"]),
            zero_noise=False,
            include_rf_top=True,
            grid_refine=1,
        )
        _write_npz_atomic(
            p,
            wave_nm=acq["wave_nm"],
            r_hat=acq["r_hat"],
            sigma_r=acq["sigma_r"],
            saturation_count=np.int64(acq["saturation_count"]),
            rf_ohm=acq["circuit"]["rf_ohm"],
            sigma_tia_e=acq["circuit"]["sigma_tia_e"],
            opd_nom_nm=acq["opd_nom_nm"],
            opd_true_nm=acq["opd_true_nm"],
        )
        return key, {
            "sha256": file_sha256(p),
            "saturation_count": int(acq["saturation_count"]),
            "seconds": time.perf_counter() - t0,
        }
    except Exception:
        return key, {"failure": traceback.format_exc()}


def _worker_solve(args: tuple) -> tuple[str, dict]:
    key, spec, obs_rec, prior_dict = args
    op = obs_path(key)
    fp = fit_path(key)
    out = {"observation_sha256": obs_rec["sha256"]}
    try:
        if file_sha256(op) != obs_rec["sha256"]:
            raise ValueError(f"Observation SHA mismatch on {key}")
        with np.load(op, allow_pickle=False) as z:
            wave = z["wave_nm"]
            r_hat = z["r_hat"]
            sigma_r = z["sigma_r"]
        prior_specs = {
            rname: (np.asarray(prior_dict[rname], float), float(sig))
            for rname, sig in spec["prior_sigmas"].items()
        }
        sol = solve_blind_unified(
            wave,
            r_hat,
            sigma_r,
            stack=spec["stack"],
            material=spec["material"],
            linewidth_fwhm_nm=np.asarray(spec["linewidth_fwhm_nm"], float),
            prior_specs=prior_specs,
            gh_order=20,
            run_exact_gh_polish=True,
        )
        out["fit"] = sol
    except Exception:
        out["failure"] = traceback.format_exc()
    atomic_json(fp, out)
    return key, {"sha256": file_sha256(fp), "ok": "fit" in out, "seconds": out.get("fit", {}).get("seconds", 0.0)}


def run_observe(workers: int) -> None:
    BLIND_DIR.mkdir(parents=True, exist_ok=True)
    plan_p = BLIND_DIR / "plan.json"
    truth_p = BLIND_DIR / "truth.json"
    prior_p = BLIND_DIR / "priors.json"
    seal_p = BLIND_DIR / "observation_seal.json"

    if plan_p.exists() and truth_p.exists() and prior_p.exists():
        plan = read_json(plan_p)
        truth = read_json(truth_p)
        priors = read_json(prior_p)
    else:
        plan, truth, priors = build_plan_and_truth()
        atomic_json(plan_p, plan)
        atomic_json(truth_p, truth)
        atomic_json(prior_p, priors)

    records = read_json(seal_p)["records"] if seal_p.exists() else {}
    jobs = []
    for key, spec in sorted(plan.items()):
        p = obs_path(key)
        if key in records and "sha256" in records[key] and p.exists() and file_sha256(p) == records[key]["sha256"]:
            continue
        jobs.append((key, spec, truth[key]))

    t0 = time.perf_counter()
    print(f"[observe] total={len(plan)}, remaining={len(jobs)}, workers={workers}", flush=True)
    if jobs:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(_worker_observe, j) for j in jobs]
            for i, f in enumerate(as_completed(futs), 1):
                k, rec = f.result()
                records[k] = rec
                if "failure" in rec:
                    print(f"  [ERROR] {k}: {rec['failure'][:200]}", flush=True)
                if i % 20 == 0 or i == len(jobs):
                    print(f"  [observe] {i}/{len(jobs)} ({time.perf_counter()-t0:.1f}s) latest={k}", flush=True)
    atomic_json(
        seal_p,
        {
            "records": dict(sorted(records.items())),
            "plan_sha256": file_sha256(plan_p),
            "truth_sha256": file_sha256(truth_p),
            "priors_sha256": file_sha256(prior_p),
            "count": len(records),
        },
    )
    failures = [k for k, v in records.items() if "failure" in v]
    max_sat = max((v.get("saturation_count", 0) for v in records.values() if "failure" not in v), default=0)
    print(f"[observe] sealed {len(records)} observations in {time.perf_counter()-t0:.1f}s; failures={len(failures)}, max_sat={max_sat}", flush=True)
    if failures:
        raise RuntimeError(f"Observation failures: {failures[:5]}")


def run_solve(workers: int) -> None:
    plan_p = BLIND_DIR / "plan.json"
    prior_p = BLIND_DIR / "priors.json"
    obs_seal_p = BLIND_DIR / "observation_seal.json"
    fit_seal_p = BLIND_DIR / "fit_seal.json"

    obs_seal = read_json(obs_seal_p)
    if file_sha256(plan_p) != obs_seal["plan_sha256"] or file_sha256(prior_p) != obs_seal["priors_sha256"]:
        raise RuntimeError("Plan or priors altered after observation seal")

    plan = read_json(plan_p)
    priors = read_json(prior_p)
    obs_records = obs_seal["records"]

    fit_records = {}
    jobs = []
    for key, spec in sorted(plan.items()):
        orec = obs_records[key]
        fp = fit_path(key)
        if fp.exists():
            old = read_json(fp)
            if old.get("observation_sha256") == orec["sha256"] and "fit" in old:
                fit_records[key] = {"sha256": file_sha256(fp), "ok": True, "seconds": old["fit"].get("seconds", 0.0)}
                continue
        jobs.append((key, spec, orec, priors[key]))

    t0 = time.perf_counter()
    print(f"[solve] total={len(plan)}, already_done={len(fit_records)}, remaining={len(jobs)}, workers={workers}", flush=True)
    if jobs:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(_worker_solve, j) for j in jobs]
            for i, f in enumerate(as_completed(futs), 1):
                k, rec = f.result()
                fit_records[k] = rec
                if not rec["ok"]:
                    print(f"  [ERROR] fit failed: {k}", flush=True)
                if i % 16 == 0 or i == len(jobs):
                    print(f"  [solve] {i}/{len(jobs)} ({time.perf_counter()-t0:.1f}s) latest={k}", flush=True)

    atomic_json(
        fit_seal_p,
        {
            "records": dict(sorted(fit_records.items())),
            "observation_seal_sha256": file_sha256(obs_seal_p),
            "count": len(fit_records),
        },
    )
    bad = [k for k, v in fit_records.items() if not v["ok"]]
    print(f"[solve] sealed {len(fit_records)} fits in {time.perf_counter()-t0:.1f}s; failures={len(bad)}", flush=True)
    if bad:
        raise RuntimeError(f"Solve failures: {bad[:5]}")


def run_score() -> None:
    plan_p = BLIND_DIR / "plan.json"
    truth_p = BLIND_DIR / "truth.json"
    prior_p = BLIND_DIR / "priors.json"
    obs_seal_p = BLIND_DIR / "observation_seal.json"
    fit_seal_p = BLIND_DIR / "fit_seal.json"

    fit_seal = read_json(fit_seal_p)
    if file_sha256(obs_seal_p) != fit_seal["observation_seal_sha256"]:
        raise RuntimeError("Observation seal altered before scoring")
    obs_seal = read_json(obs_seal_p)
    if (
        file_sha256(plan_p) != obs_seal["plan_sha256"]
        or file_sha256(truth_p) != obs_seal["truth_sha256"]
        or file_sha256(prior_p) != obs_seal["priors_sha256"]
    ):
        raise RuntimeError("Plan/truth/priors altered before scoring")

    plan = read_json(plan_p)
    truth = read_json(truth_p)
    rows_4l, rows_5l = [], []

    for key, spec in sorted(plan.items()):
        fp = fit_path(key)
        if file_sha256(fp) != fit_seal["records"][key]["sha256"]:
            raise RuntimeError(f"Fit seal altered on {key}")
        fit_obj = read_json(fp)["fit"]
        tr = truth[key]
        orec = obs_seal["records"][key]
        sat = int(orec.get("saturation_count", 0))
        regimes = ["A01", *spec["prior_sigmas"].keys()]
        for reg in regimes:
            res = fit_obj["regimes"][reg]
            sc = score_single_estimate(
                np.asarray(res["parameters"], float),
                np.asarray(tr["theta"], float),
                stack=spec["stack"],
                solver_success=bool(res["success"]),
                used_fallback=bool(res.get("used_fallback", False)),
                saturation_count=sat,
                objective_val=float(res.get("chi2", np.nan)),
            )
            row = {
                "case_key": key,
                "module": spec["module"],
                "config": spec["config"],
                "stack": spec["stack"],
                "material": spec["material"],
                "regime": reg,
                "sample_id": spec["sample_id"],
                "delta_T_K": tr["delta_T_K"],
                "fit_seconds": fit_obj["seconds"],
                **sc,
            }
            if spec["stack"] == "four":
                rows_4l.append(row)
            else:
                rows_5l.append(row)

    sum_4l = summarize_scored_rows(rows_4l, ("module", "config", "regime"), stack="four")
    sum_5l = summarize_scored_rows(rows_5l, ("module", "config", "regime"), stack="five")

    # Sort summaries in logical presentation order
    order_map = {
        c: i
        for i, c in enumerate(
            (*M1_4L_CONFIGS, *M1_5L_CONFIGS, *M3_CONFIGS)
        )
    }
    reg_order = {"A01": 0, "P2p0": 1, "A11": 2}
    sum_4l.sort(key=lambda r: (r["module"], order_map.get(r["config"], 99), reg_order.get(r["regime"], 99)))
    sum_5l.sort(key=lambda r: (r["module"], order_map.get(r["config"], 99), reg_order.get(r["regime"], 99)))

    write_csv(OUT_DIR / "m1_m3_4layer_cases.csv", rows_4l)
    write_csv(OUT_DIR / "m1_barc_5layer_cases.csv", rows_5l)
    write_csv(OUT_DIR / "m1_m3_4layer_summary.csv", sum_4l)
    write_csv(OUT_DIR / "m1_barc_5layer_summary.csv", sum_5l)
    atomic_json(OUT_DIR / "m1_m3_summary.json", {"four_layer": sum_4l, "five_layer_barc": sum_5l})

    print("\n=== M1 & M3 4-LAYER SUMMARY ===", flush=True)
    for r in sum_4l:
        print(
            f"  {r['module']:3s} | {r['config']:24s} | {r['regime']:4s} | "
            f"v4_geom={r['v4_geom_k']:2d}/{r['n']} ({r['v4_geom_rate']*100:5.1f}%) | "
            f"nobhit={r['no_bound_hit_k']:2d}/{r['n']} | "
            f"v4_nobhit={r['v4_geom_nobhit_k']:2d}/{r['n']} ({r['v4_geom_nobhit_rate']*100:5.1f}%) | "
            f"skip={r['fringe_skip_k']:2d} | "
            f"|dL0| med/q95={r['gap_nm_median']:5.3f}/{r['gap_nm_q95']:5.3f} | "
            f"maxF med/q95={r['max_film_nm_median']:5.2f}/{r['max_film_nm_q95']:5.2f} | "
            f"<1/<2/<5={r['all_film_lt_1p0nm_k']:2d}/{r['all_film_lt_2p0nm_k']:2d}/{r['all_film_lt_5p0nm_k']:2d}",
            flush=True,
        )
    print("\n=== M1 BARC 5-LAYER SUMMARY ===", flush=True)
    for r in sum_5l:
        print(
            f"  {r['module']:7s} | {r['config']:26s} | {r['regime']:4s} | "
            f"v4_geom={r['v4_geom_k']:2d}/{r['n']} ({r['v4_geom_rate']*100:5.1f}%) | "
            f"nobhit={r['no_bound_hit_k']:2d}/{r['n']} | "
            f"v4_nobhit={r['v4_geom_nobhit_k']:2d}/{r['n']} ({r['v4_geom_nobhit_rate']*100:5.1f}%) | "
            f"skip={r['fringe_skip_k']:2d} | "
            f"|dL0| med/q95={r['gap_nm_median']:5.3f}/{r['gap_nm_q95']:5.3f} | "
            f"maxF med/q95={r['max_film_nm_median']:5.2f}/{r['max_film_nm_q95']:5.2f} | "
            f"<1/<2/<5={r['all_film_lt_1p0nm_k']:2d}/{r['all_film_lt_2p0nm_k']:2d}/{r['all_film_lt_5p0nm_k']:2d}",
            flush=True,
        )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["observe", "solve", "score", "all"])
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    snapshot_frozen_inputs(OUT_DIR / "frozen_input_hashes.json", phase="before")
    if args.action in ("observe", "all"):
        run_observe(args.workers)
    if args.action in ("solve", "all"):
        run_solve(args.workers)
    if args.action in ("score", "all"):
        run_score()


if __name__ == "__main__":
    main()
