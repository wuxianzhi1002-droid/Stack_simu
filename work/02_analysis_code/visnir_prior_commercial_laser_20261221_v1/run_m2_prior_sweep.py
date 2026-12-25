"""Module M2: Paired Film-Thickness Prior Width Sweep (sigma_prior in {0.5, 1.0, 2.0, 3.0, 5.0, inf} nm)
on sealed M1 observations for 4-layer PMMA (Opt250 & Vis-NIR) and 5-layer BARC (Opt250 & Vis-NIR)."""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np

from common_unified import (
    OUT_DIR,
    atomic_json,
    file_sha256,
    read_json,
    score_single_estimate,
    snapshot_frozen_inputs,
    solve_map_with_prior,
    summarize_scored_rows,
    write_csv,
)
from run_m1_m3_blind import BLIND_DIR, fit_path, obs_path

PRIOR_SIGMAS = (0.5, 1.0, 2.0, 3.0, 5.0)
M2_OBJECTS = (
    ("M1", "Opt250_0p05nm", "four"),
    ("M1", "VisNIR_400_900_0p20nm", "four"),
    ("M1_BARC", "BARC_Opt250_0p05nm", "five"),
    ("M1_BARC", "BARC_VisNIR_400_900_0p20nm", "five"),
)
M2_DIR = OUT_DIR / "m2_prior_sweep"


def _m2_ckpt(key: str, sigma_tag: str) -> Path:
    return M2_DIR / "fits" / f"{key}__sig_{sigma_tag}.json"


def _worker_m2_map(args: tuple) -> tuple[str, str, dict]:
    key, spec, obs_sha, wls_sorted_native, best_a00_native, prior_center, sigma_val, sigma_tag = args
    op = obs_path(key)
    if file_sha256(op) != obs_sha:
        raise ValueError(f"Observation SHA mismatch in M2: {key}")
    with np.load(op, allow_pickle=False) as z:
        wave = z["wave_nm"]
        r_hat = z["r_hat"]
        sigma_r = z["sigma_r"]
    res = solve_map_with_prior(
        wave,
        r_hat,
        sigma_r,
        wls_sorted_native,
        best_a00_native,
        np.asarray(prior_center, float),
        float(sigma_val),
        stack=spec["stack"],
        material=spec["material"],
        linewidth_fwhm_nm=np.asarray(spec["linewidth_fwhm_nm"], float),
        gh_order=20,
        use_gh_exact=True,
    )
    payload = {
        "case_key": key,
        "sigma_prior_nm": float(sigma_val),
        "observation_sha256": obs_sha,
        "result": res,
    }
    atomic_json(_m2_ckpt(key, sigma_tag), payload)
    return key, sigma_tag, res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    t0 = time.perf_counter()
    snapshot_frozen_inputs(OUT_DIR / "frozen_input_hashes.json", phase="before")
    M2_DIR.mkdir(parents=True, exist_ok=True)

    # Verify M1 seals before reading
    obs_seal = read_json(BLIND_DIR / "observation_seal.json")
    fit_seal = read_json(BLIND_DIR / "fit_seal.json")
    plan = read_json(BLIND_DIR / "plan.json")
    truth = read_json(BLIND_DIR / "truth.json")
    assert file_sha256(BLIND_DIR / "observation_seal.json") == fit_seal["observation_seal_sha256"]
    assert file_sha256(BLIND_DIR / "truth.json") == obs_seal["truth_sha256"]

    # Build paired prior centers for all M2 targets using exact same standardized z_unit per sample
    m2_prior_centers = {}
    target_keys = []
    for mod, cfg, st in M2_OBJECTS:
        keys = sorted(k for k, sp in plan.items() if sp["module"] == mod and sp["config"] == cfg)
        assert len(keys) > 0, f"No M1 cases found for {mod}/{cfg}"
        for k in keys:
            target_keys.append(k)
            th = np.asarray(truth[k]["theta"], float)
            z = np.asarray(truth[k]["prior_z_unit"], float)
            m2_prior_centers[k] = {f"{s:.1f}": (th[3:-1] + s * z).tolist() for s in PRIOR_SIGMAS}

    atomic_json(M2_DIR / "m2_paired_prior_centers.json", m2_prior_centers)

    # Dispatch MAP solves (sigma=0.5 is also verified bit-for-bit against M1 A11)
    jobs = []
    cached = {}
    for k in target_keys:
        spec = plan[k]
        obs_sha = obs_seal["records"][k]["sha256"]
        m1_fit = read_json(fit_path(k))["fit"]
        wls_sorted_native = m1_fit["wls_sorted_native"]
        best_a00_native = m1_fit["A00"]["parameters"]
        for s in PRIOR_SIGMAS:
            stag = f"{s:.1f}"
            cp = _m2_ckpt(k, stag)
            if cp.exists():
                old = read_json(cp)
                if old.get("observation_sha256") == obs_sha:
                    cached[(k, stag)] = old["result"]
                    continue
            jobs.append((k, spec, obs_sha, wls_sorted_native, best_a00_native, m2_prior_centers[k][stag], s, stag))

    print(f"[M2] targets={len(target_keys)} cases x {len(PRIOR_SIGMAS)} sigmas; cached={len(cached)}, remaining={len(jobs)}", flush=True)
    if jobs:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(_worker_m2_map, j) for j in jobs]
            for i, f in enumerate(as_completed(futs), 1):
                k, stag, res = f.result()
                cached[(k, stag)] = res
                if i % 30 == 0 or i == len(jobs):
                    print(f"  [M2] {i}/{len(jobs)} ({time.perf_counter()-t0:.1f}s) latest={k} sig={stag}", flush=True)

    # Cross-check sigma=0.5 nm bit-for-bit against M1 A11
    max_a11_diff = 0.0
    for k in target_keys:
        m1_a11 = np.asarray(read_json(fit_path(k))["fit"]["regimes"]["A11"]["parameters"], float)
        m2_05 = np.asarray(cached[(k, "0.5")]["parameters"], float)
        max_a11_diff = max(max_a11_diff, float(np.max(np.abs(m1_a11 - m2_05))))
    print(f"[M2] Cross-check M2(sigma=0.5) vs M1(A11) max param diff = {max_a11_diff:.3e}", flush=True)
    assert max_a11_diff < 1e-12, f"M2(0.5) diverged from M1(A11): {max_a11_diff}"

    # Score all sigmas + inf (M1 A01)
    rows_4l, rows_5l = [], []
    for k in target_keys:
        spec = plan[k]
        tr = truth[k]
        sat = int(obs_seal["records"][k].get("saturation_count", 0))
        m1_a01 = read_json(fit_path(k))["fit"]["regimes"]["A01"]
        entries = [(f"{s:.1f}", s, cached[(k, f"{s:.1f}")]) for s in PRIOR_SIGMAS]
        entries.append(("inf", float("inf"), m1_a01))
        for stag, sval, res in entries:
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
                "case_key": k,
                "module": spec["module"],
                "config": spec["config"],
                "stack": spec["stack"],
                "sample_id": spec["sample_id"],
                "sigma_prior_label": stag,
                "sigma_prior_nm": sval if np.isfinite(sval) else 9999.0,
                **sc,
            }
            if spec["stack"] == "four":
                rows_4l.append(row)
            else:
                rows_5l.append(row)

    sum_4l = summarize_scored_rows(rows_4l, ("config", "sigma_prior_label"), stack="four")
    sum_5l = summarize_scored_rows(rows_5l, ("config", "sigma_prior_label"), stack="five")

    sig_ord = {f"{s:.1f}": i for i, s in enumerate(PRIOR_SIGMAS)} | {"inf": len(PRIOR_SIGMAS)}
    cfg_ord = {cfg: i for i, (_, cfg, _) in enumerate(M2_OBJECTS)}
    sum_4l.sort(key=lambda r: (cfg_ord[r["config"]], sig_ord[r["sigma_prior_label"]]))
    sum_5l.sort(key=lambda r: (cfg_ord[r["config"]], sig_ord[r["sigma_prior_label"]]))

    write_csv(OUT_DIR / "m2_prior_sweep_4layer_cases.csv", rows_4l)
    write_csv(OUT_DIR / "m2_prior_sweep_5layer_cases.csv", rows_5l)
    write_csv(OUT_DIR / "m2_prior_sweep_4layer_summary.csv", sum_4l)
    write_csv(OUT_DIR / "m2_prior_sweep_5layer_summary.csv", sum_5l)
    atomic_json(
        OUT_DIR / "m2_prior_sweep_summary.json",
        {
            "max_diff_m2_0p5_vs_m1_a11": max_a11_diff,
            "four_layer": sum_4l,
            "five_layer_barc": sum_5l,
            "elapsed_s": time.perf_counter() - t0,
        },
    )

    print("\n=== M2 PRIOR WIDTH SWEEP SUMMARY ===", flush=True)
    for grp_name, rows in (("4-LAYER PMMA", sum_4l), ("5-LAYER BARC", sum_5l)):
        print(f"--- {grp_name} ---", flush=True)
        for r in rows:
            print(
                f"  {r['config']:26s} | sig={r['sigma_prior_label']:>4s} nm | "
                f"v4_geom={r['v4_geom_k']:2d}/{r['n']} ({r['v4_geom_rate']*100:5.1f}%) | "
                f"nobhit={r['no_bound_hit_k']:2d}/{r['n']} | "
                f"v4_nobhit={r['v4_geom_nobhit_k']:2d}/{r['n']} ({r['v4_geom_nobhit_rate']*100:5.1f}%) | "
                f"|dL0| med/q95={r['gap_nm_median']:5.3f}/{r['gap_nm_q95']:5.3f} | "
                f"maxF med/q95={r['max_film_nm_median']:5.2f}/{r['max_film_nm_q95']:5.2f} | "
                f"<1/<2/<5={r['all_film_lt_1p0nm_k']:2d}/{r['all_film_lt_2p0nm_k']:2d}/{r['all_film_lt_5p0nm_k']:2d}",
                flush=True,
            )


if __name__ == "__main__":
    main()
