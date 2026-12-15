"""Module V2-M1: 8-parameter Jacobian self-check, 8P vs 7P condition number & CRLB degradation, and 8P band re-selection."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from common_baseline import (
    OUT_DIR,
    PARAM_COLS_7P,
    PARAM_COLS_8P,
    Q_E,
    SCALE_8P,
    STAGE2_WORKPOINT_V3_CSV,
    STRICT_LIMITS_7P,
    STRICT_LIMITS_8P,
    UNIT_TO_REPORT_8P,
    V1_OUT,
    ComplexCavityModel8P,
    Port1Radiometry,
    atomic_json,
    detector_circuit_params,
    load_frozen_bundle,
    responsivity_a_per_w,
    snapshot_frozen_inputs,
    uv_si_qe,
)


def compute_complex_jacobians_8p(
    model: ComplexCavityModel8P,
    theta_8: np.ndarray,
    *,
    linewidth_fwhm_nm: float = 0.0,
    step: float = 1e-4,
) -> dict:
    """
    Compute 8-parameter central-difference Jacobian of (Re(r_c), Im(r_c)) at each wavelength k.
    Performs L2 step-halving self-check (max relative column norm difference < 1e-6).
    """
    x0 = np.asarray(theta_8, dtype=float) / SCALE_8P
    n_w = len(model.wave)
    n_p = len(x0)

    def eval_vec(x_scaled: np.ndarray) -> np.ndarray:
        rc = model.evaluate_complex(x_scaled * SCALE_8P, linewidth_fwhm_nm=linewidth_fwhm_nm)
        return np.concatenate([rc.real.T, rc.imag.T], axis=1)  # (W, 10)

    def build_j(h: float) -> np.ndarray:
        j_all = np.empty((n_w, 10, n_p), dtype=float)
        for p in range(n_p):
            d = np.zeros(n_p)
            d[p] = h
            jp = eval_vec(x0 + d)
            jm = eval_vec(x0 - d)
            j_all[:, :, p] = (jp - jm) / (2.0 * h)
        return j_all

    j_scaled = build_j(step)
    j_half = build_j(0.5 * step)

    flat_s = j_scaled.reshape(-1, n_p)
    flat_h = j_half.reshape(-1, n_p)
    col_norms = np.linalg.norm(flat_s, axis=0)
    col_diffs = np.linalg.norm(flat_s - flat_h, axis=0)
    max_rel_diff = float(np.max(col_diffs / col_norms))
    if max_rel_diff >= 1e-6:
        raise AssertionError(f"V2-M1 8P Jacobian step-halving check failed: {max_rel_diff} >= 1e-6")

    phys_per_scaled = SCALE_8P * UNIT_TO_REPORT_8P
    j_phys = j_scaled / phys_per_scaled[None, None, :]
    return {
        "j_scaled": j_scaled,
        "j_phys": j_phys,
        "phys_per_scaled": phys_per_scaled,
        "step_halving_max_col_rel_diff": max_rel_diff,
    }


def channel_noise_variances(
    rad: Port1Radiometry,
    model: ComplexCavityModel8P,
    theta_8: np.ndarray,
    wave_grid: np.ndarray,
    *,
    t_total_s: float,
    k_channels: int,
    m_steps: int = 4,
    budget_mode: str = "equal_total_power",
    filter_bw_nm: float = 0.05,
    linewidth_fwhm_nm: float = 0.05,
) -> dict:
    """Compute per-channel, per-ROI variance of Re(r_hat) and Im(r_hat) under M-step PZT."""
    dt_step = t_total_s / (k_channels * m_steps)
    pa_w, pb_w, c_inst_w = rad.channel_powers_W(
        wave_grid, budget_mode=budget_mode, filter_bw_nm=filter_bw_nm
    )
    qe = uv_si_qe(wave_grid)
    resp = responsivity_a_per_w(wave_grid, qe)
    r_dc_samp = model.evaluate_dc(theta_8)
    rc_samp = model.evaluate_complex(theta_8, linewidth_fwhm_nm=linewidth_fwhm_nm)

    i_dc_A = resp[None, :] * (pa_w * r_dc_samp + pb_w)
    i_ac_A = resp[None, :] * np.abs(c_inst_w * rc_samp)
    i_peak_global = float(np.max(i_dc_A + i_ac_A) * 1.15)
    z_ref_e = np.abs(c_inst_w) * resp[None, :] * (dt_step / Q_E)

    circuit = detector_circuit_params("step", dt_step, 1.0, 24, i_peak_global)
    if circuit["saturated"]:
        raise RuntimeError(f"Detector saturated in step mode: {circuit}")
    dark_e = 10e-12 * dt_step / Q_E
    read_var_e2 = circuit["sigma_tia_e"] ** 2 + circuit["sigma_adc_quant_e"] ** 2 + dark_e
    mean_shot_e = np.maximum(i_dc_A * (dt_step / Q_E), 0.0)
    var_step_e2 = mean_shot_e + read_var_e2
    var_re_im_r = (2.0 / m_steps) * var_step_e2 / np.maximum(z_ref_e ** 2, 1e-30)
    var_obs = np.concatenate([var_re_im_r.T, var_re_im_r.T], axis=1)
    return {
        "dt_step_s": dt_step,
        "circuit": circuit,
        "var_obs": var_obs,
    }


def build_per_channel_fisher(j_phys: np.ndarray, var_obs: np.ndarray) -> np.ndarray:
    inv_var = 1.0 / var_obs
    return np.einsum("wmp,wm,wmq->wpq", j_phys, inv_var, j_phys, optimize=True)


def evaluate_subset_metrics_7p_and_8p(
    indices: list[int],
    f_per_wl_8p: np.ndarray,
    j_scaled_8p: np.ndarray,
    wave_grid: np.ndarray,
) -> dict:
    """Evaluate BOTH 7P (dz_arm fixed) and 8P (dz_arm free) CRLB & condition numbers on identical Fisher & noise."""
    f8 = np.sum(f_per_wl_8p[indices], axis=0)
    f7 = f8[:7, :7]

    cov8 = np.linalg.inv(f8)
    cov7 = np.linalg.inv(f7)
    crlb8 = np.sqrt(np.diag(cov8))
    crlb7 = np.sqrt(np.diag(cov7))

    j_sub8 = j_scaled_8p[indices].reshape(-1, 8)
    j_sub7 = j_sub8[:, :7]
    sv8 = np.linalg.svd(j_sub8, compute_uv=False)
    sv7 = np.linalg.svd(j_sub7, compute_uv=False)
    cond8 = float(sv8[0] / sv8[-1])
    cond7 = float(sv7[0] / sv7[-1])

    f_tol8 = f8 * (STRICT_LIMITS_8P[:, None] * STRICT_LIMITS_8P[None, :])
    f_tol7 = f7 * (STRICT_LIMITS_7P[:, None] * STRICT_LIMITS_7P[None, :])
    eig8 = np.linalg.eigvalsh(f_tol8)
    eig7 = np.linalg.eigvalsh(f_tol7)

    # Correlation between L0 and dz_arm in 8P covariance
    corr_L_dz = float(cov8[0, 7] / np.sqrt(cov8[0, 0] * cov8[7, 7]))

    degrad = {p: float(crlb8[i] / crlb7[i]) for i, p in enumerate(PARAM_COLS_7P)}
    return {
        "wavelengths_nm": [float(wave_grid[i]) for i in indices],
        "indices": [int(i) for i in indices],
        "cond_scaled_7p": cond7,
        "cond_scaled_8p": cond8,
        "cond_degradation_ratio": float(cond8 / cond7),
        "min_eig_fisher_tol_7p": float(eig7[0]),
        "min_eig_fisher_tol_8p": float(eig8[0]),
        "logdet_fisher_tol_8p": float(np.linalg.slogdet(f_tol8)[1]),
        "corr_L0_dz_arm": corr_L_dz,
        "crlb_7p_1sigma": dict(zip(PARAM_COLS_7P, crlb7.tolist())),
        "crlb_8p_1sigma": dict(zip(PARAM_COLS_8P, crlb8.tolist())),
        "degradation_8p_over_7p": degrad,
    }


def select_greedy_and_swap_8p(
    candidate_indices: np.ndarray,
    f_per_wl_8p: np.ndarray,
    k_target: int,
    criterion: str,
) -> list[int]:
    """Greedy forward selection + 1-swap refinement using 8P tolerance-normalized Fisher."""
    scale_mat = STRICT_LIMITS_8P[:, None] * STRICT_LIMITS_8P[None, :]
    f_tol_all = f_per_wl_8p * scale_mat[None, :, :]
    reg = 1e-12 * np.eye(8)

    def score_matrix(f_mat: np.ndarray) -> float:
        m = f_mat + reg
        if criterion == "d_opt":
            return float(np.linalg.slogdet(m)[1])
        if criterion == "e_opt":
            return float(np.linalg.eigvalsh(m)[0])
        if criterion == "a_opt":
            return -float(np.trace(np.linalg.inv(m)))
        raise ValueError(criterion)

    chosen: list[int] = []
    remaining = set(int(i) for i in candidate_indices)
    f_curr = np.zeros((8, 8), dtype=float)

    for _ in range(k_target):
        best_idx = None
        best_val = -np.inf
        for idx in sorted(remaining):
            val = score_matrix(f_curr + f_tol_all[idx])
            if val > best_val:
                best_val = val
                best_idx = idx
        assert best_idx is not None
        chosen.append(best_idx)
        remaining.remove(best_idx)
        f_curr = f_curr + f_tol_all[best_idx]

    for _ in range(3):
        improved = False
        cur_score = score_matrix(f_curr)
        for pos in range(k_target):
            old_idx = chosen[pos]
            f_without = f_curr - f_tol_all[old_idx]
            best_alt = old_idx
            best_alt_score = cur_score
            for cand in sorted(remaining):
                val = score_matrix(f_without + f_tol_all[cand])
                if val > best_alt_score + 1e-11:
                    best_alt_score = val
                    best_alt = cand
            if best_alt != old_idx:
                remaining.add(old_idx)
                remaining.remove(best_alt)
                chosen[pos] = best_alt
                f_curr = f_without + f_tol_all[best_alt]
                cur_score = best_alt_score
                improved = True
        if not improved:
            break

    return sorted(chosen)


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    snapshot_frozen_inputs(OUT_DIR / "frozen_input_hashes.json")

    bundle = load_frozen_bundle()
    theta_7 = bundle["theta_opt"]
    geometry = bundle["geometry"]
    wave_grid = np.arange(200.0, 600.1, 1.0)
    model = ComplexCavityModel8P(wave_grid, geometry)

    # 1) 8P Jacobian step-halving self-check across dl in {0, 0.05} nm and dz_arm in {0, 2.5} um
    jac_checks = {}
    jac_cache = {}
    for dl in (0.0, 0.05):
        for dz in (0.0, 2.5):
            key = f"dl{dl:g}_dz{dz:g}"
            theta_8 = np.append(theta_7, dz)
            ji = compute_complex_jacobians_8p(model, theta_8, linewidth_fwhm_nm=dl)
            jac_checks[key] = ji["step_halving_max_col_rel_diff"]
            jac_cache[(dl, dz)] = ji
            print(f"V2-M1 8P Jacobian step-halving [{key}]: max_rel_diff = {ji['step_halving_max_col_rel_diff']:.3e}")

    rad_diel = Port1Radiometry("Diel_5050")
    v1_m1 = json.loads((V1_OUT / "m1_band_selection_results.json").read_text(encoding="utf-8"))
    v1_cfgs = {
        "FullUV_Eopt_K10": v1_m1["configs"]["Diel_5050|equal_total_power|20s|FullUV_200_600|K10|e_opt"]["wavelengths_nm"],
        "Opt250_Dopt_K10": v1_m1["configs"]["Diel_5050|equal_total_power|20s|NoDUV_250_600|K10|d_opt"]["wavelengths_nm"],
        "Opt250_Dopt_K15": v1_m1["configs"]["Diel_5050|equal_total_power|20s|NoDUV_250_600|K15|d_opt"]["wavelengths_nm"],
        "NUV300_Dopt_K10": v1_m1["configs"]["Diel_5050|equal_total_power|20s|NUV_300_600|K10|d_opt"]["wavelengths_nm"],
    }

    # 2) Evaluate v1's 4 configs upgraded to 8P across regimes
    rows_csv = []
    v1_upgraded = {}
    eval_regimes = [
        ("equal_total_power", 20.0, 0.05, 0.0),
        ("equal_total_power", 1.0, 0.05, 0.0),
        ("equal_total_power", 1.0, 0.05, 2.5),
        ("equal_total_power", 20.0, 0.0, 0.0),
        ("filtered_eq99x", 20.0, 0.05, 0.0),
    ]
    for budget_mode, t_total, dl, dz in eval_regimes:
        ji = jac_cache[(dl, dz)]
        theta_8 = np.append(theta_7, dz)
        for cfg_name, wls in v1_cfgs.items():
            k_val = len(wls)
            idxs = [int(np.argmin(np.abs(wave_grid - w))) for w in wls]
            noise = channel_noise_variances(
                rad_diel, model, theta_8, wave_grid,
                t_total_s=t_total, k_channels=k_val, m_steps=4,
                budget_mode=budget_mode, filter_bw_nm=0.05, linewidth_fwhm_nm=dl,
            )
            f_per_wl = build_per_channel_fisher(ji["j_phys"], noise["var_obs"])
            metrics = evaluate_subset_metrics_7p_and_8p(idxs, f_per_wl, ji["j_scaled"], wave_grid)
            reg_key = f"{cfg_name}|{budget_mode}|{t_total:g}s|dl{dl:g}|dz{dz:g}"
            v1_upgraded[reg_key] = {
                "config": cfg_name,
                "source_type": "v1_upgraded_to_8P",
                "budget_mode": budget_mode,
                "t_total_s": t_total,
                "dl_nm": dl,
                "dz_um": dz,
                "K": k_val,
                **metrics,
            }
            rows_csv.append({
                "config": cfg_name,
                "source_type": "v1_upgraded_to_8P",
                "budget_mode": budget_mode,
                "t_total_s": t_total,
                "dl_nm": dl,
                "dz_um": dz,
                "K": k_val,
                "cond_7p": metrics["cond_scaled_7p"],
                "cond_8p": metrics["cond_scaled_8p"],
                "cond_ratio": metrics["cond_degradation_ratio"],
                "corr_L0_dz": metrics["corr_L0_dz_arm"],
                "crlb7_gap_nm": metrics["crlb_7p_1sigma"]["gap_nm"],
                "crlb8_gap_nm": metrics["crlb_8p_1sigma"]["gap_nm"],
                "degrad_gap": metrics["degradation_8p_over_7p"]["gap_nm"],
                "crlb7_PSS_nm": metrics["crlb_7p_1sigma"]["PSS_nm"],
                "crlb8_PSS_nm": metrics["crlb_8p_1sigma"]["PSS_nm"],
                "degrad_PSS": metrics["degradation_8p_over_7p"]["PSS_nm"],
                "crlb8_dz_arm_nm": metrics["crlb_8p_1sigma"]["dz_arm_nm"],
                "wavelengths_nm": ";".join(f"{w:g}" for w in metrics["wavelengths_nm"]),
            })

    # 3) Re-select optimal 8P bands in 200-600 nm and 250-600 nm for K in {10, 15} under dl=0.05 nm, dz=0 & 2.5 um
    reselected_8p = {}
    band_defs = {
        "FullUV_200_600": (200.0, 600.0),
        "NoDUV_250_600": (250.0, 600.0),
    }
    for dl, dz in ((0.05, 0.0), (0.05, 2.5)):
        ji = jac_cache[(dl, dz)]
        theta_8 = np.append(theta_7, dz)
        for band_name, (w_lo, w_hi) in band_defs.items():
            cand_idx = np.flatnonzero((wave_grid >= w_lo) & (wave_grid <= w_hi))
            for k_val in (10, 15):
                noise_20s = channel_noise_variances(
                    rad_diel, model, theta_8, wave_grid,
                    t_total_s=20.0, k_channels=k_val, m_steps=4,
                    budget_mode="equal_total_power", filter_bw_nm=0.05, linewidth_fwhm_nm=dl,
                )
                f_20s = build_per_channel_fisher(ji["j_phys"], noise_20s["var_obs"])
                for crit in ("e_opt", "d_opt"):
                    sel_idx = select_greedy_and_swap_8p(cand_idx, f_20s, k_val, crit)
                    metrics_20s = evaluate_subset_metrics_7p_and_8p(sel_idx, f_20s, ji["j_scaled"], wave_grid)

                    # Also evaluate 1s equal_total_power & 20s filtered 0.05nm on the selected 8P wavelengths
                    noise_1s = channel_noise_variances(
                        rad_diel, model, theta_8, wave_grid,
                        t_total_s=1.0, k_channels=k_val, m_steps=4,
                        budget_mode="equal_total_power", filter_bw_nm=0.05, linewidth_fwhm_nm=dl,
                    )
                    metrics_1s = evaluate_subset_metrics_7p_and_8p(
                        sel_idx, build_per_channel_fisher(ji["j_phys"], noise_1s["var_obs"]), ji["j_scaled"], wave_grid
                    )
                    noise_filt = channel_noise_variances(
                        rad_diel, model, theta_8, wave_grid,
                        t_total_s=20.0, k_channels=k_val, m_steps=4,
                        budget_mode="filtered_eq99x", filter_bw_nm=0.05, linewidth_fwhm_nm=dl,
                    )
                    metrics_filt = evaluate_subset_metrics_7p_and_8p(
                        sel_idx, build_per_channel_fisher(ji["j_phys"], noise_filt["var_obs"]), ji["j_scaled"], wave_grid
                    )

                    prefix = "FullUV_8P" if band_name == "FullUV_200_600" else "Opt250_8P"
                    cname = f"{prefix}_{'Eopt' if crit=='e_opt' else 'Dopt'}_K{k_val}"
                    rkey = f"{cname}|dl{dl:g}|dz{dz:g}"
                    reselected_8p[rkey] = {
                        "config": cname,
                        "band": band_name,
                        "K": k_val,
                        "criterion": crit,
                        "dl_nm": dl,
                        "dz_um": dz,
                        "20s_equal": metrics_20s,
                        "1s_equal": metrics_1s,
                        "20s_filtered_0p05nm": metrics_filt,
                    }
                    for tag_r, m_obj, b_mode, t_s in (
                        ("20s_equal", metrics_20s, "equal_total_power", 20.0),
                        ("1s_equal", metrics_1s, "equal_total_power", 1.0),
                        ("20s_filtered_0p05nm", metrics_filt, "filtered_eq99x", 20.0),
                    ):
                        rows_csv.append({
                            "config": cname,
                            "source_type": "reselected_8P",
                            "budget_mode": b_mode,
                            "t_total_s": t_s,
                            "dl_nm": dl,
                            "dz_um": dz,
                            "K": k_val,
                            "cond_7p": m_obj["cond_scaled_7p"],
                            "cond_8p": m_obj["cond_scaled_8p"],
                            "cond_ratio": m_obj["cond_degradation_ratio"],
                            "corr_L0_dz": m_obj["corr_L0_dz_arm"],
                            "crlb7_gap_nm": m_obj["crlb_7p_1sigma"]["gap_nm"],
                            "crlb8_gap_nm": m_obj["crlb_8p_1sigma"]["gap_nm"],
                            "degrad_gap": m_obj["degradation_8p_over_7p"]["gap_nm"],
                            "crlb7_PSS_nm": m_obj["crlb_7p_1sigma"]["PSS_nm"],
                            "crlb8_PSS_nm": m_obj["crlb_8p_1sigma"]["PSS_nm"],
                            "degrad_PSS": m_obj["degradation_8p_over_7p"]["PSS_nm"],
                            "crlb8_dz_arm_nm": m_obj["crlb_8p_1sigma"]["dz_arm_nm"],
                            "wavelengths_nm": ";".join(f"{w:g}" for w in m_obj["wavelengths_nm"]),
                        })

    pd.DataFrame(rows_csv).to_csv(OUT_DIR / "m1_8p_crlb_comparison.csv", index=False)
    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "jacobian_step_halving_checks": jac_checks,
        "v1_configs_upgraded_to_8p": v1_upgraded,
        "reselected_8p_configs": reselected_8p,
        "fts_reference_20s_diel5050": v1_m1["fts_reference_53334_bins"]["Diel_5050"],
    }
    atomic_json(OUT_DIR / "m1_8p_band_selection.json", summary)

    print("\n--- V2-M1: v1 Configs Upgraded to 8P (Diel_5050, equal_total_power, 20s, dl=0.05nm, dz=0) ---")
    for cfg_name in v1_cfgs:
        m = v1_upgraded[f"{cfg_name}|equal_total_power|20s|dl0.05|dz0"]
        print(f"  {cfg_name:16s}: cond {m['cond_scaled_7p']:6.2f}->{m['cond_scaled_8p']:7.2f} ({m['cond_degradation_ratio']:5.2f}x) | "
              f"1sig_L0 {m['crlb_7p_1sigma']['gap_nm']:.6f}->{m['crlb_8p_1sigma']['gap_nm']:.6f} nm ({m['degradation_8p_over_7p']['gap_nm']:5.2f}x) | "
              f"1sig_PSS {m['crlb_7p_1sigma']['PSS_nm']:.6f}->{m['crlb_8p_1sigma']['PSS_nm']:.6f} nm ({m['degradation_8p_over_7p']['PSS_nm']:5.2f}x) | "
              f"1sig_dz={m['crlb_8p_1sigma']['dz_arm_nm']:.6f} nm | corr(L0,dz)={m['corr_L0_dz_arm']:+.4f}")

    print("\n--- V2-M1: Re-selected 8P Optimal Configs (20s equal_total_power, dl=0.05nm, dz=0) ---")
    for key, val in reselected_8p.items():
        if "|dz0" in key:
            m = val["20s_equal"]
            print(f"  {val['config']:22s}: cond8={m['cond_scaled_8p']:7.2f} | "
                  f"1sig_L0={m['crlb_8p_1sigma']['gap_nm']:.6f} nm | "
                  f"1sig_PSS={m['crlb_8p_1sigma']['PSS_nm']:.6f} nm | "
                  f"1sig_dz={m['crlb_8p_1sigma']['dz_arm_nm']:.6f} nm | "
                  f"wls={m['wavelengths_nm']}")


if __name__ == "__main__":
    main()
