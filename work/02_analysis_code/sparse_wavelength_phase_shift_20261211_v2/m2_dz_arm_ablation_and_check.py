"""Module V2-M2: L2 physical consistency self-checks, B3 air-index sign audit, 7P rigid vs 8P blind dZ_arm ablation, and C0_zero_coupled closure."""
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
    ComplexCavityModel8P,
    Port1Radiometry,
    atomic_json,
    load_frozen_bundle,
    score_params,
)
from inversion_8p import MC_SEED_BASE, simulate_pzt_acquisition_8p, solve_7p_rigid, solve_blind_sparse_8p

DZ_ABLATION_UM = (0.0, -0.002, 0.002, -0.010, 0.010, -0.050, 0.050, -0.500, 0.500, -5.0, 5.0)
CONSISTENCY_DZ_UM = (0.0, -0.5, 0.5, -5.0, 5.0)


def get_v2_configs() -> dict[str, list[float]]:
    m1_path = OUT_DIR / "m1_8p_band_selection.json"
    m1 = json.loads(m1_path.read_text(encoding="utf-8"))
    return {
        "FullUV_Eopt_K10": m1["v1_configs_upgraded_to_8p"]["FullUV_Eopt_K10|equal_total_power|20s|dl0.05|dz0"]["wavelengths_nm"],
        "Opt250_Dopt_K10": m1["v1_configs_upgraded_to_8p"]["Opt250_Dopt_K10|equal_total_power|20s|dl0.05|dz0"]["wavelengths_nm"],
        "FullUV_8P_Eopt_K15": m1["reselected_8p_configs"]["FullUV_8P_Eopt_K15|dl0.05|dz0"]["20s_equal"]["wavelengths_nm"],
    }


def run_consistency_and_closure_checks(configs: dict[str, list[float]], geometry: dict, theta_7: np.ndarray) -> dict:
    """
    1) Clean-cavity L2 consistency between ComplexCavityModel8P and strict 0.05 nm Gaussian spectral integral
       at dz_arm in {0, +-0.5, +-5} um.
    2) B3 air refractive index convention check (common_air vs cav_only vs independent).
    3) Exact algebraic 8P zero-noise blind closure (<1e-12 demod, <1e-3 nm L0 & dz_arm, <1e-4 nm films).
    """
    rad = Port1Radiometry("Diel_5050")
    w_test = np.asarray(configs["FullUV_8P_Eopt_K15"], dtype=float)

    # 1) Clean-cavity spectral integral vs ComplexCavityModel8P
    consistency_rows = []
    for dl in (0.0, 0.05):
        for dz in CONSISTENCY_DZ_UM:
            th8 = np.append(theta_7, dz)
            acq = simulate_pzt_acquisition_8p(
                w_test, th8, geometry, rad,
                t_total_s=1.0, zero_noise=True, linewidth_fwhm_nm=dl,
                include_rf_top=False, use_spectral_integral=(dl > 0.0),
            )
            diff = acq["r_hat"] - acq["rc_true_clean_8p"]
            consistency_rows.append({
                "dl_fwhm_nm": dl,
                "dz_arm_um": dz,
                "max_abs_diff": float(np.max(np.abs(diff))),
                "rms_abs_diff": float(np.sqrt(np.mean(np.abs(diff) ** 2))),
                "max_phase_diff_rad": float(np.max(np.abs(np.angle(acq["r_hat"] * acq["rc_true_clean_8p"].conj())))),
            })

    # 2) B3 air index sign & convention check (+1 ppm cavity air shift at dz_arm = +-5 um)
    b3_rows = []
    for dz in (-5.0, 5.0):
        th8 = np.append(theta_7, dz)
        acq_base = simulate_pzt_acquisition_8p(
            w_test, th8, geometry, rad, t_total_s=1.0, zero_noise=True,
            linewidth_fwhm_nm=0.05, include_rf_top=True, delta_T_K=0.0,
        )
        for b3_m in ("common_air", "cav_only", "independent"):
            acq_b3 = simulate_pzt_acquisition_8p(
                w_test, th8, geometry, rad, t_total_s=1.0, seed=101,
                enable_shot_read_noise=False, b3_tier=1, b3_mode=b3_m,
                linewidth_fwhm_nm=0.05, include_rf_top=True, delta_T_K=0.0,
            )
            dr = acq_b3["r_hat"] - acq_base["r_hat"]
            b3_rows.append({
                "dz_arm_um": dz,
                "b3_mode": b3_m,
                "delta_r_rms": float(np.sqrt(np.mean(np.abs(dr) ** 2))),
                "delta_r_max": float(np.max(np.abs(dr))),
            })

    # 3) Exact algebraic 8P zero-noise blind closure (L0 in [90,110], dz in [-10,+10])
    exact_closures = {}
    for idx_c, (cfg_name, wls) in enumerate(configs.items()):
        w = np.asarray(wls, dtype=float)
        dz_val = [-3.25, 2.40, -4.10][idx_c]
        th8 = np.append(theta_7, dz_val)
        acq_exact = simulate_pzt_acquisition_8p(
            w, th8, geometry, rad, t_total_s=20.0, zero_noise=True,
            linewidth_fwhm_nm=0.05, include_rf_top=False, use_spectral_integral=False,
        )
        demod_err = float(np.max(np.abs(acq_exact["r_hat"] - acq_exact["rc_true_clean_8p"])))
        if demod_err >= 1e-12:
            raise AssertionError(f"8P demod closure failed for {cfg_name}: {demod_err}")
        sol = solve_blind_sparse_8p(
            w, acq_exact["r_hat"], acq_exact["sigma_r"], geometry,
            gap_bounds_um=(90.0, 110.0), dz_bounds_um=(-10.0, 10.0), linewidth_fwhm_nm=0.05,
        )
        sc = score_params(np.asarray(sol["theta_wls"]), th8)
        max_film = max(sc["abs_error"][c] for c in ("HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm"))
        if sc["abs_error"]["gap_nm"] >= 1e-3 or sc["abs_error"]["dz_arm_nm"] >= 1e-3 or max_film >= 1e-4:
            raise AssertionError(
                f"8P algebraic zero-noise blind closure failed for {cfg_name}: "
                f"gap={sc['abs_error']['gap_nm']}, dz={sc['abs_error']['dz_arm_nm']}, film={max_film}"
            )
        exact_closures[cfg_name] = {
            "dz_arm_true_um": dz_val,
            "demod_max_abs_err": demod_err,
            "abs_error": sc["abs_error"],
            "seconds": sol["seconds"],
        }
        print(f"[8P EXACT CLOSURE] {cfg_name:18s} (dz={dz_val:+.2f} um): demod={demod_err:.2e}, "
              f"dL={sc['abs_error']['gap_nm']:.2e} nm, d(dz)={sc['abs_error']['dz_arm_nm']:.2e} nm, "
              f"max_film={max_film:.2e} nm")

    return {
        "clean_cavity_spectral_integral_vs_8p_model": consistency_rows,
        "b3_air_convention_audit": b3_rows,
        "exact_8p_zero_noise_blind_closure": exact_closures,
    }


_W_BUNDLE = None
_W_RAD = None


def _init_w() -> None:
    global _W_BUNDLE, _W_RAD
    _W_BUNDLE = load_frozen_bundle()
    _W_RAD = Port1Radiometry("Diel_5050")


def _run_ablation_task(task: dict) -> dict:
    th8 = np.append(_W_BUNDLE["theta_opt"], task["dz_arm_um"])
    geom = _W_BUNDLE["geometry"]
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    acq = simulate_pzt_acquisition_8p(
        w, th8, geom, _W_RAD,
        t_total_s=1.0, zero_noise=True, linewidth_fwhm_nm=0.05,
        include_rf_top=task["include_rf_top"], r_top_mode=task["r_top_mode"],
        delta_T_K=task["delta_T_K"], use_spectral_integral=True,
    )
    if task["solver_mode"] == "7P_rigid_zero":
        sol = solve_7p_rigid(w, acq["r_hat"], acq["sigma_r"], geom, gap_bounds_um=(90.0, 110.0), linewidth_fwhm_nm=0.05)
        est = np.asarray(sol["theta_wls_7p"])
        sc = score_params(est, th8[:7])
        err_dz_nm = -task["dz_arm_um"] * 1000.0
    elif task["solver_mode"] == "8P_blind":
        sol = solve_blind_sparse_8p(
            w, acq["r_hat"], acq["sigma_r"], geom,
            gap_bounds_um=(90.0, 110.0), dz_bounds_um=(-10.0, 10.0), linewidth_fwhm_nm=0.05,
        )
        est = np.asarray(sol["theta_wls"])
        sc = score_params(est, th8)
        err_dz_nm = sc["abs_error"]["dz_arm_nm"]
    else:
        raise ValueError(task["solver_mode"])

    max_film_err = max(sc["abs_error"][c] for c in ("HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm"))
    return {
        "task_group": task["task_group"],
        "config": task["config"],
        "solver_mode": task["solver_mode"],
        "include_rf_top": task["include_rf_top"],
        "r_top_mode": task["r_top_mode"],
        "delta_T_K": task["delta_T_K"],
        "dz_arm_true_um": task["dz_arm_um"],
        "dz_arm_true_nm": task["dz_arm_um"] * 1000.0,
        "abs_gap_nm": sc["abs_error"]["gap_nm"],
        "signed_gap_nm": sc["signed_error"]["gap_nm"],
        "abs_dz_arm_nm": abs(err_dz_nm),
        "abs_PSS_nm": sc["abs_error"]["PSS_nm"],
        "max_film_abs_err_nm": max_film_err,
        "max_beta_deg": max(sc["abs_error"]["beta_x_deg"], sc["abs_error"]["beta_y_deg"]),
        "boundary_hit": sc["boundary_hit"],
        "fringe_skip": sc["fringe_skip"],
        "strict_pass": sc["strict_pass"],
        "geom_pass": sc["geom_pass"],
        "legacy_pass": sc["legacy_pass"],
        "seconds": sol["seconds"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bundle = load_frozen_bundle()
    configs = get_v2_configs()

    checks = run_consistency_and_closure_checks(configs, bundle["geometry"], bundle["theta_opt"])

    tasks = []
    # Part A: dZ_arm ablation sweep (7P rigid vs 8P blind) under 0.05 nm + 3 mm AR 0.5% RF window (dT = 0.25 K)
    for cfg_name in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
        wls = configs[cfg_name]
        for dz_um in DZ_ABLATION_UM:
            for s_mode in ("7P_rigid_zero", "8P_blind"):
                tasks.append({
                    "task_group": "dz_ablation_rf_ar",
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "solver_mode": s_mode,
                    "include_rf_top": True,
                    "r_top_mode": "diel_ar_0p5pct",
                    "delta_T_K": 0.25,
                    "dz_arm_um": dz_um,
                })

    # Part B: C0_zero_coupled across all 3 configs, AR 0.5% & Uncoated 4%, 5 paired random (dT, dz_arm) seeds
    rng_c0 = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 8888]))
    c0_draws = [(float(rng_c0.uniform(-0.5, 0.5)), float(rng_c0.uniform(-5.0, 5.0))) for _ in range(5)]
    for cfg_name, wls in configs.items():
        for r_mode in ("diel_ar_0p5pct", "uncoated_fresnel"):
            for dT, dz_um in c0_draws:
                tasks.append({
                    "task_group": "c0_zero_coupled",
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "solver_mode": "8P_blind",
                    "include_rf_top": True,
                    "r_top_mode": r_mode,
                    "delta_T_K": dT,
                    "dz_arm_um": dz_um,
                })

    print(f"Running {len(tasks)} V2-M2 tasks across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        rows = list(pool.map(_run_ablation_task, tasks, chunksize=2))

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "m2_dz_arm_ablation.csv", index=False)

    # Summarize C0_zero_coupled
    c0_sub = df[df["task_group"] == "c0_zero_coupled"]
    c0_summary = []
    for (cfg, r_mode), grp in c0_sub.groupby(["config", "r_top_mode"], sort=False):
        c0_summary.append({
            "config": cfg,
            "r_top_mode": r_mode,
            "n": int(len(grp)),
            "max_abs_gap_nm": float(grp["abs_gap_nm"].max()),
            "median_abs_gap_nm": float(grp["abs_gap_nm"].median()),
            "max_abs_dz_arm_nm": float(grp["abs_dz_arm_nm"].max()),
            "max_film_abs_err_nm": float(grp["max_film_abs_err_nm"].max()),
            "strict_pass_rate": float(grp["strict_pass"].mean()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
        })

    atomic_json(OUT_DIR / "m2_consistency_and_ablation.json", {
        "elapsed_s": time.perf_counter() - t0,
        **checks,
        "c0_zero_coupled_summary": c0_summary,
    })

    print("\n--- V2-M2 Ablation Summary (Opt250_Dopt_K10, AR 0.5%, dT=0.25K, dl=0.05nm) ---")
    abl = df[(df["task_group"] == "dz_ablation_rf_ar") & (df["config"] == "Opt250_Dopt_K10")]
    for dz in DZ_ABLATION_UM:
        r7 = abl[(abl["dz_arm_true_um"] == dz) & (abl["solver_mode"] == "7P_rigid_zero")].iloc[0]
        r8 = abl[(abl["dz_arm_true_um"] == dz) & (abl["solver_mode"] == "8P_blind")].iloc[0]
        print(f"  dz={dz*1000:+7.0f} nm | 7P_rigid: dL={r7['abs_gap_nm']:8.3f}nm film={r7['max_film_abs_err_nm']:6.2f}nm skip={str(r7['fringe_skip']):5s} | "
              f"8P_blind: dL={r8['abs_gap_nm']:6.4f}nm d(dz)={r8['abs_dz_arm_nm']:6.4f}nm film={r8['max_film_abs_err_nm']:6.4f}nm strict={r8['strict_pass']}")

    print("\n--- V2-M2 C0_zero_coupled Summary (n=5 random dT in [-0.5,0.5]K, dz in [-5,5]um) ---")
    for g in c0_summary:
        print(f"  {g['config']:18s} {g['r_top_mode']:18s}: max_dL={g['max_abs_gap_nm']:.4f}nm, "
              f"max_dz={g['max_abs_dz_arm_nm']:.4f}nm, max_film={g['max_film_abs_err_nm']:.4f}nm, "
              f"strict={g['strict_pass_rate']*100:.0f}%, skip={g['fringe_skip_rate']*100:.0f}%")


if __name__ == "__main__":
    main()
