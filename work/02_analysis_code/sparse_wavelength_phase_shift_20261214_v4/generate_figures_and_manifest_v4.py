"""Generate the 4 scientific figures, verify all 89 frozen inputs, and seal manifest_sha256.json for Verification B v4."""
from __future__ import annotations

import json
import os
import platform
import sys
import time
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
sys.dont_write_bytecode = True

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
import scipy

from common_baseline_v4 import (
    CODE_DIR_V4,
    OPT_V2_OUT,
    OUT_DIR_V4,
    ROOT,
    atomic_json,
    file_sha256,
    verify_frozen_inputs_v4,
)

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans", "Arial", "SimHei"],
    "axes.unicode_minus": False,
    "font.size": 8.5,
})


def _wilson_err(rates_pct: np.ndarray, ci_list: list[list[float]]) -> np.ndarray:
    lo = np.array([c[0] for c in ci_list]) * 100.0
    hi = np.array([c[1] for c in ci_list]) * 100.0
    return np.vstack([np.maximum(rates_pct - lo, 0.0), np.maximum(hi - rates_pct, 0.0)])


def plot_fig1() -> Path:
    m1 = json.loads((OUT_DIR_V4 / "m1_blind_summary.json").read_text(encoding="utf-8"))
    df_all = pd.DataFrame(m1["overall_groups"])
    df_band = pd.DataFrame(m1["by_band_groups"])

    fig, axes = plt.subplots(1, 3, figsize=(15.4, 5.4), layout="constrained")

    # Panel (a): 2x2 Ablation + Biased Prior (n=30)
    ax1 = axes[0]
    regs = ["A00", "A01", "A10", "A11", "A11_biased"]
    reg_lbls = [
        "A00\nNoPrior\nStatWLS",
        "A01\nNoPrior\nFloor0.01",
        "A10\nUnbPrior\nStatWLS",
        "A11\nUnbPrior\nFloor0.01",
        "A11_bias\nBiasedPr\nFloor0.01",
    ]
    x = np.arange(len(regs))
    w = 0.20
    specs = [
        ("FullUV_Eopt_K10", "geom_pass_rate", "geom_wilson_95", "#ff9896", -1.5, "FullUV Geom"),
        ("FullUV_Eopt_K10", "strict_pass_rate", "strict_wilson_95", "#d62728", -0.5, "FullUV Strict"),
        ("Opt250_Dopt_K10", "geom_pass_rate", "geom_wilson_95", "#aec7e8", +0.5, "Opt250 Geom"),
        ("Opt250_Dopt_K10", "strict_pass_rate", "strict_wilson_95", "#1f77b4", +1.5, "Opt250 Strict"),
    ]
    for cfg, rcol, cicol, col, pos, lbl in specs:
        sub = df_all[df_all["config"] == cfg].set_index("regime").reindex(regs)
        rates = sub[rcol].to_numpy() * 100.0
        yerr = _wilson_err(rates, sub[cicol].tolist())
        ax1.bar(x + pos * w, rates, width=w, color=col, yerr=yerr, capsize=2.2, error_kw={"lw": 0.85}, label=lbl)
    ax1.annotate(
        "A10 == A00:\nHigh SNR swamps\n0.5nm prior without\n0.01 floor",
        xy=(2 - 0.5 * w, 17), xytext=(1.35, 92),
        arrowprops=dict(arrowstyle="->", lw=0.9), fontsize=7.2,
        bbox=dict(boxstyle="round,pad=0.25", fc="#fff8e7", ec="#cccccc"),
    )
    ax1.set_xticks(x, reg_lbls, fontsize=7.5)
    ax1.set_ylim(0, 122)
    ax1.set_ylabel("Pass Rate % (n=30, Wilson 95% CI)")
    ax1.set_title("(a) 2x2 Prior/Floor Ablation & Biased Prior\n(30 Non-Nominal Blind Cases; 0% Skip)")
    ax1.grid(axis="y", alpha=0.25)
    ax1.legend(fontsize=7.0, ncol=2, loc="upper left")

    # Panel (b): Cavity Band Breakdown (50 / 100 / 500 um, n=10 each)
    ax2 = axes[1]
    bands = ["short_50um", "mid_100um", "long_500um"]
    band_lbls = ["Short\n50 um\n[40,60]", "Mid\n100 um\n[90,110]", "Long\n500 um\n[490,510]"]
    xb = np.arange(len(bands))
    specs_b = [
        ("FullUV_Eopt_K10", "A11", "geom_pass_rate", "geom_wilson_95", "#ff9896", -1.5, "FullUV A11 Geom"),
        ("FullUV_Eopt_K10", "A11", "strict_pass_rate", "strict_wilson_95", "#d62728", -0.5, "FullUV A11 Strict"),
        ("Opt250_Dopt_K10", "A11", "geom_pass_rate", "geom_wilson_95", "#aec7e8", +0.5, "Opt250 A11 Geom"),
        ("Opt250_Dopt_K10", "A11", "strict_pass_rate", "strict_wilson_95", "#1f77b4", +1.5, "Opt250 A11 Strict"),
    ]
    for cfg, reg, rcol, cicol, col, pos, lbl in specs_b:
        sub = df_band[(df_band["config"] == cfg) & (df_band["regime"] == reg)].set_index("regime_band").reindex(bands)
        rates = sub[rcol].to_numpy() * 100.0
        yerr = _wilson_err(rates, sub[cicol].tolist())
        ax2.bar(xb + pos * w, rates, width=w, color=col, yerr=yerr, capsize=2.2, error_kw={"lw": 0.85}, label=lbl)
    ax2.set_xticks(xb, band_lbls, fontsize=7.8)
    ax2.set_ylim(0, 122)
    ax2.set_ylabel("Pass Rate % (n=10 per band, Wilson 95% CI)")
    ax2.set_title("(b) Cross-Cavity Blind A11 Performance\n(Off-Center L_true & Random Tilt +-0.015 deg)")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(fontsize=7.0, ncol=2, loc="upper right")

    # Panel (c): Median & Q95 |dL0| and |dPSS| across cavity bands
    ax3 = axes[2]
    for cfg, col, mk in (("FullUV_Eopt_K10", "#d62728", "o"), ("Opt250_Dopt_K10", "#1f77b4", "s")):
        s_a11 = df_band[(df_band["config"] == cfg) & (df_band["regime"] == "A11")].set_index("regime_band").reindex(bands)
        s_a00 = df_band[(df_band["config"] == cfg) & (df_band["regime"] == "A00")].set_index("regime_band").reindex(bands)
        ax3.semilogy(xb, s_a11["gap_abs_median_nm"], f"-{mk}", color=col, lw=1.6, ms=5.5, label=f"{cfg.split('_')[0]} A11 med |dL0|")
        ax3.semilogy(xb, s_a11["gap_abs_q95_nm"], f":{mk}", color=col, lw=1.1, ms=4, alpha=0.7, label=f"{cfg.split('_')[0]} A11 Q95 |dL0|")
        ax3.semilogy(xb, s_a11["PSS_abs_median_nm"], f"--{mk}", color=col, lw=1.3, ms=4.5, alpha=0.85, label=f"{cfg.split('_')[0]} A11 med |dPSS|")
        ax3.semilogy(xb, s_a00["PSS_abs_median_nm"], f"-.{mk}", color=col, lw=1.0, ms=3.5, alpha=0.55, label=f"{cfg.split('_')[0]} A00 med |dPSS|")
    ax3.axhline(1.0, color="#000000", ls="-.", lw=1.0, label="Strict |dL0| limit (1.0 nm)")
    ax3.axhline(0.5, color="#8b0000", ls=":", lw=1.1, label="Strict film limit (0.5 nm)")
    ax3.set_xticks(xb, ["50 um", "100 um", "500 um"])
    ax3.set_ylim(0.1, 8.0)
    ax3.set_ylabel("Absolute Error (nm)")
    ax3.set_title("(c) Cavity-Length Error Scaling (A00 vs A11)\n(500 um Degraded by 1 mm OPD & B3 Air Index)")
    ax3.grid(which="both", alpha=0.25)
    ax3.legend(fontsize=6.5, ncol=2, loc="upper left")

    fig_dir = OUT_DIR_V4 / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    out_path = fig_dir / "fig1_v4_blind_cross_regime_2x2.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig2() -> Path:
    m2 = json.loads((OUT_DIR_V4 / "m2_pzt_hysteresis_creep_summary.json").read_text(encoding="utf-8"))
    df = pd.DataFrame(m2["groups"])
    rl = m2["redlines"]

    fig, axes = plt.subplots(1, 3, figsize=(15.4, 5.2), layout="constrained")

    def _plot_sweep(ax, study_name: str, x_col: str, x_scale: float, xlabel: str, title: str):
        ax_r = ax.twinx()
        for cfg, col, mk in (("FullUV_Eopt_K10", "#d62728", "o"), ("Opt250_Dopt_K10", "#1f77b4", "s")):
            base_z = df[(df["study"] == "baseline") & (df["config"] == cfg) & (df["pert_mode"] == "zero_coupled")]
            sub_z = pd.concat([base_z, df[(df["study"] == study_name) & (df["config"] == cfg) & (df["pert_mode"] == "zero_coupled")]]).sort_values(x_col)
            xs = sub_z[x_col].to_numpy() * x_scale
            ax.plot(xs, sub_z["max_film_median_nm"], f"-{mk}", color=col, lw=1.6, ms=5, label=f"{cfg.split('_')[0]} zero max_film")
            ax.plot(xs, sub_z["gap_abs_median_nm"], f":{mk}", color=col, lw=1.2, ms=4, alpha=0.8, label=f"{cfg.split('_')[0]} zero |dL0|")

            base_f = df[(df["study"] == "baseline") & (df["config"] == cfg) & (df["pert_mode"] == "full_coupled") & (df["regime"] == "A11")]
            sub_f = pd.concat([base_f, df[(df["study"] == study_name) & (df["config"] == cfg) & (df["pert_mode"] == "full_coupled") & (df["regime"] == "A11")]]).sort_values(x_col)
            xs_f = sub_f[x_col].to_numpy() * x_scale
            ax_r.plot(xs_f, sub_f["strict_pass_rate"] * 100.0, f"--{mk}", color=col, lw=1.4, ms=4.5, alpha=0.85, label=f"{cfg.split('_')[0]} A11 strict%")
        ax.axhline(0.5, color="#8b0000", ls=":", lw=1.1, label="Strict film limit (0.5 nm)")
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Zero-Coupled Median Error (nm)")
        ax_r.set_ylabel("Full-Coupled A11 Strict Pass Rate (%)")
        ax.set_ylim(0.0, 1.55)
        ax_r.set_ylim(-5, 108)
        ax.set_title(title)
        ax.grid(alpha=0.25)
        h1, l1 = ax.get_legend_handles_labels()
        h2, l2 = ax_r.get_legend_handles_labels()
        ax.legend(h1 + h2, l1 + l2, fontsize=6.5, loc="center right")

    _plot_sweep(
        axes[0], "hysteresis", "hyst_rel", 100.0,
        "Quadratic PZT Hysteresis h_rel (%)",
        f"(a) PZT Quadratic Hysteresis Redline\n(Zero Film<=0.5nm: <=0.65-0.85%; Open-Loop 1-2% Fails)",
    )
    _plot_sweep(
        axes[1], "creep", "creep_nm", 1.0,
        "Logarithmic PZT Step Creep c_nm (nm)",
        "(b) PZT Step-to-Step Creep Redline\n(Procurement Redline c_nm <= 1.0 nm)",
    )

    # Panel (c): Combined Stress (0.2% hyst + 0.2 nm creep + wl_sys -2..+2 pm)
    ax3 = axes[2]
    sub_c = df[df["study"] == "combined_stress"].sort_values("wl_offset_pm")
    wls_pm = [-2.0, -1.0, 0.0, 1.0, 2.0]
    xc = np.arange(len(wls_pm))
    wc = 0.20
    for cfg, reg, rcol, cicol, col, pos, lbl in [
        ("FullUV_Eopt_K10", "A11", "geom_pass_rate", "geom_wilson_95", "#ff9896", -1.5, "FullUV A11 Geom"),
        ("FullUV_Eopt_K10", "A11", "strict_pass_rate", "strict_wilson_95", "#d62728", -0.5, "FullUV A11 Strict"),
        ("Opt250_Dopt_K10", "A11", "geom_pass_rate", "geom_wilson_95", "#aec7e8", +0.5, "Opt250 A11 Geom"),
        ("Opt250_Dopt_K10", "A11", "strict_pass_rate", "strict_wilson_95", "#1f77b4", +1.5, "Opt250 A11 Strict"),
    ]:
        s = sub_c[(sub_c["config"] == cfg) & (sub_c["regime"] == reg)].set_index("wl_offset_pm").reindex(wls_pm)
        rates = s[rcol].to_numpy() * 100.0
        yerr = _wilson_err(rates, s[cicol].tolist())
        ax3.bar(xc + pos * wc, rates, width=wc, color=col, yerr=yerr, capsize=2.0, error_kw={"lw": 0.8}, label=lbl)
    ax3.set_xticks(xc, [f"{w:+.0f} pm" for w in wls_pm])
    ax3.set_ylim(0, 118)
    ax3.set_ylabel("Pass Rate % (n=10, Wilson 95% CI)")
    ax3.set_xlabel("Systematic Wavelength Offset dl_sys (pm)")
    ax3.set_title("(c) Combined Stress: Closed-Loop PZT (0.2%, 0.2nm)\n+ Wavelength Shift (+-2 pm Drops Geom 90%->50-70%)")
    ax3.grid(axis="y", alpha=0.25)
    ax3.legend(fontsize=6.8, ncol=2, loc="upper right")

    out_path = OUT_DIR_V4 / "figures/fig2_v4_pzt_hysteresis_creep_redlines.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig3() -> Path:
    r_v2 = json.loads((OPT_V2_OUT / "return_fts_verification.json").read_text(encoding="utf-8"))
    k_v2 = json.loads((OPT_V2_OUT / "kohler_verification.json").read_text(encoding="utf-8"))
    m3 = json.loads((OUT_DIR_V4 / "m3_optiland_schemeB_summary.json").read_text(encoding="utf-8"))
    spots = np.load(OUT_DIR_V4 / "m3_schemeB_spots.npz", allow_pickle=False)

    g_r = r_v2["geometry"]
    g_k = k_v2["geometry"]
    g16 = m3["b2_geometries"]["B2_OAP_16x"]
    g24 = m3["b2_geometries"]["B2_OAP_24x"]

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.4), layout="constrained")

    # Panel (a): Top-down X-Y return + Scheme B1 & B2_OAP_16x/24x vs straight +X collision
    ax1 = axes[0]
    def _seg(ax, p1, p2, col, lw=2.0, ls="-", label=None):
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, lw=lw, ls=ls, label=label)

    p_bs1 = g_r["p_bs1_hit"]; p_oap4 = g_r["p_oap4"]; p_bs2 = g_r["p_bs2_front"]
    p_comp = g_r["p_comp_front"]; p_mf = g_r["p_mfixed"]; p_ms = g_r["p_mscan_nom"]
    p_oap5 = g_r["p_oap5"]; p_det = g_r["p_det"]
    _seg(ax1, p_bs1, p_oap4, "#444444", 1.8, "-", "Main Return (BS1->OAP4->BS2->OAP5)")
    _seg(ax1, p_oap4, p_bs2, "#1f77b4", 2.5)
    _seg(ax1, p_bs2, p_mf, "#7f7f7f", 1.8)
    _seg(ax1, p_bs2, p_ms, "#7f7f7f", 1.8)
    _seg(ax1, p_bs2, p_oap5, "#1f77b4", 2.5)
    _seg(ax1, p_oap5, p_det, "#1f77b4", 2.5)

    # Straight +X collision hypothetical
    p_str_end = np.array(p_det) + np.array([290.0, 0.0, 0.0])
    _seg(ax1, p_det, p_str_end, "#d62728", 1.6, "--", "Unfolded +X (Collides OAP4->BS2!)")

    # B2_OAP_16x folded path
    p_r1 = g16["p_r1"]; p_r2 = g16["p_r2"]; p_det2_16 = g16["p_det2"]
    _seg(ax1, p_det, p_r1, "#2ca02c", 2.2, "-", "Scheme B2 Folded OAP_16x (Z=-105mm)")
    _seg(ax1, p_r1, p_r2, "#2ca02c", 2.2)
    _seg(ax1, p_r2, p_det2_16, "#2ca02c", 2.2)

    # Draw Scheme B1 20x20 mm box at p_det
    rect_b1 = mpatches.Rectangle((p_det[0], p_det[1] - 10.0), 15.0, 20.0, fc="#ffbb78", ec="#ff7f0e", lw=1.4, alpha=0.85, label="Scheme B1 (20x20x15 mm)")
    ax1.add_patch(rect_b1)
    rect_b2 = mpatches.Rectangle((p_det2_16[0], p_det2_16[1] - 18.0), 25.0, 36.0, fc="#98df8a", ec="#2ca02c", lw=1.4, alpha=0.85, label="B2_OAP_16x DetArray")
    ax1.add_patch(rect_b2)

    for pt, nm, dx, dy in [
        (p_oap4, "OAP4", -5, -22), (p_bs2, "BS2", -35, 10), (p_oap5, "OAP5", -15, -25),
        (p_det, "p_det\n(Mask)", -35, -32), (p_r1, "OAP_R1", 4, 10), (p_r2, "OAP_R2", -45, 12),
    ]:
        ax1.scatter([pt[0]], [pt[1]], c="#000000", s=22, zorder=5)
        ax1.text(pt[0] + dx, pt[1] + dy, nm, fontsize=7.2)
    ax1.scatter([28.94], [75.66], c="#d62728", marker="X", s=65, zorder=6, label="Straight +X Collision (0.0mm)")
    ax1.set_xlabel("Global X (mm)")
    ax1.set_ylabel("Global Y (mm)")
    ax1.set_title("(a) Top-Down X-Y Layout: B1 vs B2 Folded OAP_16x\n(Unfolded +X Hits OAP4->BS2 at X=28.9, Y=75.7 mm)")
    ax1.set_xlim(-250, 360)
    ax1.set_ylim(-50, 310)
    ax1.grid(alpha=0.25)
    ax1.legend(fontsize=6.5, loc="upper right")

    # Panel (b): Side elevation X-Z projection showing wafer safety (Z<=-15 / -3 mm)
    ax2 = axes[1]
    ax2.axhline(0.0, color="#000000", lw=1.8, label="Wafer Surface (Z = 0)")
    ax2.axhline(-3.0, color="#d62728", ls="--", lw=1.0, label="Fixture Gate (Z <= -3 mm)")
    ax2.axhline(-15.0, color="#ff7f0e", ls=":", lw=1.0, label="Optics Gate (Z <= -15 mm)")
    ax2.plot([p_oap5[0], p_det[0], p_r1[0], p_r2[0], p_det2_16[0]],
             [p_oap5[2], p_det[2], p_r1[2], p_r2[2], p_det2_16[2]], "-o", color="#2ca02c", lw=2.0, ms=4, label="B2_OAP_16x Path (Z=-48.8 -> -105.3)")
    ax2.plot([p_oap4[0], p_bs2[0], p_oap5[0]], [p_oap4[2], p_bs2[2], p_oap5[2]], "--", color="#1f77b4", lw=1.8, label="OAP4->BS2->OAP5 (Z=-48.8 mm)")
    ax2.scatter([g_k["p_m_illum"][0], g_k["p_oap3"][0]], [g_k["p_m_illum"][2], g_k["p_oap3"][2]], c="#7f7f7f", marker="^", s=40, label="M_illum / OAP3 (Y=0, 75.7mm away)")
    b1_zbox = mpatches.Rectangle((p_det[0], p_det[2] - 10.0), 15.0, 20.0, fc="#ffbb78", ec="#ff7f0e", lw=1.2, alpha=0.85)
    ax2.add_patch(b1_zbox)
    b2_zbox = mpatches.Rectangle((p_det2_16[0], p_det2_16[2] - 18.0), 25.0, 36.0, fc="#98df8a", ec="#2ca02c", lw=1.2, alpha=0.85)
    ax2.add_patch(b2_zbox)
    ax2.set_xlabel("Global X (mm)")
    ax2.set_ylabel("Global Z (mm, Air Side < 0)")
    ax2.set_title("(b) X-Z Elevation & Convex-Hull Clearance\n(All B1/B2 Optics <= -40.4 mm, Holders <= -33.4 mm)")
    ax2.set_xlim(-250, 360)
    ax2.set_ylim(-145, 10)
    ax2.grid(alpha=0.25)
    ax2.legend(fontsize=6.5, loc="lower left")

    # Panel (c): Magnified focal-plane footprint (B2_OAP_24x 6.01 mm pitch TO-18 vs C79 Singlet chromatic)
    ax3 = axes[2]
    c24 = np.asarray(g24["det2_centers_400_mm"])
    for j in range(5):
        circ_pd = mpatches.Circle((c24[j, 0], c24[j, 1]), 2.70, fc="none", ec="#555555", ls="--", lw=1.0, label="TO-18 Can (Ø5.4 mm)" if j == 0 else None)
        ax3.add_patch(circ_pd)
        for wl_i, col_w, lbl_w in ((200, "#9467bd", "B2_OAP_24x 200nm"), (400, "#2ca02c", "B2_OAP_24x 400nm"), (600, "#d62728", "B2_OAP_24x 600nm")):
            pts = spots[f"B2_OAP_24x_w{wl_i}_roi{j}"]
            ax3.scatter(pts[:, 0], pts[:, 1], s=1.2, color=col_w, alpha=0.55, label=lbl_w if j == 0 else None)
    ax3.set_aspect("equal")
    ax3.set_xlim(-9.5, 9.5)
    ax3.set_ylim(-9.5, 9.5)
    ax3.set_xlabel("Detector Local X (mm)")
    ax3.set_ylabel("Detector Local Y (mm)")
    ax3.set_title("(c) B2_OAP_24x Focal Array (6.01 mm Pitch)\n200-600nm Chromatic Shift <= 2.8 um; 0/20k Crosstalk")
    ax3.grid(alpha=0.25)
    ax3.legend(fontsize=6.7, loc="upper right", markerscale=3.5)

    out_path = OUT_DIR_V4 / "figures/fig3_v4_schemeB_optiland_3d_layout.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig4() -> Path:
    m3 = json.loads((OUT_DIR_V4 / "m3_optiland_schemeB_summary.json").read_text(encoding="utf-8"))
    df_diff = pd.read_csv(OUT_DIR_V4 / "m3_b1_diffraction_gap.csv")
    df_gh = pd.read_csv(OUT_DIR_V4 / "m3_b1_ghost_tilt.csv")
    df_b2 = pd.read_csv(OUT_DIR_V4 / "m3_b2_relay_comparison.csv")

    fig, axes = plt.subplots(1, 3, figsize=(15.4, 5.2), layout="constrained")

    # Panel (a): B1 z_gap vs Angular Spectrum Diffraction Crosstalk
    ax1 = axes[0]
    styles_w = [(200.0, "#9467bd", "-o"), (300.0, "#1f77b4", "-s"), (400.0, "#2ca02c", "-^"), (600.0, "#d62728", "-D")]
    for wl, col, fmt in styles_w:
        sub = df_diff[(df_diff["wave_nm"] == wl) & (df_diff["z_gap_mm"] > 0)].sort_values("z_gap_mm")
        ax1.semilogy(sub["z_gap_mm"], np.maximum(sub["adj_xt_200um"], 1e-8), fmt, color=col, lw=1.5, ms=4.5, label=f"{int(wl)}nm (Ø200 PD)")
    sub6 = df_diff[(df_diff["wave_nm"] == 600.0) & (df_diff["z_gap_mm"] > 0)].sort_values("z_gap_mm")
    ax1.semilogy(sub6["z_gap_mm"], np.maximum(sub6["adj_xt_230um"], 1e-8), "--D", color="#d62728", lw=1.2, ms=4, alpha=0.7, label="600nm (Ø230 PD)")
    ax1.axhline(1e-4, color="#000000", ls="-.", lw=1.1, label="1e-4 Crosstalk Redline")
    z200 = m3["b1_z_gap_max_for_1e4_xt_600nm_mm"]["pd_200um"]
    ax1.axvline(z200, color="#d62728", ls=":", lw=1.1)
    ax1.annotate(f"600nm <1e-4 limit:\nz_max = {z200:.3f} mm (Ø200)\n{m3['b1_z_gap_max_for_1e4_xt_600nm_mm']['pd_230um']:.3f} mm (Ø230)",
                 xy=(z200, 1e-4), xytext=(0.68, 6e-6),
                 arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=7.2,
                 bbox=dict(boxstyle="round,pad=0.25", fc="#fff8e7", ec="#cccccc"))
    ax1.set_xlabel("Mask-to-PD Gap z_gap (mm)")
    ax1.set_ylabel("Adjacent Pixel Spillover (Diffraction + NA=0.015)")
    ax1.set_title("(a) Scheme B1 Pinhole-to-PD Gap Redline\n(1.0-1.5 mm Packaged Gap Exceeds 1e-4 at 600nm)")
    ax1.set_ylim(5e-8, 5e-3)
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=6.8, loc="lower right")

    # Panel (b): B1 Ghost Retro-Reflection vs PD Chip Tilt
    ax2 = axes[1]
    sub_g = df_gh[df_gh["z_gap_mm"] == 0.5].sort_values("pd_tilt_deg")
    ax2.plot(sub_g["pd_tilt_deg"], sub_g["geom_return_thru_pinhole"] * 100.0, "--o", color="#7f7f7f", lw=1.3, ms=4.5, label="Geom thru Pinhole (%)")
    ax2.plot(sub_g["pd_tilt_deg"], sub_g["geom_return_thru_oap5"] * 100.0, "-s", color="#1f77b4", lw=1.7, ms=5, label="Geom thru OAP5 R_CA (%)")
    ax2.plot(sub_g["pd_tilt_deg"], sub_g["bare_si_55pct_power_thru_oap5"] * 100.0, "-^", color="#d62728", lw=1.5, ms=5, label="Bare-Si (55%) Power thru OAP5")
    ax2.plot(sub_g["pd_tilt_deg"], sub_g["ar_8pct_power_thru_oap5"] * 100.0, "-D", color="#2ca02c", lw=1.5, ms=4.5, label="AR-Si (8%) Power thru OAP5")
    ax2.axvline(3.0, color="#000000", ls=":", lw=1.2)
    ax2.annotate("PD Tilt >= 3.0 deg:\n0 / 20,000 Rays\nReturn Thru OAP5\n(Fwd Blur < 0.1 um)",
                 xy=(3.0, 0.0), xytext=(2.85, 42.0),
                 arrowprops=dict(arrowstyle="->", lw=0.9), fontsize=7.2,
                 bbox=dict(boxstyle="round,pad=0.25", fc="#eef9ee", ec="#88cc88"))
    ax2.set_xlabel("PD Chip Tilt Angle theta_PD (deg, z_gap=0.5 mm)")
    ax2.set_ylabel("Retro-Reflected Ghost Power / Survival (%)")
    ax2.set_title("(b) Scheme B1 PD Tilt Anti-Ghost Suppression\n(>=3 deg Eliminates Primary & Cavity Ghosts)")
    ax2.set_ylim(-5, 105)
    ax2.grid(alpha=0.25)
    ax2.legend(fontsize=6.8, loc="upper right")

    # Panel (c): B1 / B2 / B3 Optical-Mechanical Scorecard (Self-Capture & Crosstalk at Worst Wavelength)
    ax3 = axes[2]
    cats = [
        "B1 BareDie\n(z<=0.3mm,\n3-4deg Tilt)",
        "B2 OAP_16x\n(4.0mm SMD,\nAll-Refl)",
        "B2 OAP_24x\n(6.0mm TO-18,\nAll-Refl)",
        "B2 C79_15x\n(Singlet,\n200nm Chrom)",
        "B3 MMF+Scr\n(200um Fiber,\n>1850 States)",
    ]
    self_pct = [96.71, 100.0, 100.0, 63.98, 98.58]  # B1 600nm 0.3mm diff=96.71%; B3 v2 NA=0.015 min_self_capture=98.58%
    xt_log10 = [
        np.log10(2.48e-5),   # B1 600nm 0.3mm diff
        -6.0,                # 0/20k (<5e-5 floor for display)
        -6.0,                # 0/20k
        np.log10(0.01167),   # C79 200nm 1.17%
        -6.0,                # v2 MMF 0/20k
    ]
    xc3 = np.arange(len(cats))
    w3 = 0.35
    ax3_r = ax3.twinx()
    ax3.bar(xc3 - w3 / 2, self_pct, width=w3, color="#1f77b4", alpha=0.88, label="Worst-WL Self-Capture (%)")
    ax3_r.bar(xc3 + w3 / 2, [max(v + 6.0, 0.2) for v in xt_log10], width=w3, color="#d62728", alpha=0.80, label="Crosstalk Floor (log10 + 6)")
    ax3.set_xticks(xc3, cats, fontsize=7.0)
    ax3.set_ylim(0, 115)
    ax3_r.set_ylim(0, 5.5)
    ax3_r.set_yticks([0, 1, 2, 3, 4], ["<=1e-6", "1e-5", "1e-4", "1e-3", "1e-2"])
    ax3.set_ylabel("Worst-Wavelength Capture (%)")
    ax3_r.set_ylabel("Worst-Case Channel Crosstalk")
    ax3.set_title("(c) Scheme B1 / B2 / B3 Selection Matrix\n(B1 Compact Array vs B2_OAP Discrete Cans)")
    ax3.grid(axis="y", alpha=0.25)
    for xi, sp, xv in zip(xc3, self_pct, xt_log10):
        ax3.text(xi - w3 / 2, sp + 2.0, f"{sp:.1f}%", ha="center", fontsize=6.6)
        xt_lbl = "0/20k" if xv <= -5.9 else f"{10**xv:.1e}"
        ax3_r.text(xi + w3 / 2, max(xv + 6.0, 0.2) + 0.15, xt_lbl, ha="center", fontsize=6.4, color="#8b0000")

    out_path = OUT_DIR_V4 / "figures/fig4_v4_schemeB_crosstalk_gap_straylight.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def seal_manifest(figure_paths: list[Path]) -> dict:
    ok, n_frozen = verify_frozen_inputs_v4(OUT_DIR_V4 / "frozen_input_hashes.json")
    seal = json.loads((OUT_DIR_V4 / "blind_truth_sealed_hashes.json").read_text(encoding="utf-8"))
    assert file_sha256(OUT_DIR_V4 / "blind_truth_table.json") == seal["blind_truth_table_sha256"]
    assert file_sha256(OUT_DIR_V4 / "blind_observations.npz") == seal["blind_observations_npz_sha256"]

    code_files = sorted(p for p in CODE_DIR_V4.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    out_files = sorted(
        p for p in OUT_DIR_V4.rglob("*")
        if p.is_file() and p.name != "manifest_sha256.json" and "__pycache__" not in p.parts
    )
    manifest = {
        "frozen_inputs_verified": ok,
        "frozen_input_count": n_frozen,
        "blind_truth_seal_verified": True,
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
    atomic_json(OUT_DIR_V4 / "manifest_sha256.json", manifest)
    return manifest


def main() -> None:
    t0 = time.perf_counter()
    figs = [plot_fig1(), plot_fig2(), plot_fig3(), plot_fig4()]
    manifest = seal_manifest(figs)
    print(f"Generated {len(figs)} figures and sealed manifest in {time.perf_counter()-t0:.2f} s.")
    print(
        f"Verified {manifest['frozen_input_count']} frozen inputs; "
        f"sealed {len(manifest['code_files_sha256'])} code + {len(manifest['output_files_sha256'])} output files."
    )


if __name__ == "__main__":
    main()
