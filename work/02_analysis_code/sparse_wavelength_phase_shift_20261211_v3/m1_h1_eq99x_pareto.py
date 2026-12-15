"""Module V3-M1: Route H1 (EQ-99X + 0.05 nm monochromator/filter) CRLB scan and 8P coupled MC Pareto boundary."""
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
    PARAM_COLS_7P,
    PARAM_COLS_8P,
    Q_E,
    SCALE_8P,
    STRICT_LIMITS_7P,
    STRICT_LIMITS_8P,
    UNIT_TO_REPORT_7P,
    UNIT_TO_REPORT_8P,
    ComplexCavityModel8P,
    Port1Radiometry,
    atomic_json,
    detector_circuit_params,
    get_v3_target_configs,
    load_frozen_bundle,
    responsivity_a_per_w,
    score_params,
    snapshot_frozen_inputs,
    uv_si_qe,
    wilson_ci_95,
)
from lineshape_and_forward_v3 import MC_SEED_BASE, simulate_pzt_acquisition_v3, solve_blind_sparse_8p_v3

ETA_GRID = (1.0, 0.30, 0.15)
TIME_GRID = (1.0, 5.0, 20.0, 60.0)
MC_WORKPOINTS = (
    ("eta1p00_T20s", 1.00, 20.0),
    ("eta0p30_T20s", 0.30, 20.0),
    ("eta0p15_T20s", 0.15, 20.0),
    ("eta0p30_T05s", 0.30, 5.0),
)


def compute_complex_jacobians_8p(
    model: ComplexCavityModel8P,
    theta_8: np.ndarray,
    *,
    linewidth_fwhm_nm: float = 0.05,
    step: float = 1e-4,
) -> dict:
    x0 = np.asarray(theta_8, dtype=float) / SCALE_8P
    n_w = len(model.wave)
    n_p = len(x0)

    def eval_vec(x_scaled: np.ndarray) -> np.ndarray:
        rc = model.evaluate_complex(x_scaled * SCALE_8P, linewidth_fwhm_nm=linewidth_fwhm_nm)
        return np.concatenate([rc.real.T, rc.imag.T], axis=1)

    def build_j(h: float) -> np.ndarray:
        j_all = np.empty((n_w, 10, n_p), dtype=float)
        for p in range(n_p):
            d = np.zeros(n_p)
            d[p] = h
            j_all[:, :, p] = (eval_vec(x0 + d) - eval_vec(x0 - d)) / (2.0 * h)
        return j_all

    j_scaled = build_j(step)
    j_half = build_j(0.5 * step)
    flat_s = j_scaled.reshape(-1, n_p)
    flat_h = j_half.reshape(-1, n_p)
    max_rel_diff = float(np.max(np.linalg.norm(flat_s - flat_h, axis=0) / np.linalg.norm(flat_s, axis=0)))
    if max_rel_diff >= 1e-6:
        raise AssertionError(f"V3-M1 8P Jacobian step-halving failed: {max_rel_diff}")
    phys_per_scaled = SCALE_8P * UNIT_TO_REPORT_8P
    return {
        "j_scaled": j_scaled,
        "j_phys": j_scaled / phys_per_scaled[None, None, :],
        "max_rel_diff": max_rel_diff,
    }


def evaluate_crlb_point(
    rad: Port1Radiometry,
    model: ComplexCavityModel8P,
    j_phys: np.ndarray,
    theta_8: np.ndarray,
    wave_nm: np.ndarray,
    *,
    eta_mono: float,
    t_total_s: float,
    budget_mode: str = "filtered_eq99x",
) -> dict:
    k_ch = len(wave_nm)
    m_steps = 4
    dt_step = t_total_s / (k_ch * m_steps)
    pa_w, pb_w, c_inst_w = rad.channel_powers_W(
        wave_nm, budget_mode=budget_mode, filter_bw_nm=0.05, eta_mono=eta_mono
    )
    qe = uv_si_qe(wave_nm)
    resp = responsivity_a_per_w(wave_nm, qe)
    r_dc = model.evaluate_dc(theta_8[:7])
    rc = model.evaluate_complex(theta_8, linewidth_fwhm_nm=0.05)

    i_dc_A = resp[None, :] * (pa_w * r_dc + pb_w)
    i_ac_A = resp[None, :] * np.abs(c_inst_w * rc)
    i_peak = float(np.max(i_dc_A + i_ac_A) * 1.15)
    cir = detector_circuit_params("step", dt_step, 1.0, 24, max(i_peak, 1e-12))
    if cir["saturated"]:
        raise RuntimeError(f"CRLB detector saturated: {cir}")

    dark_e = 10e-12 * dt_step / Q_E
    read_var_e2 = float(cir["sigma_tia_e"] ** 2 + cir["sigma_adc_quant_e"] ** 2 + dark_e)
    shot_e = np.maximum(i_dc_A * (dt_step / Q_E), 0.0)
    z_ref_e = np.abs(c_inst_w) * resp[None, :] * (dt_step / Q_E)
    var_step_e2 = shot_e + read_var_e2
    read_frac = read_var_e2 / np.maximum(var_step_e2, 1e-30)

    var_r = (2.0 / m_steps) * var_step_e2 / np.maximum(z_ref_e ** 2, 1e-30)
    var_obs = np.concatenate([var_r.T, var_r.T], axis=1)
    f_per = np.einsum("wmp,wm,wmq->wpq", j_phys, 1.0 / var_obs, j_phys, optimize=True)
    f8 = np.sum(f_per, axis=0)
    f7 = f8[:7, :7]
    crlb8 = np.sqrt(np.diag(np.linalg.inv(f8)))
    crlb7 = np.sqrt(np.diag(np.linalg.inv(f7)))

    idx_min_e = int(np.argmin(np.min(shot_e, axis=0)))
    return {
        "eta_mono": float(eta_mono),
        "t_total_s": float(t_total_s),
        "dt_step_s": float(dt_step),
        "rf_ohm": float(cir["rf_ohm"]),
        "sigma_tia_e": float(cir["sigma_tia_e"]),
        "sigma_adc_quant_e": float(cir["sigma_adc_quant_e"]),
        "dark_e": float(dark_e),
        "read_var_e2": read_var_e2,
        "min_shot_e": float(np.min(shot_e)),
        "mean_shot_e": float(np.mean(shot_e)),
        "max_shot_e": float(np.max(shot_e)),
        "min_shot_wl_nm": float(wave_nm[idx_min_e]),
        "min_z_ref_e": float(np.min(z_ref_e)),
        "max_read_noise_frac": float(np.max(read_frac)),
        "mean_read_noise_frac": float(np.mean(read_frac)),
        "min_read_noise_frac": float(np.min(read_frac)),
        "crlb8_gap_nm": float(crlb8[0]),
        "crlb8_beta_x_deg": float(crlb8[1]),
        "crlb8_beta_y_deg": float(crlb8[2]),
        "crlb8_HSQ_nm": float(crlb8[3]),
        "crlb8_PSS_nm": float(crlb8[4]),
        "crlb8_SOC_nm": float(crlb8[5]),
        "crlb8_TiO2_nm": float(crlb8[6]),
        "crlb8_dz_arm_nm": float(crlb8[7]),
        "crlb7_gap_nm": float(crlb7[0]),
        "crlb7_PSS_nm": float(crlb7[4]),
    }


def run_crlb_scan(configs: dict[str, list[float]], bundle: dict, rad: Port1Radiometry) -> dict:
    theta_8 = np.append(bundle["theta_opt"], 0.0)
    rows = []
    inflection_summary = {}
    for cfg_name in ("FullUV_Eopt_K10", "Opt250_Dopt_K10", "NUV300_Dopt_K10"):
        w = np.asarray(configs[cfg_name], dtype=float)
        model = ComplexCavityModel8P(w, bundle["geometry"])
        ji = compute_complex_jacobians_8p(model, theta_8, linewidth_fwhm_nm=0.05)
        for eta in ETA_GRID:
            for t_tot in TIME_GRID:
                pt = evaluate_crlb_point(rad, model, ji["j_phys"], theta_8, w, eta_mono=eta, t_total_s=t_tot)
                rows.append({"config": cfg_name, **pt})

        # Find exact radiance/throughput multiplier where mean & weakest-channel readout variance == 50%
        mults = np.geomspace(1.0, 200.0, 81)
        mean_rfs = []
        max_rfs = []
        for m in mults:
            pt_m = evaluate_crlb_point(rad, model, ji["j_phys"], theta_8, w, eta_mono=float(m), t_total_s=20.0)
            mean_rfs.append(pt_m["mean_read_noise_frac"])
            max_rfs.append(pt_m["max_read_noise_frac"])
        mean_rfs_arr = np.asarray(mean_rfs)
        max_rfs_arr = np.asarray(max_rfs)
        mean_cross_mult = float(np.interp(0.5, mean_rfs_arr[::-1], mults[::-1]))
        weak_cross_mult = float(np.interp(0.5, max_rfs_arr[::-1], mults[::-1]))
        inflection_summary[cfg_name] = {
            "jacobian_step_halving_max_rel_diff": ji["max_rel_diff"],
            "eta1_20s_mean_read_frac": float(mean_rfs_arr[0]),
            "eta1_20s_weakest_wl_read_frac": float(max_rfs_arr[0]),
            "radiance_mult_for_50pct_mean_shot_20s": mean_cross_mult,
            "radiance_mult_for_50pct_weakest_shot_20s": weak_cross_mult,
        }
    return {"crlb_rows": rows, "readout_inflection": inflection_summary}


_W_BUNDLE = None
_W_RAD = None


def _init_worker() -> None:
    global _W_BUNDLE, _W_RAD
    _W_BUNDLE = load_frozen_bundle()
    _W_RAD = Port1Radiometry("Diel_5050")


def _run_one_mc_task(task: dict) -> dict:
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
        t_total_s=task["t_total_s"],
        budget_mode="filtered_eq99x",
        filter_bw_nm=0.05,
        eta_mono=task["eta_mono"],
        seed=seed,
        pzt_scale_err=0.002,
        pzt_jitter_nm=0.2,
        lamp_fluct_rms=0.0015,
        use_monitor=True,
        b1b_tier=1,
        e2_tier=1,
        b3_tier=1,
        d1_tier=1,
        b2_tier=1,
        linewidth_fwhm_nm=0.05,
        lineshape="Gaussian",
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
        include_floor_reweight_control=task["include_floor_control"],
    )

    th_wls = np.asarray(sol["theta_wls"])
    th_ols = np.asarray(sol["theta_ols"])
    th_map = np.asarray(sol["theta_map"])

    def _disagree(th_a: np.ndarray, th_b: np.ndarray) -> float:
        return float(np.max(np.abs((th_a[:7] - th_b[:7]) * UNIT_TO_REPORT_7P / STRICT_LIMITS_7P)))

    results = []
    variants = [
        ("C3_free_closedPZT", th_wls, sol["wls_success"], sol["wls_status"], sol["wls_used_fallback"]),
        ("C4_prior_closedPZT", th_map, sol["map_success"], sol["map_status"], sol["map_used_fallback"]),
        ("OLS_free_closedPZT", th_ols, sol["ols_success"], sol["ols_status"], sol["ols_used_fallback"]),
    ]
    if task["include_floor_control"]:
        th_fl = np.asarray(sol["theta_wls_floor001"])
        variants.append((
            "C3_floor001_closedPZT",
            th_fl,
            sol["wls_floor001_success"],
            sol["wls_floor001_status"],
            sol["wls_floor001_used_fallback"],
        ))

    wls_vs_ols_dis = _disagree(th_wls, th_ols)
    for reg_name, th_est, conv_ok, status_code, used_fb in variants:
        sc = score_params(th_est, theta_8_true)
        prim_vs_ols_dis = _disagree(th_est, th_ols)
        fts_accept_prim = bool(sc["strict_pass"] and conv_ok and (prim_vs_ols_dis <= 1.0))
        fts_accept_wls = bool(sc["strict_pass"] and conv_ok and (wls_vs_ols_dis <= 1.0))
        results.append({
            "config": task["config"],
            "workpoint": task["workpoint"],
            "eta_mono": task["eta_mono"],
            "t_total_s": task["t_total_s"],
            "regime": reg_name,
            "seed": seed,
            "dz_arm_true_um": dz_arm_um,
            "delta_T_K": delta_T_K,
            "saturation_count": acq["saturation_count"],
            "rf_ohm": acq["circuit"]["rf_ohm"],
            "sigma_tia_e": acq["circuit"]["sigma_tia_e"],
            "solver_success": bool(conv_ok),
            "solver_status": int(status_code),
            "solver_used_fallback": bool(used_fb),
            "wls_success": bool(sol["wls_success"]),
            "ols_success": bool(sol["ols_success"]),
            "map_success": bool(sol["map_success"]),
            "prim_vs_ols_disagreement_max": prim_vs_ols_dis,
            "wls_vs_ols_disagreement_max": wls_vs_ols_dis,
            "fts_style_accept_primary_vs_ols": fts_accept_prim,
            "fts_style_accept_wls_vs_ols": fts_accept_wls,
            "seconds": sol["seconds"],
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
    return {"rows": results}


def summarize_mc(df: pd.DataFrame) -> list[dict]:
    groups = []
    for (cfg, wp, reg), grp in df.groupby(["config", "workpoint", "regime"], sort=False):
        n = int(len(grp))
        k_strict = int(grp["strict_pass"].sum())
        k_geom = int(grp["geom_pass"].sum())
        k_leg = int(grp["legacy_pass"].sum())
        k_fts_p = int(grp["fts_style_accept_primary_vs_ols"].sum())
        k_fts_w = int(grp["fts_style_accept_wls_vs_ols"].sum())
        groups.append({
            "config": cfg,
            "workpoint": wp,
            "eta_mono": float(grp["eta_mono"].iloc[0]),
            "t_total_s": float(grp["t_total_s"].iloc[0]),
            "regime": reg,
            "n": n,
            "solver_converged_rate": float(grp["solver_success"].mean()),
            "fallback_rate": float(grp["solver_used_fallback"].mean()),
            "rf_ohm": float(grp["rf_ohm"].iloc[0]),
            "sigma_tia_e": float(grp["sigma_tia_e"].iloc[0]),
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "PSS_abs_q95_nm": float(np.quantile(grp["abs_PSS_nm"], 0.95)),
            "dz_arm_abs_median_nm": float(grp["abs_dz_arm_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "boundary_hit_rate": float(grp["boundary_hit"].mean()),
            "strict_pass_count": k_strict,
            "strict_pass_rate": float(k_strict / n),
            "strict_wilson_95": list(wilson_ci_95(k_strict, n)),
            "geom_pass_count": k_geom,
            "geom_pass_rate": float(k_geom / n),
            "geom_wilson_95": list(wilson_ci_95(k_geom, n)),
            "legacy_pass_rate": float(k_leg / n),
            "fts_accept_primary_vs_ols_rate": float(k_fts_p / n),
            "fts_accept_primary_vs_ols_wilson_95": list(wilson_ci_95(k_fts_p, n)),
            "fts_accept_wls_vs_ols_rate": float(k_fts_w / n),
            "fts_accept_wls_vs_ols_wilson_95": list(wilson_ci_95(k_fts_w, n)),
        })
    return groups


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--n-seeds", type=int, default=20)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frozen_digests = snapshot_frozen_inputs(OUT_DIR / "frozen_input_hashes.json")
    print(f"Snapshotted {len(frozen_digests)} frozen input SHA-256 hashes.")

    bundle = load_frozen_bundle()
    rad = Port1Radiometry("Diel_5050")
    configs = get_v3_target_configs()

    # 1) Linear CRLB scan
    crlb_res = run_crlb_scan(configs, bundle, rad)
    pd.DataFrame(crlb_res["crlb_rows"]).to_csv(OUT_DIR / "m1_h1_crlb_grid.csv", index=False)

    # 2) Full-factor 8P coupled nonlinear MC
    tasks = []
    for cfg_name in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
        wls = configs[cfg_name]
        for wp_name, eta_val, t_val in MC_WORKPOINTS:
            inc_floor = (wp_name == "eta0p30_T20s")
            for seed in range(args.n_seeds):
                tasks.append({
                    "config": cfg_name,
                    "wavelengths_nm": wls,
                    "workpoint": wp_name,
                    "eta_mono": eta_val,
                    "t_total_s": t_val,
                    "seed": seed,
                    "include_floor_control": inc_floor,
                })

    print(f"Launching {len(tasks)} V3-M1 H1 full-coupled 8P solves across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker) as pool:
        outputs = list(pool.map(_run_one_mc_task, tasks, chunksize=2))

    all_rows = [row for item in outputs for row in item["rows"]]
    df_mc = pd.DataFrame(all_rows)
    df_mc.to_csv(OUT_DIR / "m1_h1_mc_cases.csv", index=False)
    groups = summarize_mc(df_mc)

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "frozen_input_count": len(frozen_digests),
        "n_seeds": args.n_seeds,
        "total_solves": len(tasks),
        "max_saturation_count": int(df_mc["saturation_count"].max()),
        "readout_inflection": crlb_res["readout_inflection"],
        "crlb_grid": crlb_res["crlb_rows"],
        "mc_groups": groups,
    }
    atomic_json(OUT_DIR / "m1_h1_pareto_summary.json", summary)
    print(f"V3-M1 completed in {summary['elapsed_s']:.2f} s; max_sat={summary['max_saturation_count']}")
    for g in groups:
        if g["regime"] != "OLS_free_closedPZT":
            print(
                f"  {g['config']:15s} | {g['workpoint']:12s} | {g['regime']:22s} | "
                f"med_dL={g['gap_abs_median_nm']:.3f} Q95={g['gap_abs_q95_nm']:.3f} | "
                f"geom={g['geom_pass_rate']*100:3.0f}% | strict={g['strict_pass_rate']*100:3.0f}% | "
                f"fts_wls_acc={g['fts_accept_wls_vs_ols_rate']*100:3.0f}% | conv={g['solver_converged_rate']*100:3.0f}%"
            )


if __name__ == "__main__":
    main()
