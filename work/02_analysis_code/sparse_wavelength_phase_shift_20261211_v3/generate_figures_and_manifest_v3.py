"""Generate the 4 scientific figures and seal SHA-256 manifests for Verification B v3."""
from __future__ import annotations

import json
import platform
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy

from common_baseline import (
    CODE_DIR,
    OUT_DIR,
    ROOT,
    atomic_json,
    file_sha256,
    verify_frozen_inputs,
)
from lineshape_and_forward_v3 import lineshape_quadrature_grid

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans", "Arial", "SimHei"],
    "axes.unicode_minus": False,
    "font.size": 8.5,
})


def plot_fig1() -> Path:
    m1 = json.loads((OUT_DIR / "m1_h1_pareto_summary.json").read_text(encoding="utf-8"))
    df_c = pd.DataFrame(m1["crlb_grid"])
    df_mc = pd.DataFrame(m1["mc_groups"])

    fig, axes = plt.subplots(1, 2, figsize=(14.4, 5.5), layout="constrained")
    ax1 = axes[0]
    cfg_styles = [
        ("FullUV_Eopt_K10", "#d62728", "o"),
        ("Opt250_Dopt_K10", "#1f77b4", "s"),
        ("NUV300_Dopt_K10", "#2ca02c", "^"),
    ]
    eta_styles = [(1.0, "-", 1.7), (0.30, "--", 1.5), (0.15, ":", 1.6)]
    for cfg, col, mk in cfg_styles:
        for eta, ls, lw in eta_styles:
            if cfg == "NUV300_Dopt_K10" and eta != 0.30:
                continue
            sub = df_c[(df_c["config"] == cfg) & (df_c["eta_mono"] == eta)].sort_values("t_total_s")
            lbl = f"{cfg.split('_')[0]} eta={eta:.2f}"
            ax1.loglog(sub["t_total_s"], sub["crlb8_gap_nm"], ls=ls, lw=lw, marker=mk, ms=5, color=col, label=lbl)

    ax1.axhline(1.0, color="#b22222", ls="-.", lw=1.0, label="Strict |dL0| limit (1.0 nm)")
    ax1.axhline(0.05, color="#555555", ls=":", lw=1.0, label="0.05 nm CRLB target")
    ax1.set_xlabel("Total Integration Time T_tot (s)")
    ax1.set_ylabel("Linear 8P CRLB 1-sigma_L0 (nm)")
    ax1.set_title("(a) Route H1 (EQ-99X + 0.05 nm) 8P CRLB vs T_tot & Throughput\n(88.2%-99.7% Readout-Noise Dominated; 200 nm Weakest)")
    ax1.set_xticks([1, 5, 20, 60], ["1s", "5s", "20s", "60s"])
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=7.3, ncol=2, loc="lower left")

    ax2 = axes[1]
    wps = ["eta1p00_T20s", "eta0p30_T20s", "eta0p15_T20s", "eta0p30_T05s"]
    wp_lbls = ["eta=1.00\nT=20s", "eta=0.30\nT=20s", "eta=0.15\nT=20s", "eta=0.30\nT=5s"]
    x = np.arange(len(wps))
    width = 0.19
    bars_spec = [
        ("FullUV_Eopt_K10", "C3_free_closedPZT", "geom_pass_rate", "geom_wilson_95", "#ff9896", -1.5, "FullUV C3 Geom"),
        ("FullUV_Eopt_K10", "C4_prior_closedPZT", "strict_pass_rate", "strict_wilson_95", "#d62728", -0.5, "FullUV C4 Strict"),
        ("Opt250_Dopt_K10", "C3_free_closedPZT", "geom_pass_rate", "geom_wilson_95", "#aec7e8", +0.5, "Opt250 C3 Geom"),
        ("Opt250_Dopt_K10", "C4_prior_closedPZT", "strict_pass_rate", "strict_wilson_95", "#1f77b4", +1.5, "Opt250 C4 Strict"),
    ]
    for cfg, reg, rate_col, ci_col, col, pos, lbl in bars_spec:
        sub = df_mc[(df_mc["config"] == cfg) & (df_mc["regime"] == reg)].set_index("workpoint").reindex(wps)
        rates = sub[rate_col].to_numpy() * 100.0
        lo = np.array([c[0] for c in sub[ci_col]]) * 100.0
        hi = np.array([c[1] for c in sub[ci_col]]) * 100.0
        yerr = np.vstack([np.maximum(rates - lo, 0.0), np.maximum(hi - rates, 0.0)])
        ax2.bar(x + pos * width, rates, width=width, color=col, yerr=yerr, capsize=2.5, error_kw={"lw": 0.9}, label=lbl)

    # Annotate floor001 decomposition at eta=0.30 T=20s
    fl_row = df_mc[(df_mc["config"] == "FullUV_Eopt_K10") & (df_mc["workpoint"] == "eta0p30_T20s") & (df_mc["regime"] == "C3_floor001_closedPZT")].iloc[0]
    ax2.scatter([1 - 0.5 * width], [fl_row["strict_pass_rate"] * 100.0], color="#000000", marker="D", s=42, zorder=6,
                label=f"FullUV C3_floor001 Strict ({fl_row['strict_pass_rate']*100:.0f}%)")
    ax2.set_xticks(x, wp_lbls)
    ax2.set_ylim(0, 126)
    ax2.set_ylabel("Pass Rate % (n=20, Wilson 95% CI)")
    ax2.set_title("(b) H1 Full-Coupled 8P Blind Pass Rate Pareto (closedPZT, 0% Skip)\nFloor001 Control Separates Reweight (20%) vs Prior (+45%)")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(fontsize=7.3, ncol=2, loc="upper right")

    fig_dir = OUT_DIR / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    out_path = fig_dir / "fig1_h1_eq99x_monochromator_pareto.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig2() -> Path:
    m2 = json.loads((OUT_DIR / "m2_tolerance_summary.json").read_text(encoding="utf-8"))
    df = pd.DataFrame(m2["groups"])
    rl = m2["wavelength_redlines_pm"]

    fig, axes = plt.subplots(1, 3, figsize=(15.2, 5.1), layout="constrained")

    # Panel (a): Global systematic wavelength offset (pm)
    ax1 = axes[0]
    for cfg, col, mk in (("FullUV_Eopt_K10", "#d62728", "o"), ("Opt250_Dopt_K10", "#1f77b4", "s")):
        s0 = df[(df["study"] == "wl_sys") & (df["config"] == cfg) & (df["pert_mode"] == "zero_coupled")].sort_values("param_value")
        sc3 = df[(df["study"] == "wl_sys") & (df["config"] == cfg) & (df["pert_mode"] == "C3_free_closedPZT")].sort_values("param_value")
        ax1.semilogy(s0["param_value"], np.maximum(s0["gap_abs_median_nm"], 1e-4), f"-{mk}", color=col, lw=1.6, ms=5, label=f"{cfg.split('_')[0]} zero_coupled |dL0|")
        ax1.semilogy(sc3["param_value"], sc3["gap_abs_median_nm"], f"--{mk}", color=col, lw=1.2, alpha=0.75, ms=4, label=f"{cfg.split('_')[0]} C3 median |dL0|")
    x_th = np.linspace(0.5, 20.0, 50)
    ax1.semilogy(x_th, 1e5 * (x_th * 1e-3 / 350.0), ":", color="#444444", lw=1.2, label="Theory L0*dl/lam (350nm)")
    ax1.axhline(0.1, color="#2ca02c", ls=":", lw=1.1, label="0.1 nm |dL0| target")
    ax1.axhline(0.5, color="#b22222", ls="-.", lw=1.1, label="0.5 nm |dL0| redline")
    ax1.axvline(rl["wl_sys|FullUV_Eopt_K10|zero_coupled"]["pm_for_dL_0p5nm"], color="#d62728", ls=":", lw=1.0)
    ax1.annotate(f"0.5nm redline:\n{rl['wl_sys|FullUV_Eopt_K10|zero_coupled']['pm_for_dL_0p5nm']:.2f} pm (FullUV)\n{rl['wl_sys|Opt250_Dopt_K10|zero_coupled']['pm_for_dL_0p5nm']:.2f} pm (Opt250)",
                 xy=(2.1, 0.5), xytext=(6.0, 0.04), arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=7.3,
                 bbox=dict(boxstyle="round,pad=0.25", fc="#fff8e7", ec="#cccccc"))
    ax1.set_xlabel("Systematic Wavelength Offset dl_sys (pm)")
    ax1.set_ylabel("|dL0| Error (nm)")
    ax1.set_title("(a) Systematic Wavelength Shift Redline (~2 pm)")
    ax1.set_ylim(3e-4, 20.0)
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=6.8, loc="lower right")

    # Panel (b): Independent random channel wavelength RMS (pm)
    ax2 = axes[1]
    for cfg, col, mk in (("FullUV_Eopt_K10", "#d62728", "o"), ("Opt250_Dopt_K10", "#1f77b4", "s")):
        s0 = df[(df["study"] == "wl_rand") & (df["config"] == cfg) & (df["pert_mode"] == "zero_coupled")].sort_values("param_value")
        sc3 = df[(df["study"] == "wl_rand") & (df["config"] == cfg) & (df["pert_mode"] == "C3_free_closedPZT")].sort_values("param_value")
        ax2.semilogy(s0["param_value"], s0["gap_abs_median_nm"], f"-{mk}", color=col, lw=1.6, ms=5, label=f"{cfg.split('_')[0]} zero_coupled med")
        ax2.semilogy(s0["param_value"], s0["gap_abs_max_nm"], f":{mk}", color=col, lw=1.0, alpha=0.65, ms=4, label=f"{cfg.split('_')[0]} zero_coupled max")
        ax2.semilogy(sc3["param_value"], sc3["gap_abs_median_nm"], f"--{mk}", color=col, lw=1.2, alpha=0.8, ms=4, label=f"{cfg.split('_')[0]} C3 med")
    ax2.axhline(0.1, color="#2ca02c", ls=":", lw=1.1)
    ax2.axhline(0.5, color="#b22222", ls="-.", lw=1.1)
    ax2.annotate(f"0.5nm redline:\n{rl['wl_rand|FullUV_Eopt_K10|zero_coupled']['pm_for_dL_0p5nm']:.2f} pm (FullUV)\n{rl['wl_rand|Opt250_Dopt_K10|zero_coupled']['pm_for_dL_0p5nm']:.2f} pm (Opt250)",
                 xy=(2.0, 0.5), xytext=(6.2, 0.08), arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=7.3,
                 bbox=dict(boxstyle="round,pad=0.25", fc="#fff8e7", ec="#cccccc"))
    ax2.set_xlabel("Random Per-Channel Wavelength Jitter (pm RMS, n=10)")
    ax2.set_ylabel("|dL0| Error (nm)")
    ax2.set_title("(b) Random Channel Wavelength Tolerance")
    ax2.set_ylim(3e-2, 40.0)
    ax2.grid(which="both", alpha=0.25)
    ax2.legend(fontsize=6.8, loc="lower right")

    # Panel (c): Linewidth calibration mismatch
    ax3 = axes[2]
    for cfg, col, mk in (("FullUV_Eopt_K10", "#d62728", "o"), ("Opt250_Dopt_K10", "#1f77b4", "s")):
        s0 = df[(df["study"] == "lw_mismatch") & (df["config"] == cfg) & (df["pert_mode"] == "zero_coupled")].sort_values("param_value")
        ax3.semilogy(s0["param_value"] * 1000.0, np.maximum(s0["gap_abs_median_nm"], 1e-4), f"-{mk}", color=col, lw=1.6, ms=5, label=f"{cfg.split('_')[0]} |dL0| (zero)")
        ax3.semilogy(s0["param_value"] * 1000.0, np.maximum(s0["max_film_median_nm"], 1e-4), f"--{mk}", color=col, lw=1.3, ms=4, alpha=0.8, label=f"{cfg.split('_')[0]} max_film (zero)")
    ax3.axhline(0.5, color="#8b0000", ls=":", lw=1.2, label="Strict film limit (0.5 nm)")
    ax3.axhline(100.0, color="#000000", ls="-.", lw=1.0, label="Fringe skip (100 nm)")
    ax3.axvline(50.0, color="#2ca02c", ls="--", lw=1.0, label="Nominal 50 pm")
    ax3.set_xlabel("True Source FWHM (pm, Nominal = 50 pm)")
    ax3.set_ylabel("Inversion Error (nm)")
    ax3.set_title("(c) Linewidth Mismatch: Film <= 0.5 nm Requires <= 2% Cal\n(FullUV Fringe-Skips at -30% / +30%)")
    ax3.set_ylim(2e-4, 1.5e5)
    ax3.grid(which="both", alpha=0.25)
    ax3.legend(fontsize=6.8, loc="lower right")

    out_path = OUT_DIR / "figures/fig2_wavelength_linewidth_tolerance.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig3() -> Path:
    df_et = pd.read_csv(OUT_DIR / "m2_rf_etalon_suppression.csv")
    m2 = json.loads((OUT_DIR / "m2_tolerance_summary.json").read_text(encoding="utf-8"))
    df_g = pd.DataFrame(m2["groups"])

    fig, axes = plt.subplots(1, 3, figsize=(15.2, 5.1), layout="constrained")

    # Panel (a): Normalized spectral lineshapes
    ax1 = axes[0]
    styles_ls = [
        ("Gaussian", "#1f77b4", "-"),
        ("Triangular", "#2ca02c", "--"),
        ("SuperGaussian_n4", "#ff7f0e", "-."),
        ("Lorentzian", "#d62728", ":"),
        ("Voigt_80L", "#9467bd", "-"),
    ]
    for ls, col, lstyle in styles_ls:
        lam, wt = lineshape_quadrature_grid(400.0, 0.05, ls, max_opd_nm=200_000.0)
        u = lam - 400.0
        mask = np.abs(u) <= 0.25
        ax1.semilogy(u[mask], np.maximum(wt[mask], 1e-6), linestyle=lstyle, color=col, lw=1.6, label=ls)
    ax1.axvline(-0.025, color="#777777", ls=":", lw=0.8)
    ax1.axvline(+0.025, color="#777777", ls=":", lw=0.8)
    ax1.set_xlim(-0.22, 0.22)
    ax1.set_ylim(1e-3, 30.0)
    ax1.set_xlabel("Wavelength Offset d_lam (nm, FWHM = 0.05 nm)")
    ax1.set_ylabel("Normalized Spectral Density S(d_lam) (1/nm)")
    ax1.set_title("(a) 4 Hardware Lineshapes (+Voigt) at Fixed 0.05 nm FWHM")
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=7.5, loc="upper right")

    # Panel (b): 3 mm RF Etalon visibility vs wavelength
    ax2 = axes[1]
    for ls, col, lstyle in styles_ls:
        sub = df_et[df_et["lineshape"] == ls].sort_values("wl_nm")
        ax2.semilogy(sub["wl_nm"], np.maximum(sub["v_rf_etalon"], 1e-16), linestyle=lstyle, marker="o", ms=3, color=col, lw=1.5, label=ls)
    ax2.set_ylim(1e-12, 0.3)
    ax2.set_xlabel("Wavelength (nm)")
    ax2.set_ylabel("3 mm RF Etalon Coherence Visibility V_RF")
    ax2.set_title("(b) 3 mm RF Window Etalon Leakage by Lineshape Wings\n(Triangular sinc^2 & Flat-Top SG4 Leak Orders Above Gaussian)")
    ax2.grid(which="both", alpha=0.25)
    ax2.legend(fontsize=7.5, loc="lower right")

    # Panel (c): 8P blind inversion error under Gaussian mismatch vs adapted envelope (dT=0.25 K)
    ax3 = axes[2]
    cats = ["Gaussian\n(Matched)", "Triangular\n(Gauss Solv)", "Triangular\n(Adapted)", "SG_n4\n(Gauss Solv)", "SG_n4\n(Adapted)", "Lorentzian\n(Gauss Solv)", "Lorentzian\n(Adapted w25)"]
    x = np.arange(len(cats))
    w_bar = 0.19

    def _get_vals(cfg: str) -> tuple[list[float], list[float]]:
        specs = [
            ("lineshape_mismatch", "Gaussian|dT0.25"),
            ("lineshape_mismatch", "Triangular|dT0.25"),
            ("lineshape_adapted", "Triangular|dT0.25|Triangular"),
            ("lineshape_mismatch", "SuperGaussian_n4|dT0.25"),
            ("lineshape_adapted", "SuperGaussian_n4|dT0.25|SuperGaussian_n4"),
            ("lineshape_mismatch", "Lorentzian|dT0.25"),
            ("lineshape_adapted", "Lorentzian|dT0.25|Lorentzian_win25"),
        ]
        gaps, films = [], []
        for st, lbl in specs:
            row = df_g[(df_g["study"] == st) & (df_g["config"] == cfg) & (df_g["param_label"] == lbl)].iloc[0]
            gaps.append(max(float(row["gap_abs_median_nm"]), 3e-4))
            films.append(max(float(row["max_film_median_nm"]), 3e-4))
        return gaps, films

    g_f, f_f = _get_vals("FullUV_Eopt_K10")
    g_o, f_o = _get_vals("Opt250_Dopt_K10")
    ax3.bar(x - 1.5 * w_bar, g_f, width=w_bar, color="#d62728", label="FullUV |dL0|")
    ax3.bar(x - 0.5 * w_bar, f_f, width=w_bar, color="#ff9896", hatch="//", edgecolor="#d62728", label="FullUV max_film")
    ax3.bar(x + 0.5 * w_bar, g_o, width=w_bar, color="#1f77b4", label="Opt250 |dL0|")
    ax3.bar(x + 1.5 * w_bar, f_o, width=w_bar, color="#aec7e8", hatch="//", edgecolor="#1f77b4", label="Opt250 max_film")
    ax3.set_yscale("log")
    ax3.axhline(0.5, color="#8b0000", ls=":", lw=1.1, label="Strict film limit (0.5 nm)")
    ax3.axhline(100.0, color="#000000", ls="-.", lw=1.0, label="Fringe skip (100 nm)")
    ax3.set_xticks(x, cats, rotation=22, ha="right", fontsize=7.5)
    ax3.set_ylim(2e-4, 1.5e5)
    ax3.set_ylabel("Inversion Error (nm)")
    ax3.set_title("(c) 8P Blind Error (dT=0.25K): Mismatch vs Envelope Adaptation")
    ax3.grid(which="both", axis="y", alpha=0.25)
    ax3.legend(fontsize=6.7, ncol=2, loc="upper left")

    out_path = OUT_DIR / "figures/fig3_lineshape_rf_etalon_leakage.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig4() -> Path:
    m3 = json.loads((OUT_DIR / "m3_h2_rin_speckle_summary.json").read_text(encoding="utf-8"))
    m4 = json.loads((OUT_DIR / "m4_hardware_decision_matrix.json").read_text(encoding="utf-8"))
    df3 = pd.DataFrame(m3["groups"])
    df4 = pd.DataFrame(m4["decision_matrix"])

    fig, axes = plt.subplots(1, 3, figsize=(15.4, 5.4), layout="constrained")

    # Panel (a): H2 Pulse RIN unmonitored vs 16-bit simultaneous monitor
    ax1 = axes[0]
    rin_conds = ["RIN_0.5pct_unmon", "RIN_0.5pct_mon", "RIN_1.5pct_unmon", "RIN_1.5pct_mon", "RIN_3.0pct_unmon", "RIN_3.0pct_mon"]
    rin_lbls = ["0.5%\nUnmon", "0.5%\nMon", "1.5%\nUnmon", "1.5%\nMon", "3.0%\nUnmon", "3.0%\nMon"]
    x1 = np.arange(len(rin_conds))
    w1 = 0.20
    for idx_s, (cfg, reg, col, ci_col, rate_col, pos, lbl) in enumerate([
        ("FullUV_Eopt_K10", "C3_free_closedPZT", "#ff9896", "geom_wilson_95", "geom_pass_rate", -1.5, "FullUV C3 Geom"),
        ("FullUV_Eopt_K10", "C4_prior_closedPZT", "#d62728", "strict_wilson_95", "strict_pass_rate", -0.5, "FullUV C4 Strict"),
        ("Opt250_Dopt_K10", "C3_free_closedPZT", "#aec7e8", "geom_wilson_95", "geom_pass_rate", +0.5, "Opt250 C3 Geom"),
        ("Opt250_Dopt_K10", "C4_prior_closedPZT", "#1f77b4", "strict_wilson_95", "strict_pass_rate", +1.5, "Opt250 C4 Strict"),
    ]):
        sub = df3[(df3["study"] == "h2_pulse_rin") & (df3["config"] == cfg) & (df3["regime"] == reg)].set_index("condition").reindex(rin_conds)
        rates = sub[rate_col].to_numpy() * 100.0
        lo = np.array([c[0] for c in sub[ci_col]]) * 100.0
        hi = np.array([c[1] for c in sub[ci_col]]) * 100.0
        yerr = np.vstack([np.maximum(rates - lo, 0.0), np.maximum(hi - rates, 0.0)])
        ax1.bar(x1 + pos * w1, rates, width=w1, color=col, yerr=yerr, capsize=2, error_kw={"lw": 0.8}, label=lbl)
    ax1.set_xticks(x1, rin_lbls)
    ax1.set_ylim(0, 124)
    ax1.set_ylabel("Pass Rate % (n=20, Wilson 95% CI)")
    ax1.set_title("(a) H2 Pulse RIN (1s): Unmonitored Collapse vs\n16-bit Monitor Stabilization (<=3% RIN)")
    ax1.grid(axis="y", alpha=0.25)
    ax1.legend(fontsize=7.0, ncol=2, loc="upper right")

    # Panel (b): MMF Speckle vs Scheme B Free-Space Direct PD
    ax2 = axes[1]
    sp_conds = ["SchemeB_free_space_0p0pct", "MMF_speckle_0.5pct", "MMF_speckle_1.5pct", "MMF_speckle_3.0pct"]
    sp_lbls = ["Scheme B\nFree-Space\n(0.0%)", "MMF\n0.5%\nSpeckle", "MMF\n1.5%\nSpeckle", "MMF\n3.0%\nSpeckle"]
    x2 = np.arange(len(sp_conds))
    for cfg, reg, col, ci_col, rate_col, pos, lbl in [
        ("FullUV_Eopt_K10", "C3_free_closedPZT", "#ff9896", "geom_wilson_95", "geom_pass_rate", -1.5, "FullUV C3 Geom"),
        ("FullUV_Eopt_K10", "C4_prior_closedPZT", "#d62728", "strict_wilson_95", "strict_pass_rate", -0.5, "FullUV C4 Strict"),
        ("Opt250_Dopt_K10", "C3_free_closedPZT", "#aec7e8", "geom_wilson_95", "geom_pass_rate", +0.5, "Opt250 C3 Geom"),
        ("Opt250_Dopt_K10", "C4_prior_closedPZT", "#1f77b4", "strict_wilson_95", "strict_pass_rate", +1.5, "Opt250 C4 Strict"),
    ]:
        sub = df3[(df3["study"] == "h2_mmf_speckle") & (df3["config"] == cfg) & (df3["regime"] == reg)].set_index("condition").reindex(sp_conds)
        rates = sub[rate_col].to_numpy() * 100.0
        lo = np.array([c[0] for c in sub[ci_col]]) * 100.0
        hi = np.array([c[1] for c in sub[ci_col]]) * 100.0
        yerr = np.vstack([np.maximum(rates - lo, 0.0), np.maximum(hi - rates, 0.0)])
        ax2.bar(x2 + pos * w1, rates, width=w1, color=col, yerr=yerr, capsize=2, error_kw={"lw": 0.8}, label=lbl)
    ax2.annotate("Raw Ø200um NA=0.0125 MMF\nC_sp = 7.2%-21.5% (M1)\n-> Requires Scheme B / Scrambler",
                 xy=(3, 80), xytext=(1.85, 106), fontsize=7.2,
                 bbox=dict(boxstyle="round,pad=0.25", fc="#fff8e7", ec="#cccccc"))
    ax2.set_xticks(x2, sp_lbls)
    ax2.set_ylim(0, 126)
    ax2.set_ylabel("Pass Rate % (n=20, Wilson 95% CI)")
    ax2.set_title("(b) MMF Modal Speckle Degradation vs\nScheme B Free-Space Direct PD on OAP5")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(fontsize=7.0, ncol=2, loc="upper left", framealpha=0.95)

    # Panel (c): Hardware Route H1 / H2 / H3 Matrix
    ax3 = axes[2]
    y = np.arange(len(df4))
    h_bar = 0.34
    geom_pct = df4["c3_free_geom_pass_rate"].to_numpy() * 100.0
    strict_pct = df4["c4_prior_strict_pass_rate"].to_numpy() * 100.0
    ax3.barh(y - h_bar / 2, geom_pct, height=h_bar, color="#2ca02c", alpha=0.85, label="C3 Free Geom Pass %")
    ax3.barh(y + h_bar / 2, strict_pct, height=h_bar, color="#1f77b4", alpha=0.90, label="C4 Prior Strict Pass %")
    for yi, gp, sp, dlm in zip(y, geom_pct, strict_pct, df4["c4_prior_gap_median_nm"]):
        ax3.text(max(gp, sp) + 2.0, yi, f"{gp:.0f}% / {sp:.0f}% (dL={dlm:.2f}nm)", va="center", fontsize=7.0)
    ax3.set_yticks(y, df4["route_id"])
    ax3.invert_yaxis()
    ax3.set_xlim(0, 168)
    ax3.set_xlabel("Pass Rate % (n=20)")
    ax3.set_title("(c) H1 / H2 / H3 Hardware Prototype Route Matrix")
    ax3.grid(axis="x", alpha=0.25)
    ax3.legend(fontsize=7.2, loc="lower right", framealpha=0.95)

    out_path = OUT_DIR / "figures/fig4_h2_rin_speckle_hardware_matrix.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def seal_manifest(figure_paths: list[Path]) -> dict:
    ok, n_frozen = verify_frozen_inputs(OUT_DIR / "frozen_input_hashes.json")
    code_files = sorted(p for p in CODE_DIR.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    out_files = sorted(
        p for p in OUT_DIR.rglob("*")
        if p.is_file() and p.name != "manifest_sha256.json" and "__pycache__" not in p.parts
    )
    manifest = {
        "frozen_inputs_verified": ok,
        "frozen_input_count": n_frozen,
        "python_environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "pandas": pd.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "code_files_sha256": {p.relative_to(ROOT).as_posix(): file_sha256(p) for p in code_files},
        "output_files_sha256": {p.relative_to(ROOT).as_posix(): file_sha256(p) for p in out_files},
        "figure_paths": [p.relative_to(ROOT).as_posix() for p in figure_paths],
    }
    atomic_json(OUT_DIR / "manifest_sha256.json", manifest)
    return manifest


def main() -> None:
    t0 = time.perf_counter()
    figs = [plot_fig1(), plot_fig2(), plot_fig3(), plot_fig4()]
    manifest = seal_manifest(figs)
    print(f"Generated {len(figs)} figures and sealed manifest in {time.perf_counter()-t0:.2f} s.")
    print(f"Verified {manifest['frozen_input_count']} frozen inputs; sealed {len(manifest['code_files_sha256'])} code + {len(manifest['output_files_sha256'])} output files.")


if __name__ == "__main__":
    main()
