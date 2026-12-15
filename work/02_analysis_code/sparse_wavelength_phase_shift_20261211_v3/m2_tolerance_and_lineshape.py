"""Module V3-M2: Wavelength axis tolerance, linewidth mismatch, non-Gaussian lineshape RF Etalon leakage, and 2x grid refinement check."""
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
    c79_group_index,
    c79_refractive_index,
    coherence_envelope,
    get_v3_target_configs,
    load_frozen_bundle,
    rf_slab_effective_reflection,
    score_params,
    wilson_ci_95,
)
from lineshape_and_forward_v3 import (
    MC_SEED_BASE,
    lineshape_quadrature_grid,
    measure_fwhm_nm,
    simulate_pzt_acquisition_v3,
    solve_blind_sparse_8p_v3,
)

WL_SYS_PM = (0.0, 0.5, 2.0, 5.0, 10.0, 20.0)
WL_RAND_PM = (0.5, 2.0, 5.0, 10.0, 20.0)
LW_SWEEP_NM = (0.035, 0.045, 0.050, 0.055, 0.065, 0.080)
LINESHAPES_4 = ("Gaussian", "Triangular", "SuperGaussian_n4", "Lorentzian")
DT_LINESHAPE = (0.0, 0.25, 0.50)


def run_grid_refinement_and_etalon_audit(bundle: dict, rad: Port1Radiometry, configs: dict[str, list[float]]) -> dict:
    """
    1) Verify exact FWHM and unit normalization for all lineshapes.
    2) Perform 2x quadrature grid refinement convergence check at 200 nm (uncoated 4%) and 597 nm.
    3) Check Lorentzian truncation window sensitivity (+-25 hard vs +-25 tapered vs +-50 vs +-100 FWHM).
    4) Compute RF 3 mm parallel window Etalon suppression ratio across lineshapes and wavelengths.
    """
    geometry = bundle["geometry"]
    theta_8 = np.append(bundle["theta_opt"], 2.5)

    # 1) FWHM & normalization check
    fwhm_checks = {}
    for ls in ("Gaussian", "Triangular", "SuperGaussian_n4", "Lorentzian", "Voigt_80L"):
        lam, wt = lineshape_quadrature_grid(400.0, 0.05, ls, max_opd_nm=200_000.0)
        fwhm_checks[ls] = {
            "n_pts_400nm_200um": int(len(lam)),
            "integral_area": float(np.trapz(wt, lam)),
            "measured_fwhm_nm": float(measure_fwhm_nm(lam, wt)),
        }

    # 2) 2x grid refinement convergence check on severe high-freq / strong-reflection cases
    refine_checks = []
    for wl_test in (200.0, 597.0):
        for r_mode in ("uncoated_fresnel", "diel_ar_0p5pct"):
            for ls in ("Gaussian", "Triangular", "SuperGaussian_n4", "Lorentzian"):
                if wl_test == 597.0 and ls in ("Triangular", "SuperGaussian_n4"):
                    continue
                w_arr = np.array([wl_test], dtype=float)
                acq_1x = simulate_pzt_acquisition_v3(
                    w_arr, theta_8, geometry, rad,
                    t_total_s=1.0, zero_noise=True, linewidth_fwhm_nm=0.05, lineshape=ls,
                    include_rf_top=True, r_top_mode=r_mode, delta_T_K=0.5, grid_refine=1,
                )
                acq_2x = simulate_pzt_acquisition_v3(
                    w_arr, theta_8, geometry, rad,
                    t_total_s=1.0, zero_noise=True, linewidth_fwhm_nm=0.05, lineshape=ls,
                    include_rf_top=True, r_top_mode=r_mode, delta_T_K=0.5, grid_refine=2,
                )
                diff_r = float(np.max(np.abs(acq_1x["r_hat"] - acq_2x["r_hat"])))
                refine_checks.append({
                    "wl_nm": wl_test,
                    "r_top_mode": r_mode,
                    "lineshape": ls,
                    "max_abs_r_hat_diff_1x_vs_2x": diff_r,
                })

    # 3) Lorentzian truncation window check (hard 25 vs tapered 25 vs tapered 50 vs tapered 100 vs analytical)
    lor_trunc_rows = []
    for wl0 in (200.0, 300.0, 436.0, 597.0):
        ng0 = float(c79_group_index(np.array([wl0]))[0])
        opd_rf = 2.0 * ng0 * 3.0e6
        v_ana = float(np.exp(-np.pi * 0.05 * opd_rf / (wl0 ** 2)))
        row = {"wl_nm": wl0, "rf_opd_g_mm": opd_rf * 1e-6, "v_analytical": v_ana}
        for tag, half_m, tap_m in (
            ("hard_25fwhm", 25.0, None),
            ("taper_25fwhm", 25.0, 20.0),
            ("taper_50fwhm", 50.0, 40.0),
            ("taper_100fwhm", 100.0, 80.0),
        ):
            lam, wt = lineshape_quadrature_grid(
                wl0, 0.05, "Lorentzian", max_opd_nm=opd_rf,
                lorentz_half_mult=half_m, lorentz_taper_start_mult=tap_m,
            )
            phi_rf = 4.0 * np.pi * c79_refractive_index(lam) * 3.0e6 / lam
            row[f"v_{tag}"] = float(np.abs(np.trapz(wt * np.exp(-1j * phi_rf), lam)))
        lor_trunc_rows.append(row)

    # 4) RF window Etalon coherence visibility & suppression ratio across 200-600 nm & 5 lineshapes
    eval_wls = sorted(set([200.0, 250.0, 300.0, 350.0, 400.0, 436.0, 488.0, 532.0, 597.0] + configs["FullUV_Eopt_K10"] + configs["Opt250_Dopt_K10"]))
    etalon_rows = []
    for wl0 in eval_wls:
        ng0 = float(c79_group_index(np.array([wl0]))[0])
        opd_rf = 2.0 * ng0 * 3.0e6
        for ls in ("Gaussian", "Triangular", "SuperGaussian_n4", "Lorentzian", "Voigt_80L"):
            lam, wt = lineshape_quadrature_grid(wl0, 0.05, ls, max_opd_nm=opd_rf)
            n_rf = c79_refractive_index(lam)
            phi_rf = 4.0 * np.pi * n_rf * 3.0e6 / lam
            r_top_ar = -np.full_like(lam, np.sqrt(0.005))
            r_top_un = (1.0 - n_rf) / (1.0 + n_rf)
            v_coh = float(np.abs(np.trapz(wt * np.exp(-1j * phi_rf), lam)))
            amp_ar_over_r0 = float(np.abs(np.trapz(wt * r_top_ar * np.exp(-1j * phi_rf), lam)) / 0.2)
            amp_un_over_r0 = float(np.abs(np.trapz(wt * r_top_un * np.exp(-1j * phi_rf), lam)) / 0.2)
            supp_db = float(-20.0 * np.log10(max(v_coh, 1e-16)))
            etalon_rows.append({
                "wl_nm": float(wl0),
                "lineshape": ls,
                "rf_opd_g_mm": float(opd_rf * 1e-6),
                "v_rf_etalon": v_coh,
                "suppression_dB": supp_db,
                "ar_0p5pct_amp_over_r0": amp_ar_over_r0,
                "uncoated_amp_over_r0": amp_un_over_r0,
            })

    return {
        "fwhm_checks": fwhm_checks,
        "grid_refinement_2x_checks": refine_checks,
        "max_grid_refinement_diff": float(max(r["max_abs_r_hat_diff_1x_vs_2x"] for r in refine_checks)),
        "lorentzian_truncation_audit": lor_trunc_rows,
        "rf_etalon_suppression": etalon_rows,
    }


_W_BUNDLE = None
_W_RAD = None


def _init_w() -> None:
    global _W_BUNDLE, _W_RAD
    _W_BUNDLE = load_frozen_bundle()
    _W_RAD = Port1Radiometry("Diel_5050")


def _run_m2_task(task: dict) -> dict:
    theta_7 = _W_BUNDLE["theta_opt"]
    geometry = _W_BUNDLE["geometry"]
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    seed = task["seed"]
    pert_mode = task["pert_mode"]

    if pert_mode == "zero_coupled":
        dz_arm_um = float(task["dz_arm_um"])
        delta_T_K = float(task["delta_T_K"])
        sim_kw = dict(zero_noise=True)
    elif pert_mode == "C3_free_closedPZT":
        rng_env = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 7777, seed]))
        dz_arm_um = float(rng_env.uniform(-5.0, 5.0))
        delta_T_K = float(rng_env.uniform(-0.5, 0.5))
        sim_kw = dict(
            zero_noise=False,
            pzt_scale_err=0.002,
            pzt_jitter_nm=0.2,
            lamp_fluct_rms=0.0015,
            use_monitor=True,
            b1b_tier=1,
            e2_tier=1,
            b3_tier=1,
            d1_tier=1,
            b2_tier=1,
        )
    else:
        raise ValueError(pert_mode)

    theta_8_true = np.append(theta_7, dz_arm_um)
    wl_off = np.asarray(task["wl_offset_nm"], dtype=float)

    acq = simulate_pzt_acquisition_v3(
        w, theta_8_true, geometry, _W_RAD,
        t_total_s=1.0,
        budget_mode="equal_total_power",
        seed=seed,
        linewidth_fwhm_nm=task["true_dl_nm"],
        lineshape=task["true_lineshape"],
        wl_offset_nm=wl_off,
        include_rf_top=True,
        r_top_mode="diel_ar_0p5pct",
        delta_T_K=delta_T_K,
        use_spectral_integral=True,
        **sim_kw,
    )

    sol = solve_blind_sparse_8p_v3(
        w, acq["r_hat"], acq["sigma_r"], geometry,
        gap_bounds_um=(90.0, 110.0),
        dz_bounds_um=(-10.0, 10.0),
        linewidth_fwhm_nm=0.05,
        lineshape_model=task["solver_lineshape"],
    )
    sc = score_params(np.asarray(sol["theta_wls"]), theta_8_true)
    max_film = max(sc["abs_error"][c] for c in ("HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm"))
    return {
        "study": task["study"],
        "config": task["config"],
        "pert_mode": pert_mode,
        "param_label": task["param_label"],
        "param_value": task["param_value"],
        "true_lineshape": task["true_lineshape"],
        "solver_lineshape": task["solver_lineshape"],
        "seed": seed,
        "dz_arm_true_um": dz_arm_um,
        "delta_T_K": delta_T_K,
        "wls_success": bool(sol["wls_success"]),
        "wls_status": int(sol["wls_status"]),
        "wls_used_fallback": bool(sol["wls_used_fallback"]),
        "ols_success": bool(sol["ols_success"]),
        "max_film_abs_err_nm": max_film,
        "boundary_hit": sc["boundary_hit"],
        "fringe_skip": sc["fringe_skip"],
        "strict_pass": sc["strict_pass"],
        "geom_pass": sc["geom_pass"],
        "legacy_pass": sc["legacy_pass"],
        **{f"abs_{c}": sc["abs_error"][c] for c in PARAM_COLS_8P},
        **{f"signed_{c}": sc["signed_error"][c] for c in PARAM_COLS_8P},
    }


def _interp_redline_pm(x_vals: np.ndarray, y_vals: np.ndarray, target: float) -> float | None:
    """Find first crossing of y_vals above target in increasing x_vals order."""
    if y_vals[0] > target:
        return 0.0
    for i in range(len(x_vals) - 1):
        if y_vals[i] <= target < y_vals[i + 1]:
            frac = (target - y_vals[i]) / max(y_vals[i + 1] - y_vals[i], 1e-12)
            return float(x_vals[i] + frac * (x_vals[i + 1] - x_vals[i]))
    return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--n-seeds", type=int, default=10)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bundle = load_frozen_bundle()
    rad = Port1Radiometry("Diel_5050")
    configs = get_v3_target_configs()

    # Part 0: Grid refinement & Etalon leakage audit
    audit = run_grid_refinement_and_etalon_audit(bundle, rad, configs)
    pd.DataFrame(audit["rf_etalon_suppression"]).to_csv(OUT_DIR / "m2_rf_etalon_suppression.csv", index=False)
    print(f"V3-M2 2x grid refinement max |dr_hat| = {audit['max_grid_refinement_diff']:.3e}")

    tasks = []
    # Part 1A: Systematic global wavelength offset (+0.5..+20 pm) under zero_coupled & C3_free_closedPZT
    for cfg_name in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
        wls = configs[cfg_name]
        for pm in WL_SYS_PM:
            tasks.append({
                "study": "wl_sys",
                "config": cfg_name,
                "wavelengths_nm": wls,
                "pert_mode": "zero_coupled",
                "param_label": f"{pm:g}pm",
                "param_value": float(pm),
                "wl_offset_nm": float(pm) * 1e-3,
                "true_dl_nm": 0.05,
                "true_lineshape": "Gaussian",
                "solver_lineshape": "Gaussian",
                "dz_arm_um": 1.5,
                "delta_T_K": 0.25,
                "seed": 0,
            })
            if pm > 0.0:
                for s in range(args.n_seeds):
                    tasks.append({
                        "study": "wl_sys",
                        "config": cfg_name,
                        "wavelengths_nm": wls,
                        "pert_mode": "C3_free_closedPZT",
                        "param_label": f"{pm:g}pm",
                        "param_value": float(pm),
                        "wl_offset_nm": float(pm) * 1e-3,
                        "true_dl_nm": 0.05,
                        "true_lineshape": "Gaussian",
                        "solver_lineshape": "Gaussian",
                        "seed": s,
                    })

        # Part 1B: Independent per-channel random wavelength RMS (0.5..20 pm, n=10 paired unit normals)
        for s in range(args.n_seeds):
            rng_wl = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 3100, s]))
            unit_z = rng_wl.normal(0.0, 1.0, len(wls))
            for pm_rms in WL_RAND_PM:
                off_nm = (pm_rms * 1e-3 * unit_z).tolist()
                for pm_mode in ("zero_coupled", "C3_free_closedPZT"):
                    t_item = {
                        "study": "wl_rand",
                        "config": cfg_name,
                        "wavelengths_nm": wls,
                        "pert_mode": pm_mode,
                        "param_label": f"{pm_rms:g}pm_rms",
                        "param_value": float(pm_rms),
                        "wl_offset_nm": off_nm,
                        "true_dl_nm": 0.05,
                        "true_lineshape": "Gaussian",
                        "solver_lineshape": "Gaussian",
                        "seed": s,
                    }
                    if pm_mode == "zero_coupled":
                        t_item["dz_arm_um"] = 1.5
                        t_item["delta_T_K"] = 0.25
                    tasks.append(t_item)

        # Part 2: Linewidth mismatch sweep (0.035..0.080 nm vs nominal 0.050 nm solver)
        for dl in LW_SWEEP_NM:
            tasks.append({
                "study": "lw_mismatch",
                "config": cfg_name,
                "wavelengths_nm": wls,
                "pert_mode": "zero_coupled",
                "param_label": f"{dl:.3f}nm",
                "param_value": float(dl),
                "wl_offset_nm": 0.0,
                "true_dl_nm": float(dl),
                "true_lineshape": "Gaussian",
                "solver_lineshape": "Gaussian",
                "dz_arm_um": 1.5,
                "delta_T_K": 0.25,
                "seed": 0,
            })
            for s in range(args.n_seeds):
                tasks.append({
                    "study": "lw_mismatch",
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "pert_mode": "C3_free_closedPZT",
                    "param_label": f"{dl:.3f}nm",
                    "param_value": float(dl),
                    "wl_offset_nm": 0.0,
                    "true_dl_nm": float(dl),
                    "true_lineshape": "Gaussian",
                    "solver_lineshape": "Gaussian",
                    "seed": s,
                })

        # Part 3: Non-Gaussian lineshape mismatch (dT in {0, 0.25, 0.5}) + adapted solver verification
        for ls in LINESHAPES_4:
            for dT in DT_LINESHAPE:
                tasks.append({
                    "study": "lineshape_mismatch",
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "pert_mode": "zero_coupled",
                    "param_label": f"{ls}|dT{dT:.2f}",
                    "param_value": float(dT),
                    "wl_offset_nm": 0.0,
                    "true_dl_nm": 0.05,
                    "true_lineshape": ls,
                    "solver_lineshape": "Gaussian",
                    "dz_arm_um": 2.5,
                    "delta_T_K": float(dT),
                    "seed": 0,
                })
            if ls != "Gaussian":
                solv_list = ["Lorentzian", "Lorentzian_win25"] if ls == "Lorentzian" else [ls]
                for solv_ls in solv_list:
                    tasks.append({
                        "study": "lineshape_adapted",
                        "config": cfg_name,
                        "wavelengths_nm": wls,
                        "pert_mode": "zero_coupled",
                        "param_label": f"{ls}|dT0.25|{solv_ls}",
                        "param_value": 0.25,
                        "wl_offset_nm": 0.0,
                        "true_dl_nm": 0.05,
                        "true_lineshape": ls,
                        "solver_lineshape": solv_ls,
                        "dz_arm_um": 2.5,
                        "delta_T_K": 0.25,
                        "seed": 0,
                    })

    print(f"Launching {len(tasks)} V3-M2 tolerance & lineshape 8P blind tasks across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        rows = list(pool.map(_run_m2_task, tasks, chunksize=4))

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "m2_tolerance_all_cases.csv", index=False)

    # Summarize grouped stats + interpolate wavelength redlines (|dL0| <= 0.1 nm and <= 0.5 nm)
    groups = []
    for (study, cfg, pert, lbl, val, tls, sls), grp in df.groupby(
        ["study", "config", "pert_mode", "param_label", "param_value", "true_lineshape", "solver_lineshape"], sort=False
    ):
        n = int(len(grp))
        k_s = int(grp["strict_pass"].sum())
        k_g = int(grp["geom_pass"].sum())
        groups.append({
            "study": study,
            "config": cfg,
            "pert_mode": pert,
            "param_label": lbl,
            "param_value": float(val),
            "true_lineshape": tls,
            "solver_lineshape": sls,
            "n": n,
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_max_nm": float(grp["abs_gap_nm"].max()),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "max_film_median_nm": float(grp["max_film_abs_err_nm"].median()),
            "dz_arm_abs_median_nm": float(grp["abs_dz_arm_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "strict_pass_rate": float(k_s / n),
            "strict_wilson_95": list(wilson_ci_95(k_s, n)),
            "geom_pass_rate": float(k_g / n),
            "geom_wilson_95": list(wilson_ci_95(k_g, n)),
            "wls_converged_rate": float(grp["wls_success"].mean()),
        })

    df_g = pd.DataFrame(groups)
    wl_redlines = {}
    for study in ("wl_sys", "wl_rand"):
        for cfg in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
            sub = df_g[(df_g["study"] == study) & (df_g["config"] == cfg) & (df_g["pert_mode"] == "zero_coupled")].sort_values("param_value")
            xs = sub["param_value"].to_numpy()
            ys = sub["gap_abs_median_nm"].to_numpy()
            wl_redlines[f"{study}|{cfg}|zero_coupled"] = {
                "pm_for_dL_0p1nm": _interp_redline_pm(xs, ys, 0.1),
                "pm_for_dL_0p5nm": _interp_redline_pm(xs, ys, 0.5),
            }

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "total_tasks": len(tasks),
        "audit": {k: v for k, v in audit.items() if k != "rf_etalon_suppression"},
        "wavelength_redlines_pm": wl_redlines,
        "groups": groups,
    }
    atomic_json(OUT_DIR / "m2_tolerance_summary.json", summary)
    print(f"V3-M2 completed in {summary['elapsed_s']:.2f} s.")
    print("Wavelength redlines (pm):", wl_redlines)


if __name__ == "__main__":
    main()
