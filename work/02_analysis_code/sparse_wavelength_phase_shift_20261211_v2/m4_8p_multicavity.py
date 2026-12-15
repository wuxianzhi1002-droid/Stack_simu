"""Module V2-M4: Multi-cavity-length (50, 100, 500 um) 8-parameter coupled blind inversion & jump-fringe check."""
from __future__ import annotations

import argparse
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

CAVITIES_UM = (50.0, 100.0, 500.0)


_W_BUNDLE = None
_W_RAD = None


def _init_w() -> None:
    global _W_BUNDLE, _W_RAD
    _W_BUNDLE = load_frozen_bundle()
    _W_RAD = Port1Radiometry("Diel_5050")


def _run_m4_task(task: dict) -> dict:
    seed = task["seed"]
    rng_env = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 7777, seed]))
    dz_arm_um = float(rng_env.uniform(-5.0, 5.0))
    delta_T_K = float(rng_env.uniform(-0.5, 0.5))

    theta_true = np.append(_W_BUNDLE["theta_opt"], dz_arm_um)
    theta_true[0] = task["gap_um"]
    geometry = _W_BUNDLE["geometry"]
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    gap_bounds = (task["gap_um"] - 10.0, task["gap_um"] + 10.0)

    acq = simulate_pzt_acquisition_8p(
        w, theta_true, geometry, _W_RAD,
        t_total_s=1.0,
        budget_mode="equal_total_power",
        seed=seed,
        zero_noise=task["zero_noise"],
        b1b_tier=task["b1b_tier"],
        e2_tier=task["e2_tier"],
        linewidth_fwhm_nm=0.05,
        include_rf_top=True,
        r_top_mode="diel_ar_0p5pct",
        delta_T_K=delta_T_K,
        use_spectral_integral=True,
    )
    sol = solve_blind_sparse_8p(
        w, acq["r_hat"], acq["sigma_r"], geometry,
        gap_bounds_um=gap_bounds,
        dz_bounds_um=(-10.0, 10.0),
        linewidth_fwhm_nm=0.05,
    )
    sc = score_params(np.asarray(sol["theta_wls"]), theta_true)
    opd_nm = 2.0 * task["gap_um"] * 1000.0
    vis = np.exp(-(np.pi ** 2 / (4.0 * np.log(2.0))) * ((0.05 * opd_nm / (w ** 2)) ** 2))
    return {
        "config": task["config"],
        "gap_um": task["gap_um"],
        "regime": task["regime"],
        "seed": seed,
        "dz_arm_true_um": dz_arm_um,
        "delta_T_K": delta_T_K,
        "mean_visibility": float(np.mean(vis)),
        "min_visibility": float(np.min(vis)),
        "seconds": sol["seconds"],
        "wls_success": sol["wls_success"],
        **{f"abs_{c}": sc["abs_error"][c] for c in PARAM_COLS_8P},
        "fringe_skip": sc["fringe_skip"],
        "boundary_hit": sc["boundary_hit"],
        "strict_pass": sc["strict_pass"],
        "geom_pass": sc["geom_pass"],
        "legacy_pass": sc["legacy_pass"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--n-seeds", type=int, default=10)
    parser.add_argument("--configs", nargs="+", default=["FullUV_8P_Eopt_K15", "FullUV_Eopt_K10"])
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfgs = get_v2_configs()
    m4_configs = {k: cfgs[k] for k in args.configs}

    tasks = []
    for cfg_name, wls in m4_configs.items():
        for gap_um in CAVITIES_UM:
            # C0_zero_coupled (seed=0)
            tasks.append({
                "config": cfg_name,
                "wavelengths_nm": wls,
                "gap_um": gap_um,
                "regime": "C0_zero_coupled",
                "seed": 0,
                "zero_noise": True,
                "b1b_tier": 0,
                "e2_tier": 0,
            })
            # C2_S3_B1bE2_T1 (n=10 seeds)
            for s in range(args.n_seeds):
                tasks.append({
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "gap_um": gap_um,
                    "regime": "C2_S3_B1bE2_T1",
                    "seed": s,
                    "zero_noise": False,
                    "b1b_tier": 1,
                    "e2_tier": 1,
                })

    print(f"Running {len(tasks)} V2-M4 8P multi-cavity tasks across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        rows = list(pool.map(_run_m4_task, tasks, chunksize=2))

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "m4_8p_multicavity_cases.csv", index=False)

    groups = []
    for (cfg, gap_um, regime), grp in df.groupby(["config", "gap_um", "regime"], sort=False):
        n = int(len(grp))
        k_s = int(grp["strict_pass"].sum())
        k_g = int(grp["geom_pass"].sum())
        groups.append({
            "config": cfg,
            "gap_um": float(gap_um),
            "regime": regime,
            "n": n,
            "mean_visibility": float(grp["mean_visibility"].iloc[0]),
            "min_visibility": float(grp["min_visibility"].iloc[0]),
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
            "gap_abs_max_nm": float(grp["abs_gap_nm"].max()),
            "dz_arm_abs_median_nm": float(grp["abs_dz_arm_nm"].median()),
            "dz_arm_abs_max_nm": float(grp["abs_dz_arm_nm"].max()),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "boundary_hit_rate": float(grp["boundary_hit"].mean()),
            "strict_pass_rate": float(k_s / n),
            "strict_wilson_95": list(wilson_ci_95(k_s, n)),
            "geom_pass_rate": float(k_g / n),
            "geom_wilson_95": list(wilson_ci_95(k_g, n)),
            "legacy_pass_rate": float(grp["legacy_pass"].mean()),
        })

    atomic_json(OUT_DIR / "m4_8p_multicavity_summary.json", {
        "elapsed_s": time.perf_counter() - t0,
        "configs_tested": list(m4_configs.keys()),
        "total_tasks": len(tasks),
        "groups": groups,
    })
    print(f"V2-M4 completed in {time.perf_counter()-t0:.2f} s.")
    for g in groups:
        print(
            f"  {g['config']:18s} L={g['gap_um']:3.0f}um {g['regime']:16s}: "
            f"V_mean={g['mean_visibility']:.3f}, med_dL={g['gap_abs_median_nm']:.4f}nm, "
            f"med_dz={g['dz_arm_abs_median_nm']:.4f}nm, PSS={g['PSS_abs_median_nm']:.3f}nm, "
            f"skip={g['fringe_skip_rate']*100:3.0f}%, geom={g['geom_pass_rate']*100:3.0f}%, strict={g['strict_pass_rate']*100:3.0f}%"
        )


if __name__ == "__main__":
    main()
