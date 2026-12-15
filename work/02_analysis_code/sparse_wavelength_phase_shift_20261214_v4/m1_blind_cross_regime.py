"""Module V4-M1: Cross-cavity / cross-film / cross-tilt strictly blind 8P benchmark & 2x2 prior/floor ablation."""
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
    PARAM_COLS_7P,
    PARAM_COLS_8P,
    STRICT_LIMITS_7P,
    UNIT_TO_REPORT_7P,
    Port1Radiometry,
    atomic_json,
    file_sha256,
    get_v3_target_configs,
    load_frozen_bundle,
    score_params_v4,
    snapshot_frozen_inputs_v4,
    wilson_ci_95,
)

BLIND_TRUTH_SEED = 2026121401
PRIOR_UNBIASED_SEED = 2026121402
PRIOR_BIASED_SEED = 2026121403

BAND_SPECS = (
    ("short_50um", 50.0, (40.0, 60.0)),
    ("mid_100um", 100.0, (90.0, 110.0)),
    ("long_500um", 500.0, (490.0, 510.0)),
)


def generate_and_seal_blind_dataset(configs: dict[str, list[float]], geometry: dict, rad: Port1Radiometry) -> dict:
    """Generate 30 independent non-nominal cases across 50/100/500 um, seal truth hashes before solving."""
    truth_cases = []
    obs_records = {
        "case_id": [],
        "config": [],
        "regime_band": [],
        "L_win_um": [],
        "gap_bounds_um": [],
        "dz_bounds_um": [],
        "wave_nm": [],
        "r_hat_re": [],
        "r_hat_im": [],
        "sigma_r": [],
        "prior_unbiased_nm": [],
        "prior_biased_nm": [],
        "saturation_count": [],
        "rf_ohm": [],
        "sigma_tia_e": [],
    }

    case_id = 0
    for band_name, l_win, gap_bounds in BAND_SPECS:
        for _ in range(10):
            rng_t = np.random.default_rng(np.random.SeedSequence([BLIND_TRUTH_SEED, case_id]))
            side = float(rng_t.choice((-1.0, 1.0)))
            offset_um = float(rng_t.uniform(2.0, 8.0))
            l_true = l_win + side * offset_um
            bx = float(rng_t.uniform(-0.015, 0.015))
            by = float(rng_t.uniform(-0.015, 0.015))
            hsq = float(rng_t.uniform(22.0, 38.0))
            pss = float(rng_t.uniform(5.5, 16.0))
            soc = float(rng_t.uniform(32.0, 48.0))
            tio2 = float(rng_t.uniform(32.0, 48.0))
            dz_arm = float(rng_t.uniform(-6.0, 6.0))
            dT = float(rng_t.uniform(-0.5, 0.5))

            theta_true = np.array([l_true, bx, by, hsq, pss, soc, tio2, dz_arm], dtype=float)

            rng_pu = np.random.default_rng(np.random.SeedSequence([PRIOR_UNBIASED_SEED, case_id]))
            prior_u = theta_true[3:7] + rng_pu.normal(0.0, 0.5, 4)

            rng_pb = np.random.default_rng(np.random.SeedSequence([PRIOR_BIASED_SEED, case_id]))
            bias_signs = rng_pb.choice((-1.0, 1.0), size=4)
            bias_sys_nm = 0.30 * bias_signs
            prior_b = theta_true[3:7] + bias_sys_nm + rng_pb.normal(0.0, 0.40, 4)

            truth_cases.append({
                "case_id": case_id,
                "regime_band": band_name,
                "L_win_um": l_win,
                "gap_bounds_um": list(gap_bounds),
                "dz_bounds_um": [-10.0, 10.0],
                "theta_true": theta_true.tolist(),
                "delta_T_K": dT,
                "prior_unbiased_nm": prior_u.tolist(),
                "prior_biased_nm": prior_b.tolist(),
                "prior_bias_sys_nm": bias_sys_nm.tolist(),
            })

            for cfg_name in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
                w = np.asarray(configs[cfg_name], dtype=float)
                acq = simulate_pzt_acquisition_v4(
                    w,
                    theta_true,
                    geometry,
                    rad,
                    t_total_s=1.0,
                    budget_mode="equal_total_power",
                    seed=1000 + case_id,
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
                    delta_T_K=dT,
                    use_spectral_integral=True,
                )
                obs_records["case_id"].append(case_id)
                obs_records["config"].append(cfg_name)
                obs_records["regime_band"].append(band_name)
                obs_records["L_win_um"].append(l_win)
                obs_records["gap_bounds_um"].append(list(gap_bounds))
                obs_records["dz_bounds_um"].append([-10.0, 10.0])
                obs_records["wave_nm"].append(w)
                obs_records["r_hat_re"].append(acq["r_hat"].real)
                obs_records["r_hat_im"].append(acq["r_hat"].imag)
                obs_records["sigma_r"].append(acq["sigma_r"])
                obs_records["prior_unbiased_nm"].append(prior_u)
                obs_records["prior_biased_nm"].append(prior_b)
                obs_records["saturation_count"].append(acq["saturation_count"])
                obs_records["rf_ohm"].append(acq["circuit"]["rf_ohm"])
                obs_records["sigma_tia_e"].append(acq["circuit"]["sigma_tia_e"])

            case_id += 1

    truth_path = OUT_DIR_V4 / "blind_truth_table.json"
    obs_path = OUT_DIR_V4 / "blind_observations.npz"
    seal_path = OUT_DIR_V4 / "blind_truth_sealed_hashes.json"

    atomic_json(truth_path, {"blind_truth_seed": BLIND_TRUTH_SEED, "n_cases": len(truth_cases), "cases": truth_cases})
    np.savez_compressed(
        obs_path,
        case_id=np.asarray(obs_records["case_id"], dtype=int),
        config=np.asarray(obs_records["config"]),
        regime_band=np.asarray(obs_records["regime_band"]),
        L_win_um=np.asarray(obs_records["L_win_um"], dtype=float),
        gap_bounds_um=np.asarray(obs_records["gap_bounds_um"], dtype=float),
        dz_bounds_um=np.asarray(obs_records["dz_bounds_um"], dtype=float),
        wave_nm=np.asarray(obs_records["wave_nm"], dtype=float),
        r_hat_re=np.asarray(obs_records["r_hat_re"], dtype=float),
        r_hat_im=np.asarray(obs_records["r_hat_im"], dtype=float),
        sigma_r=np.asarray(obs_records["sigma_r"], dtype=float),
        prior_unbiased_nm=np.asarray(obs_records["prior_unbiased_nm"], dtype=float),
        prior_biased_nm=np.asarray(obs_records["prior_biased_nm"], dtype=float),
        saturation_count=np.asarray(obs_records["saturation_count"], dtype=int),
        rf_ohm=np.asarray(obs_records["rf_ohm"], dtype=float),
        sigma_tia_e=np.asarray(obs_records["sigma_tia_e"], dtype=float),
    )

    seal_obj = {
        "sealed_before_solve": True,
        "blind_truth_seed": BLIND_TRUTH_SEED,
        "prior_unbiased_seed": PRIOR_UNBIASED_SEED,
        "prior_biased_seed": PRIOR_BIASED_SEED,
        "blind_truth_table_sha256": file_sha256(truth_path),
        "blind_observations_npz_sha256": file_sha256(obs_path),
        "n_cases": len(truth_cases),
        "n_blind_observations": len(obs_records["case_id"]),
    }
    atomic_json(seal_path, seal_obj)
    return seal_obj


_W_GEOM = None


def _init_worker() -> None:
    global _W_GEOM
    _W_GEOM = load_frozen_bundle()["geometry"]


def _solve_one_blind(item: dict) -> dict:
    """Strictly blind worker: receives ONLY observation fields from blind_observations.npz."""
    sol = solve_blind_sparse_8p_v4(
        item["wave_nm"],
        item["r_hat"],
        item["sigma_r"],
        _W_GEOM,
        gap_bounds_um=tuple(item["gap_bounds_um"]),
        dz_bounds_um=tuple(item["dz_bounds_um"]),
        linewidth_fwhm_nm=0.05,
        lineshape_model="Gaussian",
        film_prior_unbiased_nm=item["prior_unbiased_nm"],
        film_prior_biased_nm=item["prior_biased_nm"],
        film_prior_sigma_nm=0.5,
        run_a01=True,
        run_a10=True,
        run_a11=True,
        run_a11_biased=True,
    )
    return {
        "obs_idx": item["obs_idx"],
        "case_id": item["case_id"],
        "config": item["config"],
        "sol": sol,
    }


def _disagree_7p(th_a: np.ndarray, th_b: np.ndarray) -> float:
    return float(np.max(np.abs((th_a[:7] - th_b[:7]) * UNIT_TO_REPORT_7P / STRICT_LIMITS_7P)))


def _summarize_group(grp: pd.DataFrame, cfg: str, band: str, reg: str) -> dict:
    n = int(len(grp))
    k_s = int(grp["strict_pass"].sum())
    k_g = int(grp["geom_pass"].sum())
    k_l = int(grp["legacy_pass"].sum())
    k_fp = int(grp["fts_style_accept_primary_vs_ols"].sum())
    k_fw = int(grp["fts_style_accept_wls_vs_ols"].sum())
    return {
        "config": cfg,
        "regime_band": band,
        "regime": reg,
        "n": n,
        "solver_converged_rate": float(grp["solver_success"].mean()),
        "fallback_rate": float(grp["solver_used_fallback"].mean()),
        "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
        "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
        "gap_abs_max_nm": float(grp["abs_gap_nm"].max()),
        "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
        "PSS_abs_q95_nm": float(np.quantile(grp["abs_PSS_nm"], 0.95)),
        "dz_arm_abs_median_nm": float(grp["abs_dz_arm_nm"].median()),
        "dz_arm_abs_q95_nm": float(np.quantile(grp["abs_dz_arm_nm"], 0.95)),
        "fringe_skip_rate": float(grp["fringe_skip"].mean()),
        "boundary_hit_rate": float(grp["boundary_hit"].mean()),
        "gap_bound_hit_rate": float(grp["gap_bound_hit"].mean()),
        "dz_arm_bound_hit_rate": float(grp["dz_arm_bound_hit"].mean()),
        "strict_pass_count": k_s,
        "strict_pass_rate": float(k_s / n),
        "strict_wilson_95": list(wilson_ci_95(k_s, n)),
        "geom_pass_count": k_g,
        "geom_pass_rate": float(k_g / n),
        "geom_wilson_95": list(wilson_ci_95(k_g, n)),
        "legacy_pass_rate": float(k_l / n),
        "fts_accept_primary_vs_ols_rate": float(k_fp / n),
        "fts_accept_primary_vs_ols_wilson_95": list(wilson_ci_95(k_fp, n)),
        "fts_accept_wls_vs_ols_rate": float(k_fw / n),
        "fts_accept_wls_vs_ols_wilson_95": list(wilson_ci_95(k_fw, n)),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR_V4.mkdir(parents=True, exist_ok=True)
    frozen_digests = snapshot_frozen_inputs_v4(OUT_DIR_V4 / "frozen_input_hashes.json")
    print(f"Snapshotted {len(frozen_digests)} frozen input SHA-256 hashes.")

    bundle = load_frozen_bundle()
    rad = Port1Radiometry("Diel_5050")
    configs = get_v3_target_configs()

    # Step 1: Generate & cryptographically seal blind truth + observations
    seal_info = generate_and_seal_blind_dataset(configs, bundle["geometry"], rad)
    print(
        f"Sealed {seal_info['n_cases']} blind non-nominal cases "
        f"({seal_info['n_blind_observations']} obs); truth SHA={seal_info['blind_truth_table_sha256'][:12]}..."
    )

    # Step 2: Load ONLY blind_observations.npz for solving
    obs_npz = np.load(OUT_DIR_V4 / "blind_observations.npz", allow_pickle=False)
    blind_items = []
    n_obs = len(obs_npz["case_id"])
    for idx in range(n_obs):
        blind_items.append({
            "obs_idx": idx,
            "case_id": int(obs_npz["case_id"][idx]),
            "config": str(obs_npz["config"][idx]),
            "wave_nm": obs_npz["wave_nm"][idx].copy(),
            "r_hat": obs_npz["r_hat_re"][idx] + 1j * obs_npz["r_hat_im"][idx],
            "sigma_r": obs_npz["sigma_r"][idx].copy(),
            "gap_bounds_um": obs_npz["gap_bounds_um"][idx].tolist(),
            "dz_bounds_um": obs_npz["dz_bounds_um"][idx].tolist(),
            "prior_unbiased_nm": obs_npz["prior_unbiased_nm"][idx].copy(),
            "prior_biased_nm": obs_npz["prior_biased_nm"][idx].copy(),
        })

    print(f"Launching {len(blind_items)} strictly blind 8P solves (each with 2x2+biased+OLS) across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker) as pool:
        solved = list(pool.map(_solve_one_blind, blind_items, chunksize=2))

    # Step 3: Verify sealed hashes unchanged, then unseal truth ONLY for scoring
    seal_check = json.loads((OUT_DIR_V4 / "blind_truth_sealed_hashes.json").read_text(encoding="utf-8"))
    assert file_sha256(OUT_DIR_V4 / "blind_truth_table.json") == seal_check["blind_truth_table_sha256"]
    assert file_sha256(OUT_DIR_V4 / "blind_observations.npz") == seal_check["blind_observations_npz_sha256"]
    truth_data = json.loads((OUT_DIR_V4 / "blind_truth_table.json").read_text(encoding="utf-8"))
    truth_by_id = {c["case_id"]: c for c in truth_data["cases"]}

    est_cols = ("gap_um", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm", "dz_arm_um")
    rows = []
    for item in solved:
        idx = item["obs_idx"]
        cid = item["case_id"]
        cfg = item["config"]
        tr = truth_by_id[cid]
        theta_true = np.asarray(tr["theta_true"], dtype=float)
        gap_bounds = tuple(tr["gap_bounds_um"])
        dz_bounds = tuple(tr["dz_bounds_um"])
        sol = item["sol"]

        th_a00 = np.asarray(sol["theta_A00"], dtype=float)
        th_ols = np.asarray(sol["theta_OLS"], dtype=float)
        wls_vs_ols = _disagree_7p(th_a00, th_ols)

        for reg_name in ("A00", "A01", "A10", "A11", "A11_biased", "OLS"):
            th_est = np.asarray(sol[f"theta_{reg_name}"], dtype=float)
            conv_ok = bool(sol[f"{reg_name}_success"])
            status_code = int(sol[f"{reg_name}_status"])
            used_fb = bool(sol[f"{reg_name}_used_fallback"])
            res_val = float(sol[f"{reg_name}_residual"])
            sc = score_params_v4(th_est, theta_true, gap_bounds_um=gap_bounds, dz_bounds_um=dz_bounds)
            prim_vs_ols = _disagree_7p(th_est, th_ols)
            rows.append({
                "case_id": cid,
                "config": cfg,
                "regime_band": tr["regime_band"],
                "L_win_um": tr["L_win_um"],
                "regime": reg_name,
                "delta_T_K": tr["delta_T_K"],
                "saturation_count": int(obs_npz["saturation_count"][idx]),
                "rf_ohm": float(obs_npz["rf_ohm"][idx]),
                "sigma_tia_e": float(obs_npz["sigma_tia_e"][idx]),
                "solver_success": conv_ok,
                "solver_status": status_code,
                "solver_used_fallback": used_fb,
                "residual": res_val,
                "seconds": float(sol["seconds"]),
                "prim_vs_ols_disagreement_max": prim_vs_ols,
                "wls_vs_ols_disagreement_max": wls_vs_ols,
                "fts_style_accept_primary_vs_ols": bool(sc["strict_pass"] and conv_ok and (prim_vs_ols <= 1.0)),
                "fts_style_accept_wls_vs_ols": bool(sc["strict_pass"] and conv_ok and (wls_vs_ols <= 1.0)),
                "boundary_hit": sc["boundary_hit"],
                "gap_bound_hit": sc["gap_bound_hit"],
                "dz_arm_bound_hit": sc["dz_arm_bound_hit"],
                "fringe_skip": sc["fringe_skip"],
                "strict_pass": sc["strict_pass"],
                "geom_pass": sc["geom_pass"],
                "legacy_pass": sc["legacy_pass"],
                **{f"true_{c}": float(theta_true[i]) for i, c in enumerate(est_cols)},
                **{f"est_{c}": float(th_est[i]) for i, c in enumerate(est_cols)},
                **{f"prior_unbiased_{nm}": float(tr["prior_unbiased_nm"][i]) for i, nm in enumerate(PARAM_COLS_7P[3:])},
                **{f"prior_biased_{nm}": float(tr["prior_biased_nm"][i]) for i, nm in enumerate(PARAM_COLS_7P[3:])},
                **{f"abs_{c}": float(sc["abs_error"][c]) for c in PARAM_COLS_8P},
                **{f"signed_{c}": float(sc["signed_error"][c]) for c in PARAM_COLS_8P},
            })

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR_V4 / "m1_blind_all_cases.csv", index=False)

    summaries_all = []
    summaries_by_band = []
    for cfg in ("FullUV_Eopt_K10", "Opt250_Dopt_K10"):
        for reg in ("A00", "A01", "A10", "A11", "A11_biased", "OLS"):
            sub_all = df[(df["config"] == cfg) & (df["regime"] == reg)]
            summaries_all.append(_summarize_group(sub_all, cfg, "ALL", reg))
            for band_name, _, _ in BAND_SPECS:
                sub_b = sub_all[sub_all["regime_band"] == band_name]
                summaries_by_band.append(_summarize_group(sub_b, cfg, band_name, reg))

    summary_obj = {
        "elapsed_s": time.perf_counter() - t0,
        "frozen_input_count": len(frozen_digests),
        "n_cases_total": 30,
        "n_cases_per_band": 10,
        "max_saturation_count": int(df["saturation_count"].max()),
        "blind_seal_verified": True,
        "overall_groups": summaries_all,
        "by_band_groups": summaries_by_band,
    }
    atomic_json(OUT_DIR_V4 / "m1_blind_summary.json", summary_obj)

    print(f"V4-M1 completed in {summary_obj['elapsed_s']:.2f} s; max_sat={summary_obj['max_saturation_count']}")
    print("=== Overall (n=30) ===")
    for g in summaries_all:
        if g["regime"] == "OLS":
            continue
        print(
            f"  {g['config']:15s} | {g['regime']:10s} | med_dL={g['gap_abs_median_nm']:.3f} "
            f"skip={g['fringe_skip_rate']*100:4.1f}% geom={g['geom_pass_rate']*100:5.1f}% "
            f"strict={g['strict_pass_rate']*100:5.1f}% fts_p={g['fts_accept_primary_vs_ols_rate']*100:5.1f}% "
            f"conv={g['solver_converged_rate']*100:5.1f}%"
        )
    print("=== By Cavity Band (n=10 each) [A00 vs A11] ===")
    for g in summaries_by_band:
        if g["regime"] in ("A00", "A11", "A11_biased"):
            print(
                f"  {g['config']:15s} | {g['regime_band']:10s} | {g['regime']:10s} | "
                f"med_dL={g['gap_abs_median_nm']:.3f} skip={g['fringe_skip_rate']*100:4.1f}% "
                f"geom={g['geom_pass_rate']*100:5.1f}% strict={g['strict_pass_rate']*100:5.1f}%"
            )


if __name__ == "__main__":
    main()
