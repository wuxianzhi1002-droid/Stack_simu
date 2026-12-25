"""Module A1: Common-step PZT GLS demodulation across Opt250, Vis-NIR, and NIR bands."""
from __future__ import annotations

import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

from pmma_baseline import (
    OPT250_K10,
    OUT_DIR,
    PARAM_COLS_8P_PMMA,
    THETA_NOMINAL_PMMA_8P,
    ComplexCavityModel8P_PMMA,
    ExtendedPort1Radiometry,
    atomic_json,
    load_frozen_bundle,
    score_params_pmma,
    simulate_acquisition_pmma,
    solve_blind_sparse_8p_pmma,
    verify_frozen_inputs_all,
)

# Representative 10-channel sets for Vis-NIR (400-1050 nm) and NIR (700-1600 nm)
VISNIR_K10 = np.array([405.0, 445.0, 488.0, 532.0, 635.0, 685.0, 780.0, 850.0, 940.0, 1050.0], dtype=float)
NIR_K10 = np.array([705.0, 780.0, 830.0, 880.0, 980.0, 1060.0, 1180.0, 1310.0, 1450.0, 1550.0], dtype=float)

BAND_DEFS = {
    "Opt250_250_600": (np.arange(250.0, 601.0, 1.0), OPT250_K10),
    "VisNIR_400_1050": (np.arange(400.0, 1051.0, 2.0), VISNIR_K10),
    "NIR_700_1600": (np.arange(700.0, 1601.0, 4.0), NIR_K10),
}


def demod_matrix_metrics(wave_nm: np.ndarray, n_steps: int, step_opd_nm: float) -> dict:
    """
    Compute GLS design matrix A = [1, cos(phi_m), sin(phi_m)] metrics across wave_nm.
    - cond: 2-norm condition number sigma_max / sigma_min (ideal orthogonal = sqrt(2) = 1.4142)
    - noise_amp_ortho: sqrt((M/2) * (C_11 + C_22)), >= 1.0 (1.0 when orthogonal M-step)
    - noise_amp_vs_4step_equal_t: sqrt((M/4) * (C_11 + C_22)) * sqrt(4/M?) ->
      At fixed total acquisition time T_tot:
        Sequential single-wavelength 4-step gives dt = T/(4K), Var(r) = (2/4)*sig_e^2(dt_4)/|Z|^2.
        Simultaneous spectrometer M-step gives dt = T/M, so per-channel integration time is K*4/M longer!
      Pure per-step matrix variance factor relative to ideal 4-step (equal dt_step) is sqrt(2*(C_11+C_22)).
      Pure equal-M matrix geometry penalty (orthogonal=1.0) is sqrt((M/2)*(C_11+C_22)).
    """
    m_idx = np.arange(n_steps, dtype=float)
    opd = step_opd_nm * m_idx  # (M,)
    conds = np.empty(len(wave_nm), dtype=float)
    amp_ortho = np.empty(len(wave_nm), dtype=float)
    amp_vs_4step_equal_dt = np.empty(len(wave_nm), dtype=float)
    amp_vs_4step_equal_T_per_ch = np.empty(len(wave_nm), dtype=float)

    for i, wl in enumerate(wave_nm):
        phi = 2.0 * np.pi * opd / wl
        A = np.column_stack([np.ones(n_steps), np.cos(phi), np.sin(phi)])
        svals = np.linalg.svd(A, compute_uv=False)
        if svals[-1] < 1e-12:
            conds[i] = 1e12
            amp_ortho[i] = 1e12
            amp_vs_4step_equal_dt[i] = 1e12
            amp_vs_4step_equal_T_per_ch[i] = 1e12
        else:
            conds[i] = float(svals[0] / svals[-1])
            cov = np.linalg.inv(A.T @ A)
            c_quad = 0.5 * (cov[1, 1] + cov[2, 2])
            amp_ortho[i] = float(np.sqrt(n_steps * c_quad))
            # Compare Var = c_quad * var_step against ideal 4-step Var = 0.5 * var_step
            amp_vs_4step_equal_dt[i] = float(np.sqrt(c_quad / 0.5))
            # At equal total wall time T_tot for one single wavelength (M steps vs 4 steps):
            # shot-noise-limited sigma scales as sqrt(M/4) * sqrt(c_quad / 0.5) = amp_ortho * 1.0!
            # Readout-noise-limited sigma scales as (M/4) * sqrt(c_quad / 0.5)
            amp_vs_4step_equal_T_per_ch[i] = float(np.sqrt((n_steps / 4.0) * (c_quad / 0.5)))

    return {
        "wave_nm": wave_nm,
        "cond": conds,
        "amp_ortho": amp_ortho,
        "amp_vs_4step_equal_dt": amp_vs_4step_equal_dt,
        "amp_vs_4step_equal_T_shot": amp_vs_4step_equal_T_per_ch,
        "max_cond": float(np.max(conds)),
        "median_cond": float(np.median(conds)),
        "max_amp_ortho": float(np.max(amp_ortho)),
        "median_amp_ortho": float(np.median(amp_ortho)),
        "max_amp_vs_4step_equal_dt": float(np.max(amp_vs_4step_equal_dt)),
        "max_amp_vs_4step_equal_T_shot": float(np.max(amp_vs_4step_equal_T_per_ch)),
    }


def scan_common_steps() -> tuple[pd.DataFrame, list[dict]]:
    step_grid = np.arange(30.0, 301.0, 2.0)
    m_list = (4, 5, 6, 7, 8, 10, 12)
    scan_rows = []
    best_rows = []

    for band_name, (w_dense, w_k10) in BAND_DEFS.items():
        for m_steps in m_list:
            best_opt = None
            for d_opd in step_grid:
                met = demod_matrix_metrics(w_dense, m_steps, float(d_opd))
                met_k10 = demod_matrix_metrics(w_k10, m_steps, float(d_opd))
                row = {
                    "band": band_name,
                    "n_steps": int(m_steps),
                    "step_opd_nm": float(d_opd),
                    "total_opd_span_nm": float((m_steps - 1) * d_opd),
                    "dense_max_cond": met["max_cond"],
                    "dense_median_cond": met["median_cond"],
                    "dense_max_amp_ortho": met["max_amp_ortho"],
                    "dense_median_amp_ortho": met["median_amp_ortho"],
                    "dense_max_amp_vs4_eqdt": met["max_amp_vs_4step_equal_dt"],
                    "dense_max_amp_vs4_eqT_shot": met["max_amp_vs_4step_equal_T_shot"],
                    "k10_max_cond": met_k10["max_cond"],
                    "k10_max_amp_ortho": met_k10["max_amp_ortho"],
                }
                scan_rows.append(row)
                if best_opt is None or row["dense_max_amp_ortho"] < best_opt["dense_max_amp_ortho"]:
                    best_opt = dict(row)
            best_opt["tag"] = f"opt_M{m_steps}"
            best_rows.append(best_opt)

        # Explicitly evaluate the reference 8-step x 75 nm OPD
        met_8x75 = demod_matrix_metrics(w_dense, 8, 75.0)
        met_8x75_k10 = demod_matrix_metrics(w_k10, 8, 75.0)
        best_rows.append({
            "band": band_name,
            "tag": "ref_8step_75nm",
            "n_steps": 8,
            "step_opd_nm": 75.0,
            "total_opd_span_nm": 525.0,
            "dense_max_cond": met_8x75["max_cond"],
            "dense_median_cond": met_8x75["median_cond"],
            "dense_max_amp_ortho": met_8x75["max_amp_ortho"],
            "dense_median_amp_ortho": met_8x75["median_amp_ortho"],
            "dense_max_amp_vs4_eqdt": met_8x75["max_amp_vs_4step_equal_dt"],
            "dense_max_amp_vs4_eqT_shot": met_8x75["max_amp_vs_4step_equal_T_shot"],
            "k10_max_cond": met_8x75_k10["max_cond"],
            "k10_max_amp_ortho": met_8x75_k10["max_amp_ortho"],
        })

    return pd.DataFrame(scan_rows), best_rows


def run_zero_noise_closures(bundle: dict, rad: ExtendedPort1Radiometry, best_rows: list[dict]) -> list[dict]:
    """
    Verify zero-noise algebraic & blind inversion closure (<1e-12 demod, <1e-3 nm L0 & dz, <1e-4 nm films)
    across Opt250, Vis-NIR, and NIR on PMMA (plus HSQ control on Opt250) for 8x75nm and optimal 5/6-step.
    """
    geom = bundle["geometry"]
    best_map = {(r["band"], r["tag"]): r for r in best_rows}
    test_cases = []

    for band_name, (_, w_k10) in BAND_DEFS.items():
        opt5 = best_map[(band_name, "opt_M5")]
        opt6 = best_map[(band_name, "opt_M6")]
        schemes = [
            ("8step_75nm", 8, 75.0),
            (f"opt5_{opt5['step_opd_nm']:.0f}nm", 5, opt5["step_opd_nm"]),
            (f"opt6_{opt6['step_opd_nm']:.0f}nm", 6, opt6["step_opd_nm"]),
        ]
        mats = ("PMMA", "HSQ") if band_name == "Opt250_250_600" else ("PMMA",)
        for top_mat in mats:
            for s_tag, n_m, d_opd in schemes:
                # Choose non-zero dz_arm and off-nominal cavity/film to verify blind solver
                th8_true = np.array([103.42, 0.008, 0.006, 30.0, 10.0, 40.0, 40.0, 2.35], dtype=float)
                det = "ingaas" if band_name == "NIR_700_1600" else "uv_si_nir"
                acq = simulate_acquisition_pmma(
                    w_k10,
                    th8_true,
                    geom,
                    rad,
                    top_material=top_mat,
                    detector_type=det,
                    t_total_s=1.0,
                    budget_mode="equal_total_power",
                    pzt_mode="common_step",
                    common_step_nm=d_opd,
                    common_n_steps=n_m,
                    zero_noise=True,
                    linewidth_fwhm_nm=0.05,
                    include_rf_top=False,
                    use_spectral_integral=False,
                )
                demod_err = float(np.max(np.abs(acq["r_hat"] - acq["rc_true_clean_8p"])))
                assert demod_err < 1e-12, f"Demod closure failed ({band_name}, {top_mat}, {s_tag}): {demod_err}"

                sol = solve_blind_sparse_8p_pmma(
                    w_k10,
                    acq["r_hat"],
                    acq["sigma_r"],
                    geom,
                    top_material=top_mat,
                    gap_bounds_um=(90.0, 110.0),
                    dz_bounds_um=(-10.0, 10.0),
                    linewidth_fwhm_nm=0.05,
                    lineshape_model="Gaussian",
                    run_a00=True,
                    run_a01=False,
                    run_a11=False,
                )
                sc = score_params_pmma(np.asarray(sol["theta_A00"]), th8_true, top_material=top_mat)
                gap_err = sc["abs_error"]["gap_nm"]
                dz_err = sc["abs_error"]["dz_arm_nm"]
                film_err = sc["max_film_abs_nm"]
                passed = bool(demod_err < 1e-12 and gap_err < 1e-3 and dz_err < 1e-3 and film_err < 1e-4)
                test_cases.append({
                    "band": band_name,
                    "top_material": top_mat,
                    "scheme": s_tag,
                    "n_steps": int(n_m),
                    "step_opd_nm": float(d_opd),
                    "demod_max_abs_err": demod_err,
                    "gap_abs_err_nm": gap_err,
                    "dz_arm_abs_err_nm": dz_err,
                    "max_film_abs_err_nm": film_err,
                    "closure_pass": passed,
                    "seconds": float(sol["seconds"]),
                })
    return test_cases


_W_GEOM = None
_W_RAD = None


def _init_w() -> None:
    global _W_GEOM, _W_RAD
    _W_GEOM = load_frozen_bundle()["geometry"]
    _W_RAD = ExtendedPort1Radiometry("Diel_5050")


def _run_pzt_tol_one(task: dict) -> dict:
    s = task["seed"]
    rng = np.random.default_rng(np.random.SeedSequence([20261216, 101, s]))
    th8_true = np.array([
        100.0 + float(rng.uniform(-5.0, 5.0)),
        float(rng.uniform(-0.012, 0.012)),
        float(rng.uniform(-0.012, 0.012)),
        30.0, 10.0, 40.0, 40.0,
        float(rng.uniform(-5.0, 5.0)),
    ])
    acq = simulate_acquisition_pmma(
        OPT250_K10,
        th8_true,
        _W_GEOM,
        _W_RAD,
        top_material="PMMA",
        t_total_s=1.0,
        budget_mode="equal_total_power",
        pzt_mode=task["mode"],
        common_step_nm=task["dopd"],
        common_n_steps=task["nm"],
        seed=500 + s,
        enable_shot_read_noise=True,
        pzt_scale_err=0.002,
        pzt_jitter_nm=0.2,
        pzt_hyst_rel=0.002,
        pzt_creep_nm=0.2,
        lamp_fluct_rms=0.0015,
        use_monitor=True,
        b1b_tier=0,
        e2_tier=0,
        b3_tier=0,
        d1_tier=0,
        b2_tier=0,
        linewidth_fwhm_nm=0.05,
        include_rf_top=True,
        delta_T_K=float(rng.uniform(-0.5, 0.5)),
        use_spectral_integral=True,
        spectrometer_mode=(task["mode"] == "common_step"),
    )
    sol = solve_blind_sparse_8p_pmma(
        OPT250_K10,
        acq["r_hat"],
        acq["sigma_r"],
        _W_GEOM,
        top_material="PMMA",
        run_a00=False,
        run_a01=True,
        run_a11=False,
    )
    sc = score_params_pmma(np.asarray(sol["theta_A01"]), th8_true, top_material="PMMA")
    return {
        "scheme": task["tag"],
        "n_steps": task["nm"],
        "step_opd_nm": task["dopd"],
        "gap_err": float(sc["abs_error"]["gap_nm"]),
        "film_err": float(sc["max_film_abs_nm"]),
        "dz_err": float(sc["abs_error"]["dz_arm_nm"]),
        "strict_pass": int(sc["strict_pass"]),
        "four_film_lt1": int(sc["four_film_lt1"]),
        "sat": int(acq["saturation_count"]),
    }


def run_pzt_tolerance_comparison(bundle: dict, rad: ExtendedPort1Radiometry, best_rows: list[dict]) -> list[dict]:
    """Compare closed-loop PZT (0.2% scale, 0.2 nm jitter, 0.2% hyst, 0.2 nm creep) on Opt250 PMMA: 8x75nm vs opt5/opt6."""
    best_map = {(r["band"], r["tag"]): r for r in best_rows}
    opt5 = best_map[("Opt250_250_600", "opt_M5")]
    opt6 = best_map[("Opt250_250_600", "opt_M6")]
    schemes = [
        ("per_ch_4step", "per_channel_4step", 4, 0.0),
        ("common_8x75nm", "common_step", 8, 75.0),
        (f"common_opt5_{opt5['step_opd_nm']:.0f}nm", "common_step", 5, opt5["step_opd_nm"]),
        (f"common_opt6_{opt6['step_opd_nm']:.0f}nm", "common_step", 6, opt6["step_opd_nm"]),
    ]
    n_seeds = 10
    tasks = [
        {"tag": tag, "mode": mode, "nm": nm, "dopd": dopd, "seed": s}
        for tag, mode, nm, dopd in schemes
        for s in range(n_seeds)
    ]
    with ProcessPoolExecutor(max_workers=5, initializer=_init_w) as pool:
        res = list(pool.map(_run_pzt_tol_one, tasks, chunksize=2))
    df_r = pd.DataFrame(res)
    rows = []
    for tag, _, nm, dopd in schemes:
        grp = df_r[df_r["scheme"] == tag]
        rows.append({
            "scheme": tag,
            "n_steps": nm,
            "step_opd_nm": dopd,
            "n_seeds": n_seeds,
            "gap_abs_median_nm": float(grp["gap_err"].median()),
            "max_film_abs_median_nm": float(grp["film_err"].median()),
            "dz_arm_abs_median_nm": float(grp["dz_err"].median()),
            "four_film_lt1_rate": float(grp["four_film_lt1"].mean()),
            "strict_pass_rate": float(grp["strict_pass"].mean()),
            "max_sat": int(grp["sat"].max()),
        })
    return rows


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    verify_frozen_inputs_all(OUT_DIR / "frozen_input_hashes.json")

    bundle = load_frozen_bundle()
    rad = ExtendedPort1Radiometry("Diel_5050")

    df_scan, best_rows = scan_common_steps()
    df_scan.to_csv(OUT_DIR / "a1_common_pzt_step_scan.csv", index=False)
    pd.DataFrame(best_rows).to_csv(OUT_DIR / "a1_common_pzt_best_steps.csv", index=False)

    closures = run_zero_noise_closures(bundle, rad, best_rows)
    pd.DataFrame(closures).to_csv(OUT_DIR / "a1_zero_noise_closures.csv", index=False)

    pzt_tol = run_pzt_tolerance_comparison(bundle, rad, best_rows)
    pd.DataFrame(pzt_tol).to_csv(OUT_DIR / "a1_pzt_tolerance_comparison.csv", index=False)

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "best_and_ref_steps": best_rows,
        "zero_noise_closures": closures,
        "all_closures_passed": all(c["closure_pass"] for c in closures),
        "pzt_tolerance_comparison": pzt_tol,
    }
    atomic_json(OUT_DIR / "a1_common_pzt_summary.json", summary)
    print(f"A1 completed in {summary['elapsed_s']:.2f} s; all_closures_passed={summary['all_closures_passed']}")
    for r in best_rows:
        if r["tag"] in ("ref_8step_75nm", "opt_M5", "opt_M6", "opt_M8"):
            print(
                f"  {r['band']:16s} | {r['tag']:14s} | step={r['step_opd_nm']:5.1f}nm | "
                f"max_cond={r['dense_max_cond']:7.3f} | max_amp_ortho={r['dense_max_amp_ortho']:6.3f} | "
                f"k10_amp={r['k10_max_amp_ortho']:6.3f}"
            )
    for r in pzt_tol:
        print(
            f"  PZT tol {r['scheme']:22s} | med_dL={r['gap_abs_median_nm']:.4f}nm | "
            f"med_film={r['max_film_abs_median_nm']:.4f}nm | film<1nm={r['four_film_lt1_rate']*100:.0f}%"
        )


if __name__ == "__main__":
    main()
