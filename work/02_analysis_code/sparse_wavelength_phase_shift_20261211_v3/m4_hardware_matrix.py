"""Module V3-M4: NUV300_Dopt_K10 8P coupled MC benchmark and H1/H2/H3 prototype hardware decision matrix."""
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

_W_BUNDLE = None
_W_RAD = None


def _init_w() -> None:
    global _W_BUNDLE, _W_RAD
    _W_BUNDLE = load_frozen_bundle()
    _W_RAD = Port1Radiometry("Diel_5050")


def _run_nuv_task(task: dict) -> dict:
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
        budget_mode=task["budget_mode"],
        filter_bw_nm=0.05,
        eta_mono=task["eta_mono"],
        seed=seed,
        pzt_scale_err=0.002,
        pzt_jitter_nm=0.2,
        lamp_fluct_rms=task["rin_rms"],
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
            "route_tag": task["route_tag"],
            "config": "NUV300_Dopt_K10",
            "regime": reg_name,
            "seed": seed,
            "saturation_count": acq["saturation_count"],
            "solver_success": bool(conv_ok),
            "solver_status": int(status_code),
            "solver_used_fallback": bool(used_fb),
            "fts_style_accept_primary_vs_ols": bool(sc["strict_pass"] and conv_ok and (prim_vs_ols <= 1.0)),
            "fts_style_accept_wls_vs_ols": bool(sc["strict_pass"] and conv_ok and (wls_vs_ols <= 1.0)),
            "boundary_hit": sc["boundary_hit"],
            "fringe_skip": sc["fringe_skip"],
            "strict_pass": sc["strict_pass"],
            "geom_pass": sc["geom_pass"],
            "legacy_pass": sc["legacy_pass"],
            **{f"abs_{c}": sc["abs_error"][c] for c in PARAM_COLS_8P},
        })
    return {"rows": rows}


def _extract_group(groups: list[dict], **conds) -> dict:
    for g in groups:
        if all(g.get(k) == v for k, v in conds.items()):
            return g
    raise KeyError(f"Group not found for {conds}")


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
    w_nuv = configs["NUV300_Dopt_K10"]

    tasks = []
    for route_tag, b_mode, eta_val, t_s, rin_val in (
        ("H3_NUV300_H1_eta0p30_20s", "filtered_eq99x", 0.30, 20.0, 0.0015),
        ("H3_NUV300_H2_1s_RIN1p5_mon", "equal_total_power", 1.00, 1.0, 0.015),
    ):
        for s in range(args.n_seeds):
            tasks.append({
                "route_tag": route_tag,
                "wavelengths_nm": w_nuv,
                "budget_mode": b_mode,
                "eta_mono": eta_val,
                "t_total_s": t_s,
                "rin_rms": rin_val,
                "seed": s,
            })

    print(f"Launching {len(tasks)} NUV300_Dopt_K10 8P benchmark tasks across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        outputs = list(pool.map(_run_nuv_task, tasks, chunksize=2))

    df_nuv = pd.DataFrame([r for o in outputs for r in o["rows"]])
    df_nuv.to_csv(OUT_DIR / "m4_nuv300_cases.csv", index=False)

    nuv_groups = []
    for (rt, reg), grp in df_nuv.groupby(["route_tag", "regime"], sort=False):
        n = int(len(grp))
        k_s = int(grp["strict_pass"].sum())
        k_g = int(grp["geom_pass"].sum())
        k_fw = int(grp["fts_style_accept_wls_vs_ols"].sum())
        nuv_groups.append({
            "route_tag": rt,
            "config": "NUV300_Dopt_K10",
            "regime": reg,
            "n": n,
            "solver_converged_rate": float(grp["solver_success"].mean()),
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "strict_pass_rate": float(k_s / n),
            "strict_wilson_95": list(wilson_ci_95(k_s, n)),
            "geom_pass_rate": float(k_g / n),
            "geom_wilson_95": list(wilson_ci_95(k_g, n)),
            "legacy_pass_rate": float(grp["legacy_pass"].mean()),
            "fts_accept_wls_vs_ols_rate": float(k_fw / n),
        })

    # Load M1, M2, M3 summaries to assemble unified H1/H2/H3 matrix
    import json
    m1 = json.loads((OUT_DIR / "m1_h1_pareto_summary.json").read_text(encoding="utf-8"))
    m2 = json.loads((OUT_DIR / "m2_tolerance_summary.json").read_text(encoding="utf-8"))
    m3 = json.loads((OUT_DIR / "m3_h2_rin_speckle_summary.json").read_text(encoding="utf-8"))

    def make_row(route_id: str, desc: str, cfg: str, speed_s: float, g_c3: dict, g_c4: dict, wl_red: str, lw_red: str, notes: str) -> dict:
        return {
            "route_id": route_id,
            "hardware_architecture": desc,
            "config": cfg,
            "t_total_s": speed_s,
            "c3_free_gap_median_nm": g_c3["gap_abs_median_nm"],
            "c3_free_gap_q95_nm": g_c3["gap_abs_q95_nm"],
            "c3_free_geom_pass_rate": g_c3["geom_pass_rate"],
            "c3_free_geom_wilson_95": g_c3["geom_wilson_95"],
            "c4_prior_gap_median_nm": g_c4["gap_abs_median_nm"],
            "c4_prior_gap_q95_nm": g_c4["gap_abs_q95_nm"],
            "c4_prior_strict_pass_rate": g_c4["strict_pass_rate"],
            "c4_prior_strict_wilson_95": g_c4["strict_wilson_95"],
            "c4_prior_fts_wls_accept_rate": g_c4["fts_accept_wls_vs_ols_rate"],
            "c4_prior_legacy_pass_rate": g_c4["legacy_pass_rate"],
            "fringe_skip_rate": max(g_c3["fringe_skip_rate"], g_c4["fringe_skip_rate"]),
            "wl_sys_redline_pm": wl_red,
            "linewidth_redline": lw_red,
            "key_l3_risks": notes,
        }

    matrix = [
        make_row(
            "H1-FullUV-20s",
            "EQ-99X + 0.05 nm单色仪/滤波轮 (eta=0.30, 闭环PZT, 无散斑)",
            "FullUV_Eopt_K10", 20.0,
            _extract_group(m1["mc_groups"], config="FullUV_Eopt_K10", workpoint="eta0p30_T20s", regime="C3_free_closedPZT"),
            _extract_group(m1["mc_groups"], config="FullUV_Eopt_K10", workpoint="eta0p30_T20s", regime="C4_prior_closedPZT"),
            "sys <= 2.11 pm (|dL0|<=0.5nm) / 0.41 pm (<=0.1nm); rand <= 1.22 pm RMS",
            "geom: +-10% (0.045-0.055 nm); strict film: <= 2% (+-1 pm)",
            "需200-201 nm DUV透射与<2 pm波长标定; 单色仪三角形狭缝需匹配sinc^2包络; 读出噪声占96.0%方差",
        ),
        make_row(
            "H1-FullUV-5s",
            "EQ-99X + 0.05 nm单色仪/滤波轮 (eta=0.30, T=5s快测)",
            "FullUV_Eopt_K10", 5.0,
            _extract_group(m1["mc_groups"], config="FullUV_Eopt_K10", workpoint="eta0p30_T05s", regime="C3_free_closedPZT"),
            _extract_group(m1["mc_groups"], config="FullUV_Eopt_K10", workpoint="eta0p30_T05s", regime="C4_prior_closedPZT"),
            "同上 (CRLB 1sig_L0=0.0315 nm)",
            "同上",
            "200 nm步进单帧仅1.51e6 e-, 若eta降至0.15且1s则1sig_L0劣化至0.139 nm",
        ),
        make_row(
            "H2-FullUV-1s",
            "脉冲/可调窄带激光 (0.05 nm, 3.724 uW, RIN 1.5%+16-bit监测, 自由空间PD)",
            "FullUV_Eopt_K10", 1.0,
            _extract_group(m3["groups"], study="h2_pulse_rin", config="FullUV_Eopt_K10", condition="RIN_1.5pct_mon", regime="C3_free_closedPZT"),
            _extract_group(m3["groups"], study="h2_pulse_rin", config="FullUV_Eopt_K10", condition="RIN_1.5pct_mon", regime="C4_prior_closedPZT"),
            "sys <= 2.11 pm; rand <= 1.22 pm RMS",
            "geom: +-10%; strict film: <= 2% (且需真实线型包络定标)",
            "禁用未去散斑MMF(3%散斑几何率跌至80%); 须同步功率监测+自由空间PD或扰模; 须宽带脉冲谱展宽/OPO至0.05 nm",
        ),
        make_row(
            "H3a-Opt250-H1",
            "避DUV折中 Opt250 (>=289 nm) + EQ-99X单色仪 (eta=0.30, 20s)",
            "Opt250_Dopt_K10", 20.0,
            _extract_group(m1["mc_groups"], config="Opt250_Dopt_K10", workpoint="eta0p30_T20s", regime="C3_free_closedPZT"),
            _extract_group(m1["mc_groups"], config="Opt250_Dopt_K10", workpoint="eta0p30_T20s", regime="C4_prior_closedPZT"),
            "sys <= 1.97 pm (|dL0|<=0.5nm) / 0.40 pm (<=0.1nm); rand <= 3.22 pm RMS",
            "geom: +-30% (0.035-0.065 nm); strict film: <= 2%",
            "避开200 nm DUV镀膜与弱通量瓶颈; 597 nm处RF Etalon可见度0.4%-9.7%(视线型), 抗B1b略弱(geom 85%)",
        ),
        make_row(
            "H3b-Opt250-H2",
            "避DUV折中 Opt250 (>=289 nm) + 脉冲源 (1s, RIN 1.5%+监测, 自由空间PD)",
            "Opt250_Dopt_K10", 1.0,
            _extract_group(m3["groups"], study="h2_pulse_rin", config="Opt250_Dopt_K10", condition="RIN_1.5pct_mon", regime="C3_free_closedPZT"),
            _extract_group(m3["groups"], study="h2_pulse_rin", config="Opt250_Dopt_K10", condition="RIN_1.5pct_mon", regime="C4_prior_closedPZT"),
            "同H3a",
            "同H3a",
            "无需200 nm激光倍频; FTS口径OLS/WLS分歧拒收后严格通过率仍达50%; 需自由空间PD防散斑",
        ),
        make_row(
            "H3c-NUV300-H1",
            "低成本近紫外 NUV300 (>=302 nm) + EQ-99X单色仪 (eta=0.30, 20s)",
            "NUV300_Dopt_K10", 20.0,
            _extract_group(nuv_groups, route_tag="H3_NUV300_H1_eta0p30_20s", regime="C3_free_closedPZT"),
            _extract_group(nuv_groups, route_tag="H3_NUV300_H1_eta0p30_20s", regime="C4_prior_closedPZT"),
            "约 ~2 pm sys (按 dL0/L0 = dl/lam 比例外推)",
            "严苛膜厚需 <= 2% 线宽定标",
            "完全避开<300 nm UV光学件; 需核查无DUV锚点下的B1b膜厚先验依赖性",
        ),
        make_row(
            "H3d-NUV300-H2",
            "低成本近紫外 NUV300 (>=302 nm) + 脉冲源 (1s, RIN 1.5%+监测, 自由空间PD)",
            "NUV300_Dopt_K10", 1.0,
            _extract_group(nuv_groups, route_tag="H3_NUV300_H2_1s_RIN1p5_mon", regime="C3_free_closedPZT"),
            _extract_group(nuv_groups, route_tag="H3_NUV300_H2_1s_RIN1p5_mon", regime="C4_prior_closedPZT"),
            "约 ~2 pm sys",
            "严苛膜厚需 <= 2% 线宽定标",
            "可用商用Vis-NUV超连续谱/OPA覆盖; 须自由空间PD与同步监测",
        ),
    ]

    pd.DataFrame(matrix).to_csv(OUT_DIR / "m4_hardware_decision_matrix.csv", index=False)
    atomic_json(OUT_DIR / "m4_hardware_decision_matrix.json", {
        "elapsed_s": time.perf_counter() - t0,
        "nuv300_groups": nuv_groups,
        "decision_matrix": matrix,
    })
    print(f"V3-M4 completed in {time.perf_counter()-t0:.2f} s.")
    for row in matrix:
        print(
            f"  {row['route_id']:14s} | T={row['t_total_s']:4.0f}s | C3 geom={row['c3_free_geom_pass_rate']*100:3.0f}% "
            f"(med={row['c3_free_gap_median_nm']:.3f}, Q95={row['c3_free_gap_q95_nm']:.3f}) | "
            f"C4 strict={row['c4_prior_strict_pass_rate']*100:3.0f}% (FTS_wls={row['c4_prior_fts_wls_accept_rate']*100:3.0f}%)"
        )


if __name__ == "__main__":
    main()
