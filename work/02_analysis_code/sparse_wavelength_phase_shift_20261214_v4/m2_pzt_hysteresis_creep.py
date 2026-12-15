"""Module V4-M2: Non-ideal PZT quadratic hysteresis, logarithmic creep, and wavelength-shift combined stress."""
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

from blind_solver_v4 import simulate_pzt_acquisition_v4, solve_blind_sparse_8p_v4
from common_baseline_v4 import (
    OUT_DIR_V4,
    PARAM_COLS_8P,
    STRICT_LIMITS_7P,
    UNIT_TO_REPORT_7P,
    Port1Radiometry,
    atomic_json,
    get_v3_target_configs,
    load_frozen_bundle,
    score_params_v4,
    wilson_ci_95,
)

HYST_LEVELS = (0.002, 0.005, 0.010, 0.020)
CREEP_LEVELS_NM = (0.2, 0.5, 1.0, 2.0)
COMBINED_WL_PM = (-2.0, -1.0, 0.0, 1.0, 2.0)

_W_BUNDLE = None
_W_RAD = None


def _init_worker() -> None:
    global _W_BUNDLE, _W_RAD
    _W_BUNDLE = load_frozen_bundle()
    _W_RAD = Port1Radiometry("Diel_5050")


def _disagree_7p(th_a: np.ndarray, th_b: np.ndarray) -> float:
    return float(np.max(np.abs((th_a[:7] - th_b[:7]) * UNIT_TO_REPORT_7P / STRICT_LIMITS_7P)))


def _run_m2_task(task: dict) -> dict:
    geometry = _W_BUNDLE["geometry"]
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    theta_true = np.asarray(task["theta_true"], dtype=float)
    prior_u = np.asarray(task["prior_unbiased_nm"], dtype=float)
    gap_bounds = tuple(task["gap_bounds_um"])
    dz_bounds = tuple(task["dz_bounds_um"])
    cid = int(task["case_id"])
    full_coupled = bool(task["full_coupled"])

    sim_kw = (
        dict(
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
        if full_coupled
        else dict(
            zero_noise=True,
            pzt_scale_err=0.0,
            pzt_jitter_nm=0.0,
            lamp_fluct_rms=0.0,
            use_monitor=False,
            b1b_tier=0,
            e2_tier=0,
            b3_tier=0,
            d1_tier=0,
            b2_tier=0,
        )
    )

    acq = simulate_pzt_acquisition_v4(
        w,
        theta_true,
        geometry,
        _W_RAD,
        t_total_s=1.0,
        budget_mode="equal_total_power",
        seed=1000 + cid,
        pzt_hyst_rel=float(task["hyst_rel"]),
        pzt_creep_nm=float(task["creep_nm"]),
        wl_offset_nm=float(task["wl_offset_pm"]) * 1e-3,
        linewidth_fwhm_nm=0.05,
        lineshape="Gaussian",
        include_rf_top=True,
        r_top_mode="diel_ar_0p5pct",
        delta_T_K=float(task["delta_T_K"]),
        use_spectral_integral=True,
        **sim_kw,
    )

    sol = solve_blind_sparse_8p_v4(
        w,
        acq["r_hat"],
        acq["sigma_r"],
        geometry,
        gap_bounds_um=gap_bounds,
        dz_bounds_um=dz_bounds,
        linewidth_fwhm_nm=0.05,
        lineshape_model="Gaussian",
        film_prior_unbiased_nm=prior_u if full_coupled else None,
        film_prior_biased_nm=None,
        film_prior_sigma_nm=0.5,
        run_a01=False,
        run_a10=False,
        run_a11=full_coupled,
        run_a11_biased=False,
    )

    th_a00 = np.asarray(sol["theta_A00"], dtype=float)
    th_ols = np.asarray(sol["theta_OLS"], dtype=float)
    wls_vs_ols = _disagree_7p(th_a00, th_ols)

    reg_list = ["A00", "A11"] if full_coupled else ["A00"]
    rows = []
    for reg_name in reg_list:
        th_est = np.asarray(sol[f"theta_{reg_name}"], dtype=float)
        conv_ok = bool(sol[f"{reg_name}_success"])
        sc = score_params_v4(th_est, theta_true, gap_bounds_um=gap_bounds, dz_bounds_um=dz_bounds)
        prim_vs_ols = _disagree_7p(th_est, th_ols)
        max_film = max(sc["abs_error"][c] for c in ("HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm"))
        rows.append({
            "study": task["study"],
            "config": task["config"],
            "pert_mode": "full_coupled" if full_coupled else "zero_coupled",
            "regime": reg_name,
            "case_id": cid,
            "param_label": task["param_label"],
            "hyst_rel": float(task["hyst_rel"]),
            "creep_nm": float(task["creep_nm"]),
            "wl_offset_pm": float(task["wl_offset_pm"]),
            "saturation_count": int(acq["saturation_count"]),
            "solver_success": conv_ok,
            "solver_status": int(sol[f"{reg_name}_status"]),
            "solver_used_fallback": bool(sol[f"{reg_name}_used_fallback"]),
            "prim_vs_ols_disagreement_max": prim_vs_ols,
            "wls_vs_ols_disagreement_max": wls_vs_ols,
            "fts_style_accept_primary_vs_ols": bool(sc["strict_pass"] and conv_ok and (prim_vs_ols <= 1.0)),
            "boundary_hit": sc["boundary_hit"],
            "dz_arm_bound_hit": sc["dz_arm_bound_hit"],
            "fringe_skip": sc["fringe_skip"],
            "strict_pass": sc["strict_pass"],
            "geom_pass": sc["geom_pass"],
            "legacy_pass": sc["legacy_pass"],
            "max_film_abs_err_nm": max_film,
            **{f"abs_{c}": float(sc["abs_error"][c]) for c in PARAM_COLS_8P},
            **{f"signed_{c}": float(sc["signed_error"][c]) for c in PARAM_COLS_8P},
        })
    return {"rows": rows}


def _interp_threshold(xs: np.ndarray, ys: np.ndarray, target: float, falling: bool = False) -> float | None:
    if not falling:
        if ys[0] > target:
            return 0.0
        for i in range(len(xs) - 1):
            if ys[i] <= target < ys[i + 1]:
                frac = (target - ys[i]) / max(ys[i + 1] - ys[i], 1e-12)
                return float(xs[i] + frac * (xs[i + 1] - xs[i]))
    else:
        if ys[0] < target:
            return 0.0
        for i in range(len(xs) - 1):
            if ys[i] >= target > ys[i + 1]:
                frac = (ys[i] - target) / max(ys[i] - ys[i + 1], 1e-12)
                return float(xs[i] + frac * (xs[i + 1] - xs[i]))
    return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    truth_path = OUT_DIR_V4 / "blind_truth_table.json"
    if not truth_path.exists():
        raise FileNotFoundError(f"Run m1_blind_cross_regime.py first to seal {truth_path}")
    truth_data = json.loads(truth_path.read_text(encoding="utf-8"))
    mid_cases = [c for c in truth_data["cases"] if c["regime_band"] == "mid_100um"]
    assert len(mid_cases) == 10, f"Expected 10 mid_100um cases, got {len(mid_cases)}"

    configs = get_v3_target_configs()
    tasks = []

    def add_cond(study: str, lbl: str, h_rel: float, c_nm: float, wl_pm: float, full_coupled: bool) -> None:
        for cfg_name in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
            wls = configs[cfg_name]
            for c in mid_cases:
                tasks.append({
                    "study": study,
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "case_id": c["case_id"],
                    "theta_true": c["theta_true"],
                    "prior_unbiased_nm": c["prior_unbiased_nm"],
                    "gap_bounds_um": c["gap_bounds_um"],
                    "dz_bounds_um": c["dz_bounds_um"],
                    "delta_T_K": c["delta_T_K"],
                    "param_label": lbl,
                    "hyst_rel": h_rel,
                    "creep_nm": c_nm,
                    "wl_offset_pm": wl_pm,
                    "full_coupled": full_coupled,
                })

    # 1) Baseline (h=0, c=0, wl=0)
    add_cond("baseline", "ideal_pzt", 0.0, 0.0, 0.0, True)
    add_cond("baseline", "ideal_pzt", 0.0, 0.0, 0.0, False)

    # 2) Quadratic hysteresis sweep
    for h in HYST_LEVELS:
        lbl = f"hyst_{h*100:.1f}pct"
        add_cond("hysteresis", lbl, h, 0.0, 0.0, True)
        add_cond("hysteresis", lbl, h, 0.0, 0.0, False)

    # 3) Logarithmic step-to-step creep sweep
    for c_nm in CREEP_LEVELS_NM:
        lbl = f"creep_{c_nm:.1f}nm"
        add_cond("creep", lbl, 0.0, c_nm, 0.0, True)
        add_cond("creep", lbl, 0.0, c_nm, 0.0, False)

    # 4) Combined stress: closed-loop hysteresis (0.2%) + creep (0.2 nm) + wl_sys (-2..+2 pm)
    for wl_pm in COMBINED_WL_PM:
        lbl = f"h0p2_c0p2_wl{wl_pm:+.0f}pm"
        add_cond("combined_stress", lbl, 0.002, 0.2, wl_pm, True)

    print(f"Launching {len(tasks)} V4-M2 PZT hysteresis/creep/combined tasks across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker) as pool:
        outputs = list(pool.map(_run_m2_task, tasks, chunksize=2))

    rows = [r for item in outputs for r in item["rows"]]
    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR_V4 / "m2_pzt_hysteresis_creep_cases.csv", index=False)

    groups = []
    for (study, cfg, pert, reg, lbl, h_val, c_val, wl_val), grp in df.groupby(
        ["study", "config", "pert_mode", "regime", "param_label", "hyst_rel", "creep_nm", "wl_offset_pm"],
        sort=False,
    ):
        n = int(len(grp))
        k_s = int(grp["strict_pass"].sum())
        k_g = int(grp["geom_pass"].sum())
        k_f = int(grp["fts_style_accept_primary_vs_ols"].sum())
        groups.append({
            "study": study,
            "config": cfg,
            "pert_mode": pert,
            "regime": reg,
            "param_label": lbl,
            "hyst_rel": float(h_val),
            "creep_nm": float(c_val),
            "wl_offset_pm": float(wl_val),
            "n": n,
            "solver_converged_rate": float(grp["solver_success"].mean()),
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
            "gap_abs_max_nm": float(grp["abs_gap_nm"].max()),
            "dz_arm_abs_median_nm": float(grp["abs_dz_arm_nm"].median()),
            "max_film_median_nm": float(grp["max_film_abs_err_nm"].median()),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "boundary_hit_rate": float(grp["boundary_hit"].mean()),
            "strict_pass_count": k_s,
            "strict_pass_rate": float(k_s / n),
            "strict_wilson_95": list(wilson_ci_95(k_s, n)),
            "geom_pass_count": k_g,
            "geom_pass_rate": float(k_g / n),
            "geom_wilson_95": list(wilson_ci_95(k_g, n)),
            "fts_accept_primary_vs_ols_rate": float(k_f / n),
        })

    df_g = pd.DataFrame(groups)
    redlines = {}
    for cfg in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
        for study, col_x in (("hysteresis", "hyst_rel"), ("creep", "creep_nm")):
            base_z = df_g[(df_g["study"] == "baseline") & (df_g["config"] == cfg) & (df_g["pert_mode"] == "zero_coupled")]
            sub_z = pd.concat([base_z, df_g[(df_g["study"] == study) & (df_g["config"] == cfg) & (df_g["pert_mode"] == "zero_coupled")]]).sort_values(col_x)
            xs_z = sub_z[col_x].to_numpy()
            redlines[f"{study}|{cfg}|zero_coupled"] = {
                "for_med_dL_0p5nm": _interp_threshold(xs_z, sub_z["gap_abs_median_nm"].to_numpy(), 0.5),
                "for_max_dL_1p0nm": _interp_threshold(xs_z, sub_z["gap_abs_max_nm"].to_numpy(), 1.0),
                "for_med_film_0p5nm": _interp_threshold(xs_z, sub_z["max_film_median_nm"].to_numpy(), 0.5),
            }
            base_f = df_g[(df_g["study"] == "baseline") & (df_g["config"] == cfg) & (df_g["pert_mode"] == "full_coupled") & (df_g["regime"] == "A11")]
            sub_f = pd.concat([base_f, df_g[(df_g["study"] == study) & (df_g["config"] == cfg) & (df_g["pert_mode"] == "full_coupled") & (df_g["regime"] == "A11")]]).sort_values(col_x)
            xs_f = sub_f[col_x].to_numpy()
            redlines[f"{study}|{cfg}|full_A11"] = {
                "for_geom_below_80pct": _interp_threshold(xs_f, sub_f["geom_pass_rate"].to_numpy(), 0.80, falling=True),
                "for_strict_below_50pct": _interp_threshold(xs_f, sub_f["strict_pass_rate"].to_numpy(), 0.50, falling=True),
                "for_med_dL_1p0nm": _interp_threshold(xs_f, sub_f["gap_abs_median_nm"].to_numpy(), 1.0),
            }

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "n_mid_cases": len(mid_cases),
        "total_tasks": len(tasks),
        "max_saturation_count": int(df["saturation_count"].max()),
        "redlines": redlines,
        "groups": groups,
    }
    atomic_json(OUT_DIR_V4 / "m2_pzt_hysteresis_creep_summary.json", summary)
    print(f"V4-M2 completed in {summary['elapsed_s']:.2f} s; max_sat={summary['max_saturation_count']}")
    for g in groups:
        if g["pert_mode"] == "full_coupled" and g["regime"] == "A11":
            print(
                f"  {g['study']:15s} | {g['config']:15s} | {g['param_label']:18s} | "
                f"med_dL={g['gap_abs_median_nm']:.3f} geom={g['geom_pass_rate']*100:4.0f}% "
                f"strict={g['strict_pass_rate']*100:4.0f}% skip={g['fringe_skip_rate']*100:4.0f}%"
            )


if __name__ == "__main__":
    main()
