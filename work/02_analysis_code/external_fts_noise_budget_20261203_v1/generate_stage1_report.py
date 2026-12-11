"""Generate Stage 1 summary figures and consolidated quantitative tables for report & verification."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "work/04_results_and_datasets/external_fts_noise_budget_20261203_v1"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def plot_zero_injection(zero_json: dict):
    methods = zero_json["methods"]
    degs = list(methods.keys())
    labels = [f"Deg {k.split('_')[-1]}" for k in degs]
    gap_shifts = [abs(methods[k]["dtheta_refit"]["gap_nm"]) for k in degs]
    hsq_shifts = [abs(methods[k]["dtheta_refit"]["HSQ_nm"]) for k in degs]
    drho_rms = [methods[k]["spectral_drho_rms"] for k in degs]

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=160)
    x = np.arange(len(degs))
    w = 0.35
    axes[0].bar(x - w / 2, gap_shifts, w, label="|Delta L| (nm)", color="#1f77b4")
    axes[0].bar(x + w / 2, hsq_shifts, w, label="|Delta HSQ| (nm)", color="#ff7f0e")
    axes[0].set_xticks(x, labels)
    axes[0].set_ylabel("Absolute parameter shift (nm)")
    axes[0].set_title("Zero-Injection DC Subtraction: Parameter Shift")
    axes[0].set_yscale("log")
    axes[0].grid(True, alpha=0.3, which="both")
    axes[0].legend()

    axes[1].bar(x, drho_rms, 0.5, color="#2ca02c")
    axes[1].set_xticks(x, labels)
    axes[1].set_ylabel("Spectral ratio RMS difference")
    axes[1].set_title("Zero-Injection DC Subtraction: Spectral Residual")
    axes[1].set_yscale("log")
    axes[1].grid(True, alpha=0.3, which="both")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "zero_injection_dc_control.png")
    plt.close(fig)


def plot_pareto(bias_df: pd.DataFrame, rand_df: pd.DataFrame, det_df: pd.DataFrame):
    med = bias_df[bias_df["tier"] == "medium"].copy()
    # Filter out pure stochastic rows from bias_df (A1) and merge medium random rows
    med_sys = med[med["item_id"] != "A1"][["item_id", "name", "refit_gap_nm", "refit_HSQ_nm", "refit_PSS_nm", "refit_beta_x_deg"]].copy()
    med_sys["gap_abs_nm"] = med_sys["refit_gap_nm"].abs()
    med_sys["kind"] = "Systematic (Medium)"

    # Add random 1-sigma medium rows from rand_df and nominal primary detector (continuous, dt=0.1ms, T=1e-3, 24-bit)
    rand_med = rand_df[rand_df["tier"] == "medium"].copy()
    extra = []
    for _, r in rand_med.iterrows():
        extra.append({
            "item_id": r["item_id"],
            "name": r["item_id"],
            "gap_abs_nm": abs(r["ols_1sigma_gap_nm"]),
            "refit_HSQ_nm": abs(r["ols_1sigma_HSQ_nm"]),
            "kind": "Random 1-sigma (Medium)",
        })
    det_nom = det_df[(det_df["mode"] == "continuous") & (np.isclose(det_df["dt_int_s"], 1e-4)) & (np.isclose(det_df["t_throughput"], 1e-3)) & (det_df["adc_bits"] == 24)]
    if len(det_nom) > 0:
        r = det_nom.iloc[0]
        extra.append({
            "item_id": "E1_T1e-3_20s",
            "name": "Detector E1 (20s, T=1e-3)",
            "gap_abs_nm": abs(r["ols_1sigma_gap_nm"]),
            "refit_HSQ_nm": abs(r["ols_1sigma_HSQ_nm"]),
            "kind": "Random 1-sigma (Medium)",
        })

    comb = pd.concat([med_sys[["item_id", "name", "gap_abs_nm", "refit_HSQ_nm", "kind"]], pd.DataFrame(extra)], ignore_index=True)
    comb_top = comb.sort_values("gap_abs_nm", ascending=True).tail(15)

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.8), dpi=160)
    colors = ["#d62728" if "Systematic" in k else "#1f77b4" for k in comb_top["kind"]]
    axes[0].barh(comb_top["item_id"] + " | " + comb_top["name"].str.slice(0, 26), comb_top["gap_abs_nm"], color=colors)
    axes[0].set_xscale("log")
    axes[0].set_xlabel("|Delta L| or 1-sigma(L) (nm)")
    axes[0].set_title("Top-15 Error Sources on Cavity Length L (Medium Tier)")
    axes[0].grid(True, axis="x", alpha=0.3, which="both")

    comb_hsq = comb.assign(hsq_abs=comb["refit_HSQ_nm"].abs()).sort_values("hsq_abs", ascending=True).tail(15)
    colors_h = ["#ff7f0e" if "Systematic" in k else "#2ca02c" for k in comb_hsq["kind"]]
    axes[1].barh(comb_hsq["item_id"] + " | " + comb_hsq["name"].str.slice(0, 26), comb_hsq["hsq_abs"], color=colors_h)
    axes[1].set_xscale("log")
    axes[1].set_xlabel("|Delta HSQ| or 1-sigma(HSQ) (nm)")
    axes[1].set_title("Top-15 Error Sources on HSQ Thickness (Medium Tier)")
    axes[1].grid(True, axis="x", alpha=0.3, which="both")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "pareto_error_budget.png")
    plt.close(fig)


def plot_zpd_estimators(zpd_df: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=160)
    styles = {
        "real_proj": ("Real-part projection", "-o", "#d62728"),
        "mag_ratio": ("Magnitude ratio |S|/|R|", "--s", "#ff7f0e"),
        "phase_corr": ("Direct linear-phase correction", "-^", "#2ca02c"),
    }
    for est, (lbl, fmt, col) in styles.items():
        sub = zpd_df[zpd_df["estimator"] == est].sort_values("dzpd_nm")
        axes[0].plot(sub["dzpd_nm"], sub["refit_gap_nm"].abs() + 1e-12, fmt, label=lbl, color=col)
        axes[1].plot(sub["dzpd_nm"], sub["refit_HSQ_nm"].abs() + 1e-12, fmt, label=lbl, color=col)

    for ax, title in [(axes[0], "Cavity Length Shift |Delta L| (nm)"), (axes[1], "HSQ Thickness Shift |Delta HSQ| (nm)")]:
        ax.set_xlabel("Sub-step ZPD offset Delta_delta_ZPD (nm)")
        ax.set_ylabel(title)
        ax.set_yscale("log")
        ax.grid(True, alpha=0.3, which="both")
        ax.legend()
    axes[0].set_title("ZPD Offset Sensitivity: Cavity Length")
    axes[1].set_title("ZPD Offset Sensitivity: Film Thickness")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "zpd_three_estimators.png")
    plt.close(fig)


def plot_detector_scan(det_df: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.4), dpi=160)
    cont = det_df[(det_df["mode"] == "continuous") & (det_df["adc_bits"] == 24)]
    step = det_df[(det_df["mode"] == "step") & (det_df["adc_bits"] == 24)]

    for dt, lbl, col in [(1e-5, "Continuous 2s (0.01ms)", "#1f77b4"), (1e-4, "Continuous 20s (0.1ms)", "#ff7f0e"), (1e-3, "Continuous 200s (1.0ms)", "#2ca02c")]:
        sub = cont[np.isclose(cont["dt_int_s"], dt)].sort_values("t_throughput")
        axes[0].loglog(sub["t_throughput"], sub["ols_1sigma_gap_nm"], "-o", label=lbl, color=col)
        axes[1].semilogx(sub["t_throughput"], sub["bins_snr_rho_ge5_all5"] / 53334.0 * 100.0, "-o", label=lbl, color=col)

    sub_step = step[np.isclose(step["dt_int_s"], 1e-4)].sort_values("t_throughput")
    axes[0].loglog(sub_step["t_throughput"], sub_step["ols_1sigma_gap_nm"], "--^", label="Step 0.1ms (+100s settle)", color="#9467bd")
    axes[1].semilogx(sub_step["t_throughput"], sub_step["bins_snr_rho_ge5_all5"] / 53334.0 * 100.0, "--^", label="Step 0.1ms (+100s settle)", color="#9467bd")

    axes[0].set_xlabel("Relative optical throughput T")
    axes[0].set_ylabel("OLS 1-sigma(L) (nm)")
    axes[0].set_title("Cavity Length Precision vs Throughput T")
    axes[0].grid(True, alpha=0.3, which="both")
    axes[0].legend(fontsize=8)

    axes[1].set_xlabel("Relative optical throughput T")
    axes[1].set_ylabel("Bins with SNR(rho) >= 5 across all 5 ROIs (%)")
    axes[1].set_title("Spectral Bin SNR >= 5 Coverage vs T")
    axes[1].grid(True, alpha=0.3, which="both")
    axes[1].legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "detector_throughput_scan.png")
    plt.close(fig)


def main():
    zero_json = json.loads((OUT_DIR / "stage1_zero_injection.json").read_text(encoding="utf-8"))
    bias_df = pd.read_csv(OUT_DIR / "stage1_bias_sweep.csv")
    rand_df = pd.read_csv(OUT_DIR / "stage1_random_ranking.csv")
    det_df = pd.read_csv(OUT_DIR / "stage1_detector_grid.csv")
    zpd_df = pd.read_csv(OUT_DIR / "stage1_zpd_estimators.csv")

    plot_zero_injection(zero_json)
    plot_pareto(bias_df, rand_df, det_df)
    plot_zpd_estimators(zpd_df)
    plot_detector_scan(det_df)
    print("Generated all 4 Stage 1 figures in", FIG_DIR)


if __name__ == "__main__":
    main()
