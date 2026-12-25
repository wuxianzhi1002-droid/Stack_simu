"""Module B2: Narrowband SLM laser Etalon collapse, Mode 5a vs 5b head-to-head MC (n=20), HSQ control, and full decision matrix."""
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

from module_a3_sld_commercial_and_snr import SLD_4A_VISNIR_K10
from pmma_baseline import (
    OPT250_K10,
    OUT_DIR,
    PARAM_COLS_8P_PMMA,
    ComplexCavityModel8P_PMMA,
    ExtendedPort1Radiometry,
    atomic_json,
    c79_group_index,
    c79_refractive_index,
    lineshape_quadrature_grid,
    load_frozen_bundle,
    score_params_pmma,
    simulate_acquisition_pmma,
    solve_blind_sparse_8p_pmma,
    verify_frozen_inputs_all,
    wilson_ci_95,
)

B2_SEED_BASE = 2026121604

_W_GEOM = None
_W_RAD = None


def _init_w() -> None:
    global _W_GEOM, _W_RAD
    _W_GEOM = load_frozen_bundle()["geometry"]
    _W_RAD = ExtendedPort1Radiometry("Diel_5050")


def _draw_case(seed: int) -> tuple[np.ndarray, float, np.ndarray]:
    rng = np.random.default_rng(np.random.SeedSequence([B2_SEED_BASE, seed]))
    th8 = np.array([
        100.0 + float(rng.choice((-1.0, 1.0)) * rng.uniform(2.0, 8.0)),
        float(rng.uniform(-0.015, 0.015)),
        float(rng.uniform(-0.015, 0.015)),
        float(rng.uniform(24.0, 36.0)),
        float(rng.uniform(6.0, 15.0)),
        float(rng.uniform(33.0, 47.0)),
        float(rng.uniform(33.0, 47.0)),
        float(rng.uniform(-5.0, 5.0)),
    ], dtype=float)
    dT = float(rng.uniform(-0.5, 0.5))
    rng_p = np.random.default_rng(np.random.SeedSequence([B2_SEED_BASE, 99, seed]))
    prior_u = th8[3:7] + rng_p.normal(0.0, 0.5, 4)
    return th8, dT, prior_u


def _run_b2_task(task: dict) -> dict:
    seed = task["seed"]
    th8_true, dT, prior_u = _draw_case(seed)
    w = np.asarray(task["wavelengths_nm"], dtype=float)
    top_mat = task.get("top_material", "PMMA")
    dl_true = float(task["dl_true_nm"])
    dl_model = float(task["dl_model_nm"])
    ls_true = str(task.get("ls_true", "Gaussian"))
    ls_model = str(task.get("ls_model", "Gaussian"))

    acq = simulate_acquisition_pmma(
        w,
        th8_true,
        _W_GEOM,
        _W_RAD,
        top_material=top_mat,
        detector_type=task.get("detector_type", "uv_si_nir"),
        t_total_s=float(task["t_total_s"]),
        budget_mode=str(task["budget_mode"]),
        eta_mono=float(task["eta_mono"]),
        power_mult=float(task.get("power_mult", 1.0)),
        pzt_mode=str(task["pzt_mode"]),
        common_step_nm=float(task.get("common_step_nm", 75.0)),
        common_n_steps=int(task.get("common_n_steps", 8)),
        seed=3000 + seed,
        pzt_scale_err=0.002,
        pzt_jitter_nm=0.2,
        pzt_hyst_rel=0.002,
        pzt_creep_nm=0.2,
        lamp_fluct_rms=float(task.get("rin_rms", 0.0015)),
        use_monitor=True,
        b1b_tier=1,
        e2_tier=1,
        b3_tier=1,
        d1_tier=1,
        b2_tier=1,
        linewidth_fwhm_nm=dl_true,
        lineshape=ls_true,
        speckle_complex_rms=float(task.get("speckle_rms", 0.0)),
        include_rf_top=True,
        r_top_mode="diel_ar_0p5pct",
        delta_T_K=dT,
        use_spectral_integral=True,
        spectrometer_mode=bool(task.get("spectrometer_mode", False)),
    )

    sol = solve_blind_sparse_8p_pmma(
        w,
        acq["r_hat"],
        acq["sigma_r"],
        _W_GEOM,
        top_material=top_mat,
        gap_bounds_um=(90.0, 110.0),
        dz_bounds_um=(-10.0, 10.0),
        linewidth_fwhm_nm=dl_model,
        lineshape_model=ls_model,
        film_prior_unbiased_nm=prior_u,
        film_prior_sigma_nm=0.5,
        run_a00=False,
        run_a01=True,
        run_a11=True,
    )

    rows = []
    for reg in ("A01", "A11"):
        sc = score_params_pmma(np.asarray(sol[f"theta_{reg}"]), th8_true, top_material=top_mat)
        top_key = "PMMA_nm" if top_mat == "PMMA" else "HSQ_nm"
        abs_err_norm = {
            ("PMMA_nm" if k == top_key else k): float(v)
            for k, v in sc["abs_error"].items()
        }
        rows.append({
            "study": task["study"],
            "arch_tag": task["arch_tag"],
            "top_material": top_mat,
            "regime": reg,
            "seed": seed,
            "solver_success": bool(sol[f"{reg}_success"]),
            "fringe_skip": sc["fringe_skip"],
            "boundary_hit": sc["boundary_hit"],
            "strict_pass": sc["strict_pass"],
            "geom_pass": sc["geom_pass"],
            "four_film_lt1": sc["four_film_lt1"],
            "four_film_lt1_and_geom": sc["four_film_lt1_and_geom"],
            "max_film_abs_nm": sc["max_film_abs_nm"],
            "saturation_count": acq["saturation_count"],
            "mean_readout_var_frac": 0.0 if task.get("spectrometer_mode", False) else (0.937 if task["budget_mode"] == "filtered_eq99x" else 0.01),
            **{f"abs_{c}": float(abs_err_norm[c]) for c in PARAM_COLS_8P_PMMA},
        })
    return {"rows": rows}


def compute_etalon_collapse_table() -> list[dict]:
    """Quantify RF window Etalon visibility at linewidth 1e-4 nm (SLM laser) vs 0.05 nm & 0.10 nm."""
    rows = []
    for dl in (1e-4, 0.05, 0.10):
        vis_list = []
        for wl0 in (289.0, 368.0, 488.0, 597.0):
            ng0 = float(c79_group_index(np.array([wl0]))[0])
            opd_rf = 2.0 * ng0 * 3.0e6
            lam, wt = lineshape_quadrature_grid(wl0, dl, "Gaussian", max_opd_nm=opd_rf)
            phi_rf = 4.0 * np.pi * c79_refractive_index(lam) * 3.0e6 / lam
            v_rf = float(np.abs(np.trapz(wt * np.exp(-1j * phi_rf), lam)))
            vis_list.append((wl0, v_rf))
        rows.append({
            "linewidth_fwhm_nm": dl,
            "v_rf_289nm": vis_list[0][1],
            "v_rf_368nm": vis_list[1][1],
            "v_rf_488nm": vis_list[2][1],
            "v_rf_597nm": vis_list[3][1],
        })
    return rows


def summarize_groups(df: pd.DataFrame) -> list[dict]:
    groups = []
    for (study, arch, mat, reg), grp in df.groupby(["study", "arch_tag", "top_material", "regime"], sort=False):
        n = int(len(grp))
        k_g = int(grp["geom_pass"].sum())
        k_f = int(grp["four_film_lt1"].sum())
        k_fg = int(grp["four_film_lt1_and_geom"].sum())
        k_s = int(grp["strict_pass"].sum())
        groups.append({
            "study": study,
            "arch_tag": arch,
            "top_material": mat,
            "regime": reg,
            "n": n,
            "gap_abs_median_nm": float(grp["abs_gap_nm"].median()),
            "gap_abs_q95_nm": float(np.quantile(grp["abs_gap_nm"], 0.95)),
            "max_film_abs_median_nm": float(grp["max_film_abs_nm"].median()),
            "max_film_abs_q95_nm": float(np.quantile(grp["max_film_abs_nm"], 0.95)),
            "PMMA_abs_median_nm": float(grp["abs_PMMA_nm"].median()),
            "PSS_abs_median_nm": float(grp["abs_PSS_nm"].median()),
            "fringe_skip_rate": float(grp["fringe_skip"].mean()),
            "geom_pass_rate": float(k_g / n),
            "geom_wilson_95": list(wilson_ci_95(k_g, n)),
            "four_film_lt1_rate": float(k_f / n),
            "four_film_lt1_wilson_95": list(wilson_ci_95(k_f, n)),
            "four_film_lt1_and_geom_rate": float(k_fg / n),
            "strict_pass_rate": float(k_s / n),
            "strict_wilson_95": list(wilson_ci_95(k_s, n)),
        })
    return groups


def build_full_decision_matrix(groups: list[dict]) -> list[dict]:
    """Build the comprehensive Task 4 vs Task 5 vs H1 vs H3b engineering decision matrix."""
    gmap = {(g["arch_tag"], g["regime"]): g for g in groups}

    # Also read A3 summary for 4a / 4b if already generated
    a3_path = OUT_DIR / "a3_sld_summary.json"
    a3_map = {}
    if a3_path.is_file():
        a3_data = json.loads(a3_path.read_text(encoding="utf-8"))
        for g in a3_data["mc_groups"]:
            a3_map[(g["route"], g["regime"])] = g

    specs = [
        {
            "route_id": "4a_SLD_VisNIR_Spec",
            "arch_desc": "商用多颗SLD合束(405-1050nm) + 5路光谱仪(0.05nm) + 公共8步PZT",
            "src": "a3",
            "key": "4a_VisNIR_405_1050_SLD",
            "band": "405-1050 nm (缺<400nm UV)",
            "t_total_s": 1.0,
            "snr_regime": "散粒主导 (>99%, mW级SLD)",
            "speckle_risk": "高(单横模SLD, 需>1e4态去散斑)",
            "hw_complexity": "中-高(缺<380nm SLD, 需405nm GaN SLD)",
        },
        {
            "route_id": "4b_EQ99X_Spec_2s",
            "arch_desc": "EQ-99X宽带源(289-597nm) + 5路光谱仪(0.05nm) + 公共8步x75nm PZT",
            "src": "a3",
            "key": "4b_Opt250_EQ99X_Spec_2s",
            "band": "289-597 nm (Opt250全覆盖)",
            "t_total_s": 2.0,
            "snr_regime": "近散粒/低读出(消除了Fellgett)",
            "speckle_risk": "极低(非相干EQ-99X)",
            "hw_complexity": "中(需5光纤0.05nm紫外-可见光谱仪)",
        },
        {
            "route_id": "5a_Combiner_Seq_PD",
            "arch_desc": "多路展宽窄带合束(0.05nm) + 分时电控点亮 + C24自由空间5路PD + 4步PZT",
            "src": "b2",
            "key": "Mode5a_Broad0p05_Seq_PD_1s",
            "band": "289-597 nm (Opt250全覆盖)",
            "t_total_s": 1.0,
            "snr_regime": "散粒主导(C24增益+mW级窄带源)",
            "speckle_risk": "可控(自由空间PD无MMF散斑; 若用MMF须扰模)",
            "hw_complexity": "高(10路紫外-可见展宽光源+合束+电控调制)",
        },
        {
            "route_id": "5b_Combiner_Sim_Spec",
            "arch_desc": "多路展宽窄带合束(0.05nm) + 同时常亮 + 5路光谱仪 + 公共8步x75nm PZT",
            "src": "b2",
            "key": "Mode5b_Broad0p05_Sim_Spec_1s",
            "band": "289-597 nm (Opt250全覆盖)",
            "t_total_s": 1.0,
            "snr_regime": "全散粒主导(无Fellgett, 8步并行)",
            "speckle_risk": "中-高(须科勒匀光/扰模消空间相干散斑)",
            "hw_complexity": "极高(10路窄带合束 + 0.05nm 5路光谱仪)",
        },
        {
            "route_id": "H1_EQ99X_Mono_20s",
            "arch_desc": "现行基准H1: EQ-99X + 0.05nm单色仪(eta=0.30) + 5路PD + 4步PZT",
            "src": "b2",
            "key": "H1_EQ99X_Mono_PMMA_20s",
            "band": "289-597 nm (Opt250全覆盖)",
            "t_total_s": 20.0,
            "snr_regime": "读出主导(TIA 1 GOhm占~94%方差)",
            "speckle_risk": "无(非相干EQ-99X)",
            "hw_complexity": "低-中(工程最成熟, 测速20s较慢)",
        },
        {
            "route_id": "H3b_TunablePulse_1s",
            "arch_desc": "现行快测H3b: 可调脉冲/OPO源(0.05nm, RIN 1.5%+16bit监测) + C24 5路PD",
            "src": "b2",
            "key": "H3b_Pulsed_RIN1p5_PMMA_1s",
            "band": "289-597 nm (Opt250全覆盖)",
            "t_total_s": 1.0,
            "snr_regime": "散粒+监测残差主导",
            "speckle_risk": "低(自由空间PD+脉冲时域/空域平均)",
            "hw_complexity": "高(高重频UV-Vis可调谐OPO/激光)",
        },
    ]

    matrix = []
    for sp in specs:
        src_map = a3_map if sp["src"] == "a3" else gmap
        g01 = src_map[(sp["key"], "A01")]
        g11 = src_map[(sp["key"], "A11")]
        matrix.append({
            "route_id": sp["route_id"],
            "architecture": sp["arch_desc"],
            "band_coverage": sp["band"],
            "t_total_s": sp["t_total_s"],
            "snr_regime": sp["snr_regime"],
            "speckle_risk": sp["speckle_risk"],
            "hw_complexity": sp["hw_complexity"],
            "A01_four_film_lt1_rate": g01["four_film_lt1_rate"],
            "A01_four_film_lt1_ci95": g01["four_film_lt1_wilson_95"],
            "A01_geom_pass_rate": g01["geom_pass_rate"],
            "A01_geom_ci95": g01["geom_wilson_95"],
            "A01_gap_median_nm": g01["gap_abs_median_nm"],
            "A01_max_film_median_nm": g01["max_film_abs_median_nm"],
            "A11_geom_pass_rate": g11["geom_pass_rate"],
            "A11_strict_pass_rate": g11["strict_pass_rate"],
            "A11_strict_ci95": g11["strict_wilson_95"],
            "A11_four_film_lt1_rate": g11["four_film_lt1_rate"],
            "A11_gap_median_nm": g11["gap_abs_median_nm"],
            "A11_max_film_median_nm": g11["max_film_abs_median_nm"],
        })
    return matrix


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--n-seeds", type=int, default=20)
    args = parser.parse_args()

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    verify_frozen_inputs_all(OUT_DIR / "frozen_input_hashes.json")

    etalon_tbl = compute_etalon_collapse_table()
    pd.DataFrame(etalon_tbl).to_csv(OUT_DIR / "b2_slm_vs_broadened_etalon.csv", index=False)

    tasks = []
    # Study 1: Etalon collapse on PMMA (n=10 seeds: SLM 1e-4 nm vs broadened 0.05 nm vs 0.10 nm)
    for s in range(min(10, args.n_seeds)):
        for tag, dl_t, dl_m in (
            ("SLM_1e-4nm_vs_nom0p05", 1e-4, 0.05),
            ("SLM_1e-4nm_ideal_matched", 1e-4, 1e-4),
            ("Broadened_0p05nm_matched", 0.05, 0.05),
            ("Broadened_0p10nm_matched", 0.10, 0.10),
        ):
            tasks.append({
                "study": "etalon_collapse",
                "arch_tag": tag,
                "top_material": "PMMA",
                "wavelengths_nm": OPT250_K10.tolist(),
                "t_total_s": 1.0,
                "budget_mode": "equal_total_power",
                "eta_mono": 1.0,
                "pzt_mode": "per_channel_4step",
                "dl_true_nm": dl_t,
                "dl_model_nm": dl_m,
                "seed": s,
            })

    # Study 2: Head-to-head Mode 5a vs 5b vs H1 vs H3b + HSQ control (n=20 seeds)
    mc_configs = [
        # Mode 5a: sequential narrowband 0.05 nm + C24 free-space PD + 4-step PZT (plus MMF speckle 3% control)
        ("Mode5a_Broad0p05_Seq_PD_1s", "PMMA", OPT250_K10, 1.0, "equal_total_power", 1.0, 2.928, "per_channel_4step", 8, 75.0, 0.05, 0.05, "Gaussian", "Gaussian", 0.0015, 0.0, False),
        ("Mode5a_MMF_Speckle3pct_1s", "PMMA", OPT250_K10, 1.0, "equal_total_power", 1.0, 2.928, "per_channel_4step", 8, 75.0, 0.05, 0.05, "Gaussian", "Gaussian", 0.0015, 0.03, False),
        # Mode 5b: simultaneous narrowband 0.05 nm + 5-ch spectrometer (0.05 nm) + common 8-step PZT
        # Note: Reverse grating combiner produces clean 0.05 nm lines; if cascaded dichroics feed 0.05 nm sources into 0.05 nm spec, effective FWHM = 0.0707 nm
        ("Mode5b_Broad0p05_Sim_Spec_1s", "PMMA", OPT250_K10, 1.0, "equal_total_power", 1.0, 2.928, "common_step", 8, 75.0, 0.05, 0.05, "Gaussian", "Gaussian", 0.0015, 0.0, True),
        ("Mode5b_Conv0p071nm_Uncal_1s", "PMMA", OPT250_K10, 1.0, "equal_total_power", 1.0, 2.928, "common_step", 8, 75.0, 0.0707, 0.05, "Gaussian", "Gaussian", 0.0015, 0.0, True),
        # Controls: H1 PMMA, H1 HSQ, H3b PMMA
        ("H1_EQ99X_Mono_PMMA_20s", "PMMA", OPT250_K10, 20.0, "filtered_eq99x", 0.30, 1.0, "per_channel_4step", 8, 75.0, 0.05, 0.05, "Triangular", "Triangular", 0.0015, 0.0, False),
        ("H1_EQ99X_Mono_HSQ_20s", "HSQ", OPT250_K10, 20.0, "filtered_eq99x", 0.30, 1.0, "per_channel_4step", 8, 75.0, 0.05, 0.05, "Triangular", "Triangular", 0.0015, 0.0, False),
        ("H3b_Pulsed_RIN1p5_PMMA_1s", "PMMA", OPT250_K10, 1.0, "equal_total_power", 1.0, 2.928, "per_channel_4step", 8, 75.0, 0.05, 0.05, "Gaussian", "Gaussian", 0.015, 0.0, False),
    ]
    for (tag, mat, wls, t_s, bmode, eta_m, pmult, pmode, nm, dopd, dlt, dlm, lst, lsm, rin, spk, spec_m) in mc_configs:
        for s in range(args.n_seeds):
            tasks.append({
                "study": "head_to_head_mc",
                "arch_tag": tag,
                "top_material": mat,
                "wavelengths_nm": wls.tolist(),
                "t_total_s": t_s,
                "budget_mode": bmode,
                "eta_mono": eta_m,
                "power_mult": pmult,
                "pzt_mode": pmode,
                "common_n_steps": nm,
                "common_step_nm": dopd,
                "dl_true_nm": dlt,
                "dl_model_nm": dlm,
                "ls_true": lst,
                "ls_model": lsm,
                "rin_rms": rin,
                "speckle_rms": spk,
                "spectrometer_mode": spec_m,
                "seed": s,
            })

    print(f"Launching {len(tasks)} B2 Etalon & Mode 5a/5b/H1/H3b blind MC solves across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        outputs = list(pool.map(_run_b2_task, tasks, chunksize=2))

    df_cases = pd.DataFrame([r for o in outputs for r in o["rows"]])
    df_cases.to_csv(OUT_DIR / "b2_narrowband_mc_cases.csv", index=False)

    groups = summarize_groups(df_cases)
    matrix = build_full_decision_matrix(groups)
    pd.DataFrame(matrix).to_csv(OUT_DIR / "b2_full_architecture_decision_matrix.csv", index=False)

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "n_seeds": args.n_seeds,
        "max_saturation_count": int(df_cases["saturation_count"].max()),
        "slm_vs_broadened_etalon": etalon_tbl,
        "mc_groups": groups,
        "full_decision_matrix": matrix,
    }
    atomic_json(OUT_DIR / "b2_narrowband_summary.json", summary)
    print(f"B2 completed in {summary['elapsed_s']:.2f} s; max_sat={summary['max_saturation_count']}")
    for g in groups:
        print(
            f"  {g['study']:15s} | {g['arch_tag']:28s} | {g['top_material']:4s} | {g['regime']:3s} | "
            f"med_dL={g['gap_abs_median_nm']:7.3f} med_film={g['max_film_abs_median_nm']:6.3f} | "
            f"geom={g['geom_pass_rate']*100:4.0f}% film<1={g['four_film_lt1_rate']*100:4.0f}% strict={g['strict_pass_rate']*100:4.0f}%"
        )


if __name__ == "__main__":
    main()
