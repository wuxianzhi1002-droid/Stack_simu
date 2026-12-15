"""Module V3-M3: Route H2 pulsed-source RIN (unmonitored vs 16-bit monitor) and MMF speckle vs free-space direct-coupled PD."""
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
    STRICT_LIMITS_7P,
    UNIT_TO_REPORT_7P,
    Port1Radiometry,
    atomic_json,
    get_v3_target_configs,
    load_frozen_bundle,
    score_params,
    wilson_ci_95,
)
from lineshape_and_forward_v3 import MC_SEED_BASE, simulate_pzt_acquisition_v3, solve_blind_sparse_8p_v3

RIN_LEVELS = (0.005, 0.015, 0.030)
SPECKLE_LEVELS = (0.0, 0.005, 0.015, 0.030)


def compute_mmf_speckle_table(configs: dict[str, list[float]]) -> list[dict]:
    """
    Compute spatial mode counts M(lambda) and coherent speckle contrast C_speckle = 1/sqrt(M)
    for Ø200 um core (a = 100 um), NA = 0.0125 multimode fiber across selected wavelengths.
    Reports both single-pol/p-pol M1 = 0.5*(pi*a*NA/lam)^2 and dual-pol step-index M2 = 2*(pi*a*NA/lam)^2.
    """
    a_nm = 100_000.0
    na = 0.0125
    wls = sorted(set(
        [200.0, 250.0, 300.0, 400.0, 500.0, 600.0]
        + configs["FullUV_Eopt_K10"]
        + configs["Opt250_Dopt_K10"]
        + configs["NUV300_Dopt_K10"]
    ))
    rows = []
    for wl in wls:
        v_num = 2.0 * np.pi * a_nm * na / wl
        x_val = np.pi * a_nm * na / wl
        m1 = 0.5 * (x_val ** 2)
        m2 = 2.0 * (x_val ** 2)
        rows.append({
            "wl_nm": float(wl),
            "v_number": float(v_num),
            "m1_half_pi_a_na_lam_sq": float(m1),
            "c_speckle_m1_pct": float(100.0 / np.sqrt(m1)),
            "m2_dual_pol_v_sq_over_2": float(m2),
            "c_speckle_m2_pct": float(100.0 / np.sqrt(m2)),
        })
    return rows


_W_BUNDLE = None
_W_RAD = None


def _init_w() -> None:
    global _W_BUNDLE, _W_RAD
    _W_BUNDLE = load_frozen_bundle()
    _W_RAD = Port1Radiometry("Diel_5050")


def _run_m3_task(task: dict) -> dict:
    theta_7 = _W_BUNDLE["theta_opt"]
    geometry = _W_BUNDLE["geometry"]
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    seed = task["seed"]

    rng_env = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 7777, seed]))
    dz_arm_um = float(rng_env.uniform(-5.0, 5.0))
    delta_T_K = float(rng_env.uniform(-0.5, 0.5))
    theta_8_true = np.append(theta_7, dz_arm_um)

    acq = simulate_pzt_acquisition_v3(
        w, theta_8_true, geometry, _W_RAD,
        t_total_s=1.0,
        budget_mode="equal_total_power",
        eta_mono=1.0,
        seed=seed,
        pzt_scale_err=0.002,
        pzt_jitter_nm=0.2,
        lamp_fluct_rms=task["rin_rms"],
        use_monitor=task["use_monitor"],
        b1b_tier=1,
        e2_tier=1,
        b3_tier=1,
        d1_tier=1,
        b2_tier=1,
        linewidth_fwhm_nm=0.05,
        lineshape="Gaussian",
        speckle_complex_rms=task["speckle_rms"],
        include_rf_top=True,
        r_top_mode="diel_ar_0p5pct",
        delta_T_K=delta_T_K,
        use_spectral_integral=True,
    )

    rng_p = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 9999, seed]))
    prior_nm = theta_7[3:] + rng_p.normal(0.0, 0.5, 4)

    sol = solve_blind_sparse_8p_v3(
        w, acq["r_hat"], acq["sigma_r"], geometry,
        gap_bounds_um=(90.0, 110.0),
        dz_bounds_um=(-10.0, 10.0),
        linewidth_fwhm_nm=0.05,
        lineshape_model="Gaussian",
        film_prior_nm=prior_nm,
        film_prior_sigma_nm=0.5,
    )

    th_wls = np.asarray(sol["theta_wls"])
    th_ols = np.asarray(sol["theta_ols"])
    th_map = np.asarray(sol["theta_map"])

    def _disagree(th_a: np.ndarray, th_b: np.ndarray) -> float:
        return float(np.max(np.abs((th_a[:7] - th_b[:7]) * UNIT_TO_REPORT_7P / STRICT_LIMITS_7P)))

    wls_vs_ols = _disagree(th_wls, th_ols)
    rows = []
    for reg_name, th_est, conv_ok, status_code, used_fb in (
        ("C3_free_closedPZT", th_wls, sol["wls_success"], sol["wls_status"], sol["wls_used_fallback"]),
        ("C4_prior_closedPZT", th_map, sol["map_success"], sol["map_status"], sol["map_used_fallback"]),
    ):
        sc = score_params(th_est, theta_8_true)
        prim_vs_ols = _disagree(th_est, th_ols)
        rows.append({
            "study": task["study"],
            "config": task["config"],
            "condition": task["condition"],
            "rin_rms": task["rin_rms"],
            "use_monitor": task["use_monitor"],
            "speckle_rms": task["speckle_rms"],
            "regime": reg_name,
            "seed": seed,
            "dz_arm_true_um": dz_arm_um,
            "delta_T_K": delta_T_K,
            "saturation_count": acq["saturation_count"],
            "solver_success": bool(conv_ok),
            "solver_status": int(status_code),
            "solver_used_fallback": bool(used_fb),
            "ols_success": bool(sol["ols_success"]),
            "prim_vs_ols_disagreement_max": prim_vs_ols,
            "wls_vs_ols_disagreement_max": wls_vs_ols,
            "fts_style_accept_primary_vs_ols": bool(sc["strict_pass"] and conv_ok and (prim_vs_ols <= 1.0)),
            "fts_style_accept_wls_vs_ols": bool(sc["strict_pass"] and conv_ok and (wls_vs_ols <= 1.0)),
            "boundary_hit": sc["boundary_hit"],
            "fringe_skip": sc["fringe_skip"],
            "strict_pass": sc["strict_pass"],
            "geom_pass": sc["geom_pass"],
            "legacy_pass": sc["legacy_pass"],
            **{f"abs_{c}": sc["abs_error"][c] for c in PARAM_COLS_8P},
            **{f"signed_{c}": sc["signed_error"][c] for c in PARAM_COLS_8P},
        })
    return {"rows": rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--n-seeds", type=int, default=20)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    configs = get_v3_target_configs()

    mmf_table = compute_mmf_speckle_table(configs)
    pd.DataFrame(mmf_table).to_csv(OUT_DIR / "m3_mmf_speckle_modes.csv", index=False)

    tasks = []
    for cfg_name in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
        wls = configs[cfg_name]
        # Part 1: Pulse RIN (0.5%, 1.5%, 3.0% frame RMS) x (unmonitored vs 16-bit simultaneous monitor)
        for rin in RIN_LEVELS:
            for mon in (False, True):
                cond = f"RIN_{rin*100:.1f}pct_{'mon' if mon else 'unmon'}"
                for s in range(args.n_seeds):
                    tasks.append({
                        "study": "h2_pulse_rin",
                        "config": cfg_name,
                        "wavelengths_nm": wls,
                        "condition": cond,
                        "rin_rms": float(rin),
                        "use_monitor": bool(mon),
                        "speckle_rms": 0.0,
                        "seed": s,
                    })

        # Part 2: MMF speckle (0% = Scheme B free-space direct PD / scrambler, vs 0.5%, 1.5%, 3.0%)
        for sp in SPECKLE_LEVELS:
            cond = "SchemeB_free_space_0p0pct" if sp == 0.0 else f"MMF_speckle_{sp*100:.1f}pct"
            for s in range(args.n_seeds):
                tasks.append({
                    "study": "h2_mmf_speckle",
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "condition": cond,
                    "rin_rms": 0.0015,
                    "use_monitor": True,
                    "speckle_rms": float(sp),
                    "seed": s,
                })

    print(f"Launching {len(tasks)} V3-M3 H2 RIN & Speckle 8P solves across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        outputs = list(pool.map(_run_m3_task, tasks, chunksize=2))

    all_rows = [row for item in outputs for row in item["rows"]]
    df = pd.DataFrame(all_rows)
    df.to_csv(OUT_DIR / "m3_h2_mc_cases.csv", index=False)

    groups = []
    for (study, cfg, cond, reg), grp in df.groupby(["study", "config", "condition", "regime"], sort=False):
        n = int(len(grp))
        k_s = int(grp["strict_pass"].sum())
        k_g = int(grp["geom_pass"].sum())
        k_fp = int(grp["fts_style_accept_primary_vs_ols"].sum())
        k_fw = int(grp["fts_style_accept_wls_vs_ols"].sum())
        groups.append({
            "study": study,
            "config": cfg,
            "condition": cond,
            "rin_rms": float(grp["rin_rms"].iloc[0]),
            "use_monitor": bool(grp["use_monitor"].iloc[0]),
            "speckle_rms": float(grp["speckle_rms"].iloc[0]),
            "regime": reg,
            "n": n,
            "solver_converged_rate": float(grp["solver_success"].mean()),
            "fallback_rate": float(grp["solver_used_fallback"].mean()),
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "PSS_abs_q95_nm": float(np.quantile(grp["abs_PSS_nm"], 0.95)),
            "dz_arm_abs_median_nm": float(grp["abs_dz_arm_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "boundary_hit_rate": float(grp["boundary_hit"].mean()),
            "strict_pass_count": k_s,
            "strict_pass_rate": float(k_s / n),
            "strict_wilson_95": list(wilson_ci_95(k_s, n)),
            "geom_pass_count": k_g,
            "geom_pass_rate": float(k_g / n),
            "geom_wilson_95": list(wilson_ci_95(k_g, n)),
            "legacy_pass_rate": float(grp["legacy_pass"].mean()),
            "fts_accept_primary_vs_ols_rate": float(k_fp / n),
            "fts_accept_wls_vs_ols_rate": float(k_fw / n),
        })

    atomic_json(OUT_DIR / "m3_h2_rin_speckle_summary.json", {
        "elapsed_s": time.perf_counter() - t0,
        "n_seeds": args.n_seeds,
        "total_solves": len(tasks),
        "max_saturation_count": int(df["saturation_count"].max()),
        "mmf_speckle_modes": mmf_table,
        "groups": groups,
    })
    print(f"V3-M3 completed in {time.perf_counter()-t0:.2f} s; max_sat={int(df['saturation_count'].max())}")
    for g in groups:
        print(
            f"  {g['study']:14s} | {g['config']:15s} | {g['condition']:24s} | {g['regime']:19s} | "
            f"med_dL={g['gap_abs_median_nm']:.3f} | geom={g['geom_pass_rate']*100:3.0f}% | "
            f"strict={g['strict_pass_rate']*100:3.0f}% | fts_wls={g['fts_accept_wls_vs_ols_rate']*100:3.0f}%"
        )


if __name__ == "__main__":
    main()
