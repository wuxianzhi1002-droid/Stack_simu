"""Module V2-M3: Full 8-parameter coupled nonlinear blind inversion MC stress tests (n=20 seeds, Wilson 95% CI)."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

from common_baseline import (
    OUT_DIR,
    PARAM_COLS_8P,
    Port1Radiometry,
    atomic_json,
    load_frozen_bundle,
    score_params,
    wilson_ci_95,
)
from inversion_8p import MC_SEED_BASE, simulate_pzt_acquisition_8p, solve_blind_sparse_8p
from m2_dz_arm_ablation_and_check import get_v2_configs


def build_mc_tasks_v2(configs: dict[str, list[float]], n_seeds: int = 20) -> list[dict]:
    regimes = [
        ("C1_E1_1s", dict(t_total_s=1.0, budget_mode="equal_total_power", filter_bw_nm=0.05)),
        ("C1_E1_filt20s", dict(t_total_s=20.0, budget_mode="filtered_eq99x", filter_bw_nm=0.05)),
        ("C2_S3_B1bE2_T1", dict(t_total_s=1.0, budget_mode="equal_total_power", b1b_tier=1, e2_tier=1)),
        ("C2_S3_B1bE2_T2", dict(t_total_s=1.0, budget_mode="equal_total_power", b1b_tier=2, e2_tier=2)),
        (
            "C3_S4_free_stdPZT",
            dict(
                t_total_s=1.0, budget_mode="equal_total_power",
                pzt_scale_err=0.01, pzt_jitter_nm=1.0, lamp_fluct_rms=0.0015, use_monitor=True,
                b1b_tier=1, e2_tier=1, b3_tier=1, d1_tier=1, b2_tier=1, with_prior=False,
            ),
        ),
        (
            "C3_S4_free_closedPZT",
            dict(
                t_total_s=1.0, budget_mode="equal_total_power",
                pzt_scale_err=0.002, pzt_jitter_nm=0.2, lamp_fluct_rms=0.0015, use_monitor=True,
                b1b_tier=1, e2_tier=1, b3_tier=1, d1_tier=1, b2_tier=1, with_prior=False,
            ),
        ),
        (
            "C4_S4_prior_stdPZT",
            dict(
                t_total_s=1.0, budget_mode="equal_total_power",
                pzt_scale_err=0.01, pzt_jitter_nm=1.0, lamp_fluct_rms=0.0015, use_monitor=True,
                b1b_tier=1, e2_tier=1, b3_tier=1, d1_tier=1, b2_tier=1, with_prior=True,
            ),
        ),
        (
            "C4_S4_prior_closedPZT",
            dict(
                t_total_s=1.0, budget_mode="equal_total_power",
                pzt_scale_err=0.002, pzt_jitter_nm=0.2, lamp_fluct_rms=0.0015, use_monitor=True,
                b1b_tier=1, e2_tier=1, b3_tier=1, d1_tier=1, b2_tier=1, with_prior=True,
            ),
        ),
    ]
    tasks = []
    for cfg_name, wls in configs.items():
        for reg_name, kw in regimes:
            for seed in range(n_seeds):
                tasks.append({
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "regime": reg_name,
                    "seed": seed,
                    "kwargs": kw,
                })
    return tasks


_WORKER_BUNDLE = None
_WORKER_RAD = None


def _init_worker() -> None:
    global _WORKER_BUNDLE, _WORKER_RAD
    _WORKER_BUNDLE = load_frozen_bundle()
    _WORKER_RAD = Port1Radiometry("Diel_5050")


def _run_one_task(task: dict) -> dict:
    theta_7 = _WORKER_BUNDLE["theta_opt"]
    geometry = _WORKER_BUNDLE["geometry"]
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    seed = task["seed"]
    kw = dict(task["kwargs"])
    with_prior = kw.pop("with_prior", False)

    # Paired per-seed random dz_arm in [-5, +5] um and RF window thermal drift dT in [-0.5, +0.5] K
    rng_env = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 7777, seed]))
    dz_arm_um = float(rng_env.uniform(-5.0, 5.0))
    delta_T_K = float(rng_env.uniform(-0.5, 0.5))
    theta_8_true = np.append(theta_7, dz_arm_um)

    acq = simulate_pzt_acquisition_8p(
        w, theta_8_true, geometry, _WORKER_RAD,
        seed=seed,
        linewidth_fwhm_nm=0.05,
        include_rf_top=True,
        r_top_mode="diel_ar_0p5pct",
        delta_T_K=delta_T_K,
        use_spectral_integral=True,
        **kw,
    )

    prior_nm = None
    if with_prior:
        rng_p = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 9999, seed]))
        prior_nm = theta_7[3:] + rng_p.normal(0.0, 0.5, 4)

    sol = solve_blind_sparse_8p(
        w, acq["r_hat"], acq["sigma_r"], geometry,
        gap_bounds_um=(90.0, 110.0),
        dz_bounds_um=(-10.0, 10.0),
        linewidth_fwhm_nm=0.05,
        film_prior_nm=prior_nm,
        film_prior_sigma_nm=0.5,
    )

    est_key = "theta_map" if with_prior else "theta_wls"
    sc_primary = score_params(np.asarray(sol[est_key]), theta_8_true)
    sc_ols = score_params(np.asarray(sol["theta_ols"]), theta_8_true)
    return {
        "config": task["config"],
        "regime": task["regime"],
        "seed": seed,
        "dz_arm_true_um": dz_arm_um,
        "delta_T_K": delta_T_K,
        "saturation_count": acq["saturation_count"],
        "seconds": sol["seconds"],
        "wls_success": sol["wls_success"],
        "ols_success": sol["ols_success"],
        "primary_score": sc_primary,
        "ols_score": sc_ols,
        "theta_primary_est": sol[est_key],
        "theta_ols_est": sol["theta_ols"],
    }


def summarize_mc_v2(records: list[dict]) -> tuple[pd.DataFrame, list[dict]]:
    rows_csv = []
    for r in records:
        for solver_tag, sc_key in (("primary_wls_or_map", "primary_score"), ("ols", "ols_score")):
            sc = r[sc_key]
            rows_csv.append({
                "config": r["config"],
                "regime": r["regime"],
                "seed": r["seed"],
                "solver": solver_tag,
                "dz_arm_true_um": r["dz_arm_true_um"],
                "delta_T_K": r["delta_T_K"],
                "saturation_count": r["saturation_count"],
                "boundary_hit": sc["boundary_hit"],
                "dz_arm_bound_hit": sc["dz_arm_bound_hit"],
                "film_bound_PSS": sc["film_bound_PSS"],
                "fringe_skip": sc["fringe_skip"],
                "strict_pass": sc["strict_pass"],
                "geom_pass": sc["geom_pass"],
                "legacy_pass": sc["legacy_pass"],
                **{f"abs_{c}": sc["abs_error"][c] for c in PARAM_COLS_8P},
                **{f"signed_{c}": sc["signed_error"][c] for c in PARAM_COLS_8P},
            })
    df = pd.DataFrame(rows_csv)

    groups = []
    for (cfg, reg_name, solver_tag), grp in df.groupby(["config", "regime", "solver"], sort=False):
        n = int(len(grp))
        k_strict = int(grp["strict_pass"].sum())
        k_geom = int(grp["geom_pass"].sum())
        k_legacy = int(grp["legacy_pass"].sum())
        ci_s_lo, ci_s_hi = wilson_ci_95(k_strict, n)
        ci_g_lo, ci_g_hi = wilson_ci_95(k_geom, n)
        ci_l_lo, ci_l_hi = wilson_ci_95(k_legacy, n)
        groups.append({
            "config": cfg,
            "regime": reg_name,
            "solver": solver_tag,
            "n": n,
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "PSS_abs_q95_nm": float(np.quantile(grp["abs_PSS_nm"], 0.95)),
            "dz_arm_abs_median_nm": float(grp["abs_dz_arm_nm"].median()),
            "dz_arm_abs_q95_nm": float(np.quantile(grp["abs_dz_arm_nm"], 0.95)),
            "HSQ_abs_median_nm": float(grp["abs_HSQ_nm"].median()),
            "beta_max_median_deg": float(np.maximum(grp["abs_beta_x_deg"], grp["abs_beta_y_deg"]).median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "boundary_hit_rate": float(grp["boundary_hit"].mean()),
            "dz_arm_bound_hit_rate": float(grp["dz_arm_bound_hit"].mean()),
            "pss_bound_rate": float(grp["film_bound_PSS"].mean()),
            "strict_pass_count": k_strict,
            "strict_pass_rate": float(k_strict / n),
            "strict_wilson_95": [ci_s_lo, ci_s_hi],
            "geom_pass_count": k_geom,
            "geom_pass_rate": float(k_geom / n),
            "geom_wilson_95": [ci_g_lo, ci_g_hi],
            "legacy_pass_count": k_legacy,
            "legacy_pass_rate": float(k_legacy / n),
            "legacy_wilson_95": [ci_l_lo, ci_l_hi],
        })
    return df, groups


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--n-seeds", type=int, default=20)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep parallel workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    configs = get_v2_configs()
    tasks = build_mc_tasks_v2(configs, n_seeds=args.n_seeds)
    print(f"Launching {len(tasks)} V2-M3 coupled 8P MC tasks across {args.workers} workers...")

    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker) as pool:
        records = list(pool.map(_run_one_task, tasks, chunksize=4))

    df_cases, groups = summarize_mc_v2(records)
    df_cases.to_csv(OUT_DIR / "m3_8p_mc_all_cases.csv", index=False)
    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "configs": configs,
        "n_seeds": args.n_seeds,
        "total_tasks": len(tasks),
        "max_saturation_count": int(max(r["saturation_count"] for r in records)),
        "groups": groups,
    }
    atomic_json(OUT_DIR / "m3_8p_mc_summary.json", summary)
    print(f"V2-M3 completed in {summary['elapsed_s']:.2f} s; max saturation={summary['max_saturation_count']}")
    for g in groups:
        if g["solver"] == "primary_wls_or_map":
            print(
                f"  {g['config']:18s} | {g['regime']:21s} | med_dL={g['gap_abs_median_nm']:6.3f} | "
                f"q95_dL={g['gap_abs_q95_nm']:7.3f} | med_dz={g['dz_arm_abs_median_nm']:6.3f} | "
                f"skip={g['fringe_skip_rate']*100:3.0f}% | geom={g['geom_pass_rate']*100:3.0f}% | "
                f"strict={g['strict_pass_rate']*100:3.0f}% [{g['strict_wilson_95'][0]*100:2.0f}-{g['strict_wilson_95'][1]*100:2.0f}%] | "
                f"legacy={g['legacy_pass_rate']*100:3.0f}%"
            )


if __name__ == "__main__":
    main()
