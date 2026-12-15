"""Module M4: Multi-cavity-length (50, 100, 500 um) blind inversion & finite-coherence visibility impact."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

from common_baseline import OUT_DIR, PARAM_COLS, Port1Radiometry, atomic_json, load_frozen_bundle, score_seven_params
from m3_phase_shift_inversion import get_selected_configs, simulate_pzt_acquisition, solve_blind_sparse

CAVITIES_UM = (50.0, 100.0, 500.0)
LINEWIDTH_CASES = (0.0, 0.05, 0.10)


_W_BUNDLE = None
_W_RAD = None


def _init_w() -> None:
    global _W_BUNDLE, _W_RAD
    _W_BUNDLE = load_frozen_bundle()
    _W_RAD = Port1Radiometry("Diel_5050")


def _run_m4_task(task: dict) -> dict:
    theta_true = _W_BUNDLE["theta_opt"].copy()
    theta_true[0] = task["gap_um"]
    geometry = _W_BUNDLE["geometry"]
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    gap_bounds = (task["gap_um"] - 10.0, task["gap_um"] + 10.0)

    acq = simulate_pzt_acquisition(
        w,
        theta_true,
        geometry,
        _W_RAD,
        t_total_s=1.0,
        budget_mode="equal_total_power",
        seed=task["seed"],
        zero_noise=task["zero_noise"],
        b1b_tier=task["b1b_tier"],
        e2_tier=task["e2_tier"],
        linewidth_fwhm_nm=task["linewidth_nm"],
    )
    sol = solve_blind_sparse(
        w,
        acq["r_hat"],
        acq["sigma_r"],
        geometry,
        gap_bounds_um=gap_bounds,
        linewidth_fwhm_nm=task["linewidth_nm"],
    )
    sc = score_seven_params(np.asarray(sol["theta_wls"]), theta_true)
    # Compute mean 1st-order cavity visibility across selected wavelengths
    opd_nm = 2.0 * task["gap_um"] * 1000.0
    if task["linewidth_nm"] > 0.0:
        vis = np.exp(-(np.pi ** 2 / (4.0 * np.log(2.0))) * ((task["linewidth_nm"] * opd_nm / (w ** 2)) ** 2))
    else:
        vis = np.ones_like(w)
    return {
        "config": task["config"],
        "gap_um": task["gap_um"],
        "linewidth_nm": task["linewidth_nm"],
        "regime": task["regime"],
        "seed": task["seed"],
        "mean_visibility": float(np.mean(vis)),
        "min_visibility": float(np.min(vis)),
        "max_visibility": float(np.max(vis)),
        "seconds": sol["seconds"],
        "wls_success": sol["wls_success"],
        **{f"abs_{c}": sc["abs_error"][c] for c in PARAM_COLS},
        "fringe_skip": sc["fringe_skip"],
        "boundary_hit": sc["boundary_hit"],
        "strict_pass": sc["strict_pass"],
        "legacy_pass": sc["legacy_pass"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfgs = get_selected_configs()
    m4_configs = {
        k: cfgs[k] for k in ("Opt250_Dopt_K10", "Opt250_Dopt_K15", "FullUV_Eopt_K10")
    }

    tasks = []
    for cfg_name, wls in m4_configs.items():
        for gap_um in CAVITIES_UM:
            for dl in LINEWIDTH_CASES:
                # Zero-noise check (1 run)
                tasks.append({
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "gap_um": gap_um,
                    "linewidth_nm": dl,
                    "regime": "zero_noise",
                    "seed": 0,
                    "zero_noise": True,
                    "b1b_tier": 0,
                    "e2_tier": 0,
                })
                # S3 B1b+E2 Tier 1 (n=5 seeds)
                for s in range(5):
                    tasks.append({
                        "config": cfg_name,
                        "wavelengths_nm": wls,
                        "gap_um": gap_um,
                        "linewidth_nm": dl,
                        "regime": "S3_B1b_E2_T1",
                        "seed": s,
                        "zero_noise": False,
                        "b1b_tier": 1,
                        "e2_tier": 1,
                    })

    print(f"Running {len(tasks)} M4 multi-cavity tasks across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        rows = list(pool.map(_run_m4_task, tasks, chunksize=4))

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "m4_multi_cavity_cases.csv", index=False)

    groups = []
    for (cfg, gap_um, dl, regime), grp in df.groupby(["config", "gap_um", "linewidth_nm", "regime"], sort=False):
        groups.append({
            "config": cfg,
            "gap_um": float(gap_um),
            "linewidth_nm": float(dl),
            "regime": regime,
            "n": int(len(grp)),
            "mean_visibility": float(grp["mean_visibility"].iloc[0]),
            "min_visibility": float(grp["min_visibility"].iloc[0]),
            "max_visibility": float(grp["max_visibility"].iloc[0]),
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_max_nm": float(grp["abs_gap_nm"].max()),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "boundary_hit_rate": float(grp["boundary_hit"].mean()),
            "strict_pass_rate": float(grp["strict_pass"].mean()),
            "legacy_pass_rate": float(grp["legacy_pass"].mean()),
        })

    atomic_json(OUT_DIR / "m4_multi_cavity_summary.json", {
        "elapsed_s": time.perf_counter() - t0,
        "total_tasks": len(tasks),
        "groups": groups,
    })
    print(f"M4 completed in {time.perf_counter()-t0:.2f} s.")
    for g in groups:
        print(
            f"  {g['config']:16s} L={g['gap_um']:3.0f}um dl={g['linewidth_nm']:.2f} {g['regime']:12s}: "
            f"V_mean={g['mean_visibility']:.3f}, med_dL={g['gap_abs_median_nm']:.4f} nm, "
            f"PSS={g['PSS_abs_median_nm']:.3f} nm, skip={g['fringe_skip_rate']*100:3.0f}%, strict={g['strict_pass_rate']*100:3.0f}%"
        )


if __name__ == "__main__":
    main()
