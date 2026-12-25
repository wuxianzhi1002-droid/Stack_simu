"""Module A2: Spectrometer slit FWHM (0.02-0.50 nm), RF Etalon coupling, wavelength calibration, pixel sampling, and Echelle link."""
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

from pmma_baseline import (
    OPT250_K10,
    OUT_DIR,
    PARAM_COLS_8P_PMMA,
    THETA_NOMINAL_PMMA_8P,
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

SLIT_FWHM_GRID = (0.02, 0.05, 0.10, 0.20, 0.50)
SLIT_SHAPES = ("Gaussian", "Triangular")
WL_CAL_PM = (-5.0, -2.0, -1.0, 0.0, 1.0, 2.0, 5.0)
PIXEL_PITCH_NM = (0.015, 0.025, 0.050)
A2_SEED_BASE = 2026121602


def compute_visibility_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Compute 3 mm C79-80 RF window Etalon residual visibility V_RF and 100 um cavity fringe visibility V_cav
    across OPT250_K10, slit FWHM {0.02, 0.05, 0.10, 0.20, 0.50} nm, and Gaussian vs Triangular slit.
    Includes 2x quadrature grid refinement check.
    """
    rows = []
    refine_rows = []
    opd_cav_100um = 2.0 * 100_000.0  # 200,000 nm

    for dl in SLIT_FWHM_GRID:
        for ls in SLIT_SHAPES:
            for wl0 in OPT250_K10:
                ng0 = float(c79_group_index(np.array([wl0]))[0])
                opd_rf = 2.0 * ng0 * 3.0e6
                lam, wt = lineshape_quadrature_grid(wl0, dl, ls, max_opd_nm=max(opd_rf, opd_cav_100um), grid_refine=1)
                phi_rf = 4.0 * np.pi * c79_refractive_index(lam) * 3.0e6 / lam
                v_rf = float(np.abs(np.trapz(wt * np.exp(-1j * phi_rf), lam)))

                phi_cav = 2.0 * np.pi * opd_cav_100um / lam
                v_cav = float(np.abs(np.trapz(wt * np.exp(1j * phi_cav), lam)))

                rows.append({
                    "slit_fwhm_nm": float(dl),
                    "lineshape": ls,
                    "wl_nm": float(wl0),
                    "rf_opd_mm": float(opd_rf * 1e-6),
                    "rf_etalon_visibility": v_rf,
                    "cav_100um_visibility": v_cav,
                })

                if wl0 in (289.0, 597.0) and dl in (0.02, 0.05, 0.50):
                    lam2, wt2 = lineshape_quadrature_grid(
                        wl0, dl, ls, max_opd_nm=max(opd_rf, opd_cav_100um), grid_refine=2
                    )
                    phi_rf2 = 4.0 * np.pi * c79_refractive_index(lam2) * 3.0e6 / lam2
                    v_rf2 = float(np.abs(np.trapz(wt2 * np.exp(-1j * phi_rf2), lam2)))
                    phi_cav2 = 2.0 * np.pi * opd_cav_100um / lam2
                    v_cav2 = float(np.abs(np.trapz(wt2 * np.exp(1j * phi_cav2), lam2)))
                    refine_rows.append({
                        "slit_fwhm_nm": float(dl),
                        "lineshape": ls,
                        "wl_nm": float(wl0),
                        "dv_rf_1x_vs_2x": abs(v_rf - v_rf2),
                        "dv_cav_1x_vs_2x": abs(v_cav - v_cav2),
                    })

    return pd.DataFrame(rows), pd.DataFrame(refine_rows)


_W_GEOM = None
_W_RAD = None


def _init_w() -> None:
    global _W_GEOM, _W_RAD
    _W_GEOM = load_frozen_bundle()["geometry"]
    _W_RAD = ExtendedPort1Radiometry("Diel_5050")


def _build_case_truth(seed: int) -> tuple[np.ndarray, float, np.ndarray]:
    rng = np.random.default_rng(np.random.SeedSequence([A2_SEED_BASE, seed]))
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
    rng_p = np.random.default_rng(np.random.SeedSequence([A2_SEED_BASE, 99, seed]))
    prior_u = th8[3:7] + rng_p.normal(0.0, 0.5, 4)
    return th8, dT, prior_u


def _run_a2_slit_task(task: dict) -> dict:
    seed = task["seed"]
    th8_true, dT, prior_u = _build_case_truth(seed)
    dl_true = float(task.get("slit_fwhm_true", task["slit_fwhm_nm"]))
    dl_model = float(task.get("slit_fwhm_model", task["slit_fwhm_nm"]))
    ls_true = str(task["lineshape_true"])
    ls_model = str(task["lineshape_model"])
    wl_off = task["wl_offset_nm"]

    acq = simulate_acquisition_pmma(
        OPT250_K10,
        th8_true,
        _W_GEOM,
        _W_RAD,
        top_material="PMMA",
        detector_type="uv_si_nir",
        t_total_s=1.0,
        budget_mode="equal_total_power",
        pzt_mode="common_step",
        common_step_nm=75.0,
        common_n_steps=8,
        seed=1000 + seed,
        pzt_scale_err=0.002,
        pzt_jitter_nm=0.2,
        pzt_hyst_rel=0.002,
        pzt_creep_nm=0.2,
        lamp_fluct_rms=0.0015,
        use_monitor=True,
        b1b_tier=1,
        e2_tier=1,
        b3_tier=1,
        d1_tier=1,
        b2_tier=1,
        linewidth_fwhm_nm=dl_true,
        lineshape=ls_true,
        wl_offset_nm=wl_off,
        include_rf_top=True,
        r_top_mode="diel_ar_0p5pct",
        delta_T_K=dT,
        use_spectral_integral=True,
        spectrometer_mode=True,
    )

    sol = solve_blind_sparse_8p_pmma(
        OPT250_K10,
        acq["r_hat"],
        acq["sigma_r"],
        _W_GEOM,
        top_material="PMMA",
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
        sc = score_params_pmma(np.asarray(sol[f"theta_{reg}"]), th8_true, top_material="PMMA")
        rows.append({
            "study": task["study"],
            "tag": task["tag"],
            "slit_fwhm_nm": dl_true,
            "slit_fwhm_model_nm": dl_model,
            "lineshape_true": ls_true,
            "lineshape_model": ls_model,
            "wl_offset_desc": task["wl_offset_desc"],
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
            **{f"abs_{c}": float(sc["abs_error"][c]) for c in PARAM_COLS_8P_PMMA},
        })
    return {"rows": rows}


def _summarize(df: pd.DataFrame, group_cols: list[str]) -> list[dict]:
    out = []
    for keys, grp in df.groupby(group_cols, sort=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        n = int(len(grp))
        k_g = int(grp["geom_pass"].sum())
        k_f = int(grp["four_film_lt1"].sum())
        k_fg = int(grp["four_film_lt1_and_geom"].sum())
        k_s = int(grp["strict_pass"].sum())
        rec = dict(zip(group_cols, keys))
        rec.update({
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
        out.append(rec)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--n-seeds", type=int, default=10)
    args = parser.parse_args()
    if not (1 <= args.workers <= 6):
        raise ValueError("Keep workers in [1, 6]")

    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    verify_frozen_inputs_all(OUT_DIR / "frozen_input_hashes.json")

    # 1) RF Etalon & 100 um cavity visibility scan + 2x grid refinement check
    df_vis, df_ref = compute_visibility_tables()
    df_vis.to_csv(OUT_DIR / "a2_slit_etalon_visibility.csv", index=False)
    df_ref.to_csv(OUT_DIR / "a2_quadrature_refinement_check.csv", index=False)

    # 2) Build blind MC tasks:
    #    (a) Slit FWHM sweep (0.02, 0.05, 0.10, 0.20, 0.50) x (Gaussian, Triangular) matched solver
    #    (b) Uncalibrated Triangular vs Gaussian solver mismatch at 0.05 & 0.10 nm
    #    (c) Wavelength axis calibration error (+-1, +-2, +-5 pm) at 0.05 nm Gaussian
    #    (d) Discrete pixel sampling (nearest-pixel quantization & pixel-boxcar broadening) at 0.05 nm
    tasks = []
    for dl in SLIT_FWHM_GRID:
        for ls in SLIT_SHAPES:
            for s in range(args.n_seeds):
                tasks.append({
                    "study": "slit_fwhm_sweep",
                    "tag": f"dl{dl:.2f}_{ls}_matched",
                    "slit_fwhm_nm": dl,
                    "lineshape_true": ls,
                    "lineshape_model": ls,
                    "wl_offset_nm": 0.0,
                    "wl_offset_desc": "0pm",
                    "seed": s,
                })
    for dl in (0.05, 0.10):
        for s in range(args.n_seeds):
            tasks.append({
                "study": "slit_mismatch",
                "tag": f"dl{dl:.2f}_Tri_solvedAs_Gauss",
                "slit_fwhm_nm": dl,
                "lineshape_true": "Triangular",
                "lineshape_model": "Gaussian",
                "wl_offset_nm": 0.0,
                "wl_offset_desc": "0pm",
                "seed": s,
            })

    for wl_pm in WL_CAL_PM:
        if wl_pm == 0.0:
            continue
        for s in range(args.n_seeds):
            tasks.append({
                "study": "wl_cal_error",
                "tag": f"wl_sys_{wl_pm:+.0f}pm",
                "slit_fwhm_nm": 0.05,
                "lineshape_true": "Gaussian",
                "lineshape_model": "Gaussian",
                "wl_offset_nm": wl_pm * 1e-3,
                "wl_offset_desc": f"{wl_pm:+.0f}pm",
                "seed": s,
            })

    # Pixel discrete sampling:
    #   (i) Nearest-pixel discrete bin selection without sub-pixel interpolation -> uniform [-pitch/2, +pitch/2] shift per channel
    #   (ii) Sub-pixel calibrated centroid with square pixel convolution: FWHM_eff = hypot(0.05, 0.886*pitch) vs nominal 0.05
    for pitch in PIXEL_PITCH_NM:
        fwhm_eff = float(np.hypot(0.05, 0.886 * pitch))
        # Nearest-pixel without sub-pixel interpolation (and uncalibrated model=0.050 nm)
        for s in range(args.n_seeds):
            rng_px = np.random.default_rng(np.random.SeedSequence([A2_SEED_BASE, 700, int(round(pitch * 1000)), s]))
            px_quant_err = rng_px.uniform(-0.5 * pitch, 0.5 * pitch, size=len(OPT250_K10))
            tasks.append({
                "study": "pixel_sampling",
                "tag": f"px_{pitch*1000:.0f}pm_nearest_uninterp",
                "slit_fwhm_nm": fwhm_eff,
                "slit_fwhm_true": fwhm_eff,
                "slit_fwhm_model": 0.05,
                "lineshape_true": "Gaussian",
                "lineshape_model": "Gaussian",
                "wl_offset_nm": px_quant_err.tolist(),
                "wl_offset_desc": f"nearest_pm{pitch*500:.1f}pm",
                "seed": s,
            })
        # Sub-pixel interpolated (zero centroid offset, uncalibrated pixel broadening vs nominal 0.050 model)
        for s in range(args.n_seeds):
            tasks.append({
                "study": "pixel_sampling",
                "tag": f"px_{pitch*1000:.0f}pm_subpix_uncal_fwhm",
                "slit_fwhm_nm": fwhm_eff,
                "slit_fwhm_true": fwhm_eff,
                "slit_fwhm_model": 0.05,
                "lineshape_true": "Gaussian",
                "lineshape_model": "Gaussian",
                "wl_offset_nm": 0.0,
                "wl_offset_desc": f"subpix_fwhm{fwhm_eff*1000:.1f}pm",
                "seed": s,
            })

    print(f"Launching {len(tasks)} A2 spectrometer resolution & calibration blind solves across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_w) as pool:
        outputs = list(pool.map(_run_a2_slit_task, tasks, chunksize=2))

    df_cases = pd.DataFrame([r for o in outputs for r in o["rows"]])
    df_cases.to_csv(OUT_DIR / "a2_spectrometer_mc_cases.csv", index=False)

    groups = _summarize(df_cases, ["study", "tag", "slit_fwhm_nm", "lineshape_true", "lineshape_model", "wl_offset_desc", "regime"])

    # Compute worst-case visibility table across bands for quick lookup
    vis_summary = []
    for (dl, ls), grp in df_vis.groupby(["slit_fwhm_nm", "lineshape"], sort=False):
        vis_summary.append({
            "slit_fwhm_nm": float(dl),
            "lineshape": ls,
            "max_rf_vis_all": float(grp["rf_etalon_visibility"].max()),
            "rf_vis_597nm": float(grp.loc[grp["wl_nm"] == 597.0, "rf_etalon_visibility"].iloc[0]),
            "rf_vis_368nm": float(grp.loc[grp["wl_nm"] == 368.0, "rf_etalon_visibility"].iloc[0]),
            "min_cav_vis_289nm": float(grp["cav_100um_visibility"].min()),
            "cav_vis_597nm": float(grp.loc[grp["wl_nm"] == 597.0, "cav_100um_visibility"].iloc[0]),
        })

    echelle_20261118_link = {
        "reference": "wiki/03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118.md",
        "frozen_echelle_591_9nm_fwhm_range_nm": [0.0501, 0.0530],
        "frozen_echelle_min_order_clearance_px": 2.626383,
        "frozen_echelle_target_fwhm_nm": 0.04,
        "implication_for_100um_cavity": (
            "5-fiber Echelle achieved 0.0501-0.0530 nm at 591.89 nm (above 0.04 nm target). "
            "At 0.05 nm, Gaussian slit keeps 597 nm RF Etalon <= 0.40% and 289 nm 100 um cavity >= 95%, "
            "but if Echelle PSF/boxcar or edge-order aberration broadens effective FWHM to 0.10-0.20 nm or becomes Triangular/top-hat, "
            "either RF Etalon leaks (>3%) or 100 um UV visibility drops (<44%); moreover +/-1-2 pm calibration redline requires <0.05-0.10 px stability."
        ),
    }

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "n_seeds": args.n_seeds,
        "max_quadrature_refinement_dv_rf": float(df_ref["dv_rf_1x_vs_2x"].max()),
        "max_quadrature_refinement_dv_cav": float(df_ref["dv_cav_1x_vs_2x"].max()),
        "visibility_summary": vis_summary,
        "echelle_20261118_link": echelle_20261118_link,
        "mc_groups": groups,
    }
    atomic_json(OUT_DIR / "a2_spectrometer_summary.json", summary)
    print(f"A2 completed in {summary['elapsed_s']:.2f} s; max_sat={int(df_cases['saturation_count'].max())}")
    for g in groups:
        if g["regime"] in ("A01", "A11") and g["study"] in ("slit_fwhm_sweep", "slit_mismatch", "wl_cal_error", "pixel_sampling"):
            print(
                f"  {g['study']:15s} | {g['tag']:26s} | {g['regime']:3s} | "
                f"med_dL={g['gap_abs_median_nm']:6.3f} med_film={g['max_film_abs_median_nm']:6.3f} | "
                f"geom={g['geom_pass_rate']*100:4.0f}% film<1={g['four_film_lt1_rate']*100:4.0f}% strict={g['strict_pass_rate']*100:4.0f}%"
            )


if __name__ == "__main__":
    main()
