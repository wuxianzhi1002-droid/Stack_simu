"""Generate 4 publication-grade 300 dpi figures for M1/M2/M3 and perform final frozen-input + SHA-256 manifest audit."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common_unified import (
    CODE_DIR,
    FIG_DIR,
    OUT_DIR,
    REPORT_PATH,
    ROOT,
    atomic_json,
    file_sha256,
    read_json,
    rel_posix,
    snapshot_frozen_inputs,
)

# Clean typography with CJK support on Windows
plt.rcParams.update(
    {
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.2,
        "figure.titlesize": 12.0,
        "figure.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.28,
        "grid.linestyle": "--",
        "savefig.dpi": 300,
    }
)

# Restrained colorblind-friendly palette (Okabe-Ito inspired)
C_BLUE = "#0072B2"
C_ORANGE = "#D55E00"
C_GREEN = "#009E73"
C_PURPLE = "#CC79A7"
C_SKY = "#56B4E9"
C_AMBER = "#E69F00"
C_GRAY = "#666666"
C_DARK = "#222222"


def make_fig1() -> Path:
    df4 = pd.read_csv(OUT_DIR / "m1_m3_4layer_cases.csv")
    sum4 = pd.read_csv(OUT_DIR / "m1_m3_4layer_summary.csv")
    sum5 = pd.read_csv(OUT_DIR / "m1_barc_5layer_summary.csv")

    cfgs = [
        ("Opt250_0p05nm", "Opt250\n0.05 nm\n(基准)"),
        ("VisNIR_400_900_0p05nm", "Vis-NIR\n0.05 nm\n(Etalon)"),
        ("VisNIR_400_900_0p20nm", "Vis-NIR\n0.20 nm\n(去Etalon)"),
        ("PureNIR_700_1650_0p05nm", "Pure-NIR\n0.05 nm\n(Etalon)"),
        ("PureNIR_700_1650_0p50nm", "Pure-NIR\n0.50 nm\n(去Etalon)"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.2), constrained_layout=True)

    # Panel (a): 4-layer |ΔL0| distributions (log y-axis)
    ax = axes[0, 0]
    pos_a01 = np.arange(len(cfgs)) - 0.18
    pos_a11 = np.arange(len(cfgs)) + 0.18
    data_a01 = [df4[(df4["config"] == c) & (df4["regime"] == "A01")]["abs_gap_nm"].values for c, _ in cfgs]
    data_a11 = [df4[(df4["config"] == c) & (df4["regime"] == "A11")]["abs_gap_nm"].values for c, _ in cfgs]

    bp1 = ax.boxplot(data_a01, positions=pos_a01, widths=0.30, patch_artist=True, showfliers=False,
                     medianprops=dict(color=C_DARK, lw=1.4), boxprops=dict(facecolor=C_BLUE, alpha=0.55, edgecolor=C_BLUE))
    bp2 = ax.boxplot(data_a11, positions=pos_a11, widths=0.30, patch_artist=True, showfliers=False,
                     medianprops=dict(color=C_DARK, lw=1.4), boxprops=dict(facecolor=C_GREEN, alpha=0.55, edgecolor=C_GREEN))
    rng = np.random.default_rng(42)
    for idx, (d1, d2) in enumerate(zip(data_a01, data_a11)):
        ax.scatter(pos_a01[idx] + rng.uniform(-0.07, 0.07, len(d1)), np.clip(d1, 0.03, 2000), s=12, color=C_BLUE, alpha=0.75, zorder=3)
        ax.scatter(pos_a11[idx] + rng.uniform(-0.07, 0.07, len(d2)), np.clip(d2, 0.03, 2000), s=12, color=C_GREEN, alpha=0.75, zorder=3)
    ax.axhline(1.0, color=C_ORANGE, ls="--", lw=1.2, label="v4 腔长门禁 (1.0 nm)")
    ax.set_yscale("log")
    ax.set_ylim(0.03, 2500)
    ax.set_xticks(np.arange(len(cfgs)))
    ax.set_xticklabels([lbl for _, lbl in cfgs])
    ax.set_ylabel(r"中心腔长误差 $|\Delta L_0|$ (nm, 对数坐标)")
    ax.set_title("(a) M1 4层 PMMA 腔长误差对比 (n=24 宽膜厚盲评)")
    ax.legend([bp1["boxes"][0], bp2["boxes"][0], ax.lines[-1]], ["A01 无先验", "A11 (0.5 nm 先验)", "1.0 nm 阈值"], loc="upper left", frameon=True)

    # Panel (b): 4-layer max_film_err distributions (log y-axis)
    ax = axes[0, 1]
    f_a01 = [df4[(df4["config"] == c) & (df4["regime"] == "A01")]["max_film_err_nm"].values for c, _ in cfgs]
    f_a11 = [df4[(df4["config"] == c) & (df4["regime"] == "A11")]["max_film_err_nm"].values for c, _ in cfgs]
    bp1 = ax.boxplot(f_a01, positions=pos_a01, widths=0.30, patch_artist=True, showfliers=False,
                     medianprops=dict(color=C_DARK, lw=1.4), boxprops=dict(facecolor=C_BLUE, alpha=0.55, edgecolor=C_BLUE))
    bp2 = ax.boxplot(f_a11, positions=pos_a11, widths=0.30, patch_artist=True, showfliers=False,
                     medianprops=dict(color=C_DARK, lw=1.4), boxprops=dict(facecolor=C_GREEN, alpha=0.55, edgecolor=C_GREEN))
    for idx, (d1, d2) in enumerate(zip(f_a01, f_a11)):
        ax.scatter(pos_a01[idx] + rng.uniform(-0.07, 0.07, len(d1)), np.clip(d1, 0.1, 100), s=12, color=C_BLUE, alpha=0.75, zorder=3)
        ax.scatter(pos_a11[idx] + rng.uniform(-0.07, 0.07, len(d2)), np.clip(d2, 0.1, 100), s=12, color=C_GREEN, alpha=0.75, zorder=3)
    ax.axhline(1.0, color=C_ORANGE, ls="--", lw=1.1, label="1.0 nm")
    ax.axhline(2.0, color=C_AMBER, ls=":", lw=1.2, label="2.0 nm")
    ax.axhline(5.0, color=C_GRAY, ls="-.", lw=1.0, label="5.0 nm")
    ax.set_yscale("log")
    ax.set_ylim(0.15, 110)
    ax.set_xticks(np.arange(len(cfgs)))
    ax.set_xticklabels([lbl for _, lbl in cfgs])
    ax.set_ylabel("四层最大膜厚误差 (nm, 对数坐标)")
    ax.set_title("(b) M1 4层 PMMA 最大膜厚误差对比 (宽狭缝显著收敛)")
    ax.legend([bp1["boxes"][0], bp2["boxes"][0], ax.lines[-3], ax.lines[-2], ax.lines[-1]],
              ["A01 无先验", "A11 (0.5 nm)", "1.0 nm", "2.0 nm", "5.0 nm"], loc="upper left", ncol=2, frameon=True)

    # Panel (c): 4-layer v4_geom_nobhit pass rates + Wilson 95% CI
    ax = axes[1, 0]
    x = np.arange(len(cfgs))
    w_bar = 0.34
    for offset, reg, col, lbl in ((-w_bar / 2, "A01", C_BLUE, "A01 无先验 (v4_geom_nobhit)"),
                                  (+w_bar / 2, "A11", C_GREEN, "A11 0.5 nm 先验 (v4_geom_nobhit)")):
        rates, err_lo, err_hi = [], [], []
        for c, _ in cfgs:
            row = sum4[(sum4["config"] == c) & (sum4["regime"] == reg)].iloc[0]
            r = row["v4_geom_nobhit_rate"] * 100
            rates.append(r)
            err_lo.append(max(0.0, r - row["v4_geom_nobhit_ci_lo"] * 100))
            err_hi.append(max(0.0, row["v4_geom_nobhit_ci_hi"] * 100 - r))
        bars = ax.bar(x + offset, rates, width=w_bar, color=col, alpha=0.82, label=lbl, edgecolor=C_DARK, lw=0.6)
        ax.errorbar(x + offset, rates, yerr=[err_lo, err_hi], fmt="none", ecolor=C_DARK, elinewidth=1.0, capsize=3)
        for b, val, eh in zip(bars, rates, err_hi):
            y_txt = min(val + eh + 1.5, 104.5)
            ax.text(b.get_x() + b.get_width() / 2, y_txt, f"{val:.1f}%", ha="center", va="bottom", fontsize=7.4, fontweight="bold")
    ax.annotate("+50.0 pp", xy=(2 - w_bar / 2, 100.5), xytext=(1.22, 111.5),
                arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.3), color=C_ORANGE, fontweight="bold", fontsize=8.3)
    ax.annotate("+79.2 pp (A11)", xy=(4 + w_bar / 2, 102.5), xytext=(3.0, 112.5),
                arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.3), color=C_ORANGE, fontweight="bold", fontsize=8.3)
    ax.set_ylim(0, 124)
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in cfgs])
    ax.set_ylabel("v4_geom_nobhit 通过率 (%)")
    ax.set_title("(c) M1 4层主门禁通过率与 Wilson 95% CI")
    ax.legend(loc="lower left", frameon=True)

    # Panel (d): 5-layer BARC 9-param comparison
    ax = axes[1, 1]
    b_groups = [
        ("BARC_Opt250_0p05nm", "A01", "BARC Opt250\n0.05 nm (A01)"),
        ("BARC_VisNIR_400_900_0p20nm", "A01", "BARC Vis-NIR\n0.20 nm (A01)"),
        ("BARC_Opt250_0p05nm", "A11", "BARC Opt250\n0.05 nm (A11)"),
        ("BARC_VisNIR_400_900_0p20nm", "A11", "BARC Vis-NIR\n0.20 nm (A11)"),
    ]
    xb = np.arange(len(b_groups))
    wb = 0.25
    metrics_b = [
        ("v4_geom", C_SKY, "v4_geom"),
        ("no_bound_hit", C_AMBER, "no_bound_hit"),
        ("v4_geom_nobhit", C_BLUE, "v4_geom_nobhit (主门禁)"),
    ]
    for m_idx, (mcol, col, mlbl) in enumerate(metrics_b):
        off = (m_idx - 1) * wb
        vals, elo, ehi = [], [], []
        for c, reg, _ in b_groups:
            row = sum5[(sum5["config"] == c) & (sum5["regime"] == reg)].iloc[0]
            r = row[f"{mcol}_rate"] * 100
            vals.append(r)
            elo.append(max(0.0, r - row[f"{mcol}_ci_lo"] * 100))
            ehi.append(max(0.0, row[f"{mcol}_ci_hi"] * 100 - r))
        bars = ax.bar(xb + off, vals, width=wb, color=col, alpha=0.85, label=mlbl, edgecolor=C_DARK, lw=0.6)
        ax.errorbar(xb + off, vals, yerr=[elo, ehi], fmt="none", ecolor=C_DARK, elinewidth=0.9, capsize=2.5)
        for b, val, eh in zip(bars, vals, ehi):
            ax.text(b.get_x() + b.get_width() / 2, val + eh + 1.5, f"{val:.0f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    # Annotate median/Q95 max film error for A01
    r_opt = sum5[(sum5["config"] == "BARC_Opt250_0p05nm") & (sum5["regime"] == "A01")].iloc[0]
    r_vis = sum5[(sum5["config"] == "BARC_VisNIR_400_900_0p20nm") & (sum5["regime"] == "A01")].iloc[0]
    ax.text(1.5, 117.0,
            f"A01 无先验最大膜误 中位/Q95: Opt250={r_opt['max_film_nm_median']:.2f}/{r_opt['max_film_nm_q95']:.2f} nm → "
            f"Vis-NIR={r_vis['max_film_nm_median']:.2f}/{r_vis['max_film_nm_q95']:.2f} nm (避开 UV BARC 强吸收)",
            ha="center", va="center", fontsize=7.6, bbox=dict(boxstyle="round,pad=0.3", fc="#FFF7E6", ec=C_ORANGE, lw=0.8))
    ax.set_ylim(0, 128)
    ax.set_xticks(xb)
    ax.set_xticklabels([lbl for _, _, lbl in b_groups])
    ax.set_ylabel("通过率 (%, n=10 mid_100um)")
    ax.set_title("(d) M1 5层 BARC 9参快检: 避开 UV 吸收区显著改善无先验")
    ax.legend(loc="lower right", frameon=True)

    fig.suptitle("验证 B (M1): 宽狭缝去 RF Etalon 前后 Vis-NIR / Pure-NIR 与 5层 BARC 盲反演实证对比 (口径 II)")
    out = FIG_DIR / "fig1_wideslit_visnir_purenir_comparison.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig2() -> Path:
    s4 = pd.read_csv(OUT_DIR / "m2_prior_sweep_4layer_summary.csv", dtype={"sigma_prior_label": str})
    s5 = pd.read_csv(OUT_DIR / "m2_prior_sweep_5layer_summary.csv", dtype={"sigma_prior_label": str})
    df = pd.concat([s4, s5], ignore_index=True)

    sig_labels = ["0.5", "1.0", "2.0", "3.0", "5.0", "inf"]
    x_pos = np.arange(len(sig_labels))
    x_tick = ["0.5", "1.0", "2.0", "3.0", "5.0", "∞ (无先验)"]

    series = [
        ("Opt250_0p05nm", "4L PMMA Opt250 (0.05 nm)", C_BLUE, "o", "-"),
        ("VisNIR_400_900_0p20nm", "4L PMMA Vis-NIR (0.20 nm)", C_GREEN, "s", "-"),
        ("BARC_Opt250_0p05nm", "5L BARC Opt250 (0.05 nm)", C_ORANGE, "^", "--"),
        ("BARC_VisNIR_400_900_0p20nm", "5L BARC Vis-NIR (0.20 nm)", C_PURPLE, "D", "--"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.0, 8.8), constrained_layout=True)

    # Panel (a): v4_geom_nobhit rate
    ax = axes[0, 0]
    ax.axvspan(-0.3, 4.3, color="#E8F5E9", alpha=0.55, label="实用先验安全平台区 (σ ≤ 5 nm)")
    for cfg, lbl, col, mk, ls in series:
        sub = df[df["config"] == cfg].set_index("sigma_prior_label").loc[sig_labels]
        y = sub["v4_geom_nobhit_rate"].values * 100
        ax.plot(x_pos, y, marker=mk, ls=ls, color=col, lw=2.0, ms=6.5, label=lbl)
    ax.set_ylim(45, 106)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_tick)
    ax.set_xlabel(r"先验标准差 $\sigma_{\mathrm{prior}}$ (nm)")
    ax.set_ylabel("v4_geom_nobhit 通过率 (%)")
    ax.set_title("(a) 主门禁通过率 vs 先验宽度 (σ ≤ 5 nm 全线稳态)")
    ax.legend(loc="lower left", frameon=True, fontsize=7.8)

    # Panel (b): Boundary hit rate (%)
    ax = axes[0, 1]
    for cfg, lbl, col, mk, ls in series:
        sub = df[df["config"] == cfg].set_index("sigma_prior_label").loc[sig_labels]
        bh = (1.0 - sub["no_bound_hit_rate"].values) * 100
        ax.plot(x_pos, bh, marker=mk, ls=ls, color=col, lw=2.0, ms=6.5, label=lbl)
    ax.axvspan(-0.3, 4.3, color="#E8F5E9", alpha=0.55)
    ax.text(2.0, 12.5, "σ ≤ 5.0 nm 时全部 4 组配置\n膜厚触边率均为 0.0% (100% 不触边)",
            ha="center", va="center", fontsize=8.8, fontweight="bold", color="#1B5E20",
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=C_GREEN, lw=1.0))
    ax.set_ylim(-2, 26)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_tick)
    ax.set_xlabel(r"先验标准差 $\sigma_{\mathrm{prior}}$ (nm)")
    ax.set_ylabel("膜厚触搜索箱边界率 (%)")
    ax.set_title("(b) 触边抑制能力: 宽松 5 nm 先验即可根除触边")
    ax.legend(loc="upper left", frameon=True, fontsize=7.8)

    # Panel (c): |ΔL0| median (solid) & Q95 (faded dashed)
    ax = axes[1, 0]
    for cfg, lbl, col, mk, ls in series:
        sub = df[df["config"] == cfg].set_index("sigma_prior_label").loc[sig_labels]
        ax.plot(x_pos, sub["gap_nm_median"].values, marker=mk, ls="-", color=col, lw=1.9, ms=5.8, label=f"{lbl} (中位)")
        ax.plot(x_pos, sub["gap_nm_q95"].values, marker=mk, ls=":", color=col, lw=1.3, ms=4.5, alpha=0.75)
    ax.axhline(1.0, color=C_ORANGE, ls="--", lw=1.2, label="1.0 nm 腔长门禁 (点线为 Q95)")
    ax.set_ylim(0.15, 1.40)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_tick)
    ax.set_xlabel(r"先验标准差 $\sigma_{\mathrm{prior}}$ (nm)")
    ax.set_ylabel(r"腔长误差 $|\Delta L_0|$ (nm)")
    ax.set_title("(c) 腔长误差中位数 (实线) 与 Q95 (点线) 随先验宽度变化")
    ax.legend(loc="upper left", frameon=True, fontsize=7.3, ncol=2)

    # Panel (d): All-film < 1.0 nm & < 2.0 nm pass rates
    ax = axes[1, 1]
    for cfg, lbl, col, mk, _ in series:
        sub = df[df["config"] == cfg].set_index("sigma_prior_label").loc[sig_labels]
        ax.plot(x_pos, sub["all_film_lt_2p0nm_rate"].values * 100, marker=mk, ls="-", color=col, lw=2.0, ms=6.0, label=f"{lbl} (<2 nm)")
        ax.plot(x_pos, sub["all_film_lt_1p0nm_rate"].values * 100, marker=mk, ls="--", color=col, lw=1.3, ms=4.5, alpha=0.72)
    ax.axvline(2.0, color=C_AMBER, ls="-.", lw=1.2, alpha=0.85)
    ax.text(2.08, 92, "σ = 2.0 nm 拐点\n(<2 nm: 67%–90%)", fontsize=8.0, color="#8D5A00", fontweight="bold")
    ax.set_ylim(-5, 108)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_tick)
    ax.set_xlabel(r"先验标准差 $\sigma_{\mathrm{prior}}$ (nm)")
    ax.set_ylabel("全膜层误差通过率 (%)")
    ax.set_title("(d) 膜厚精度拐点: 全膜 <2 nm (实线) 与 <1 nm (虚线)")
    ax.legend(loc="lower left", frameon=True, fontsize=7.5)

    fig.suptitle("验证 B (M2): 同方向配对膜厚先验宽度扫描 (4层 PMMA n=24 与 5层 BARC n=10, 口径 II)")
    out = FIG_DIR / "fig2_prior_width_sweep.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig3() -> Path:
    des = read_json(OUT_DIR / "m1_m3_designs.json")["designs"]
    df4 = pd.read_csv(OUT_DIR / "m1_m3_4layer_cases.csv")
    sum4 = pd.read_csv(OUT_DIR / "m1_m3_4layer_summary.csv")

    fig, axes = plt.subplots(2, 2, figsize=(13.4, 9.2), constrained_layout=True)

    # Panel (a): Spectral placement map
    ax = axes[0, 0]
    ax.axvspan(250, 400, color="#E8DAEF", alpha=0.45, label="UV (<400 nm)")
    ax.axvspan(400, 700, color="#D6EAF8", alpha=0.35, label="Vis (400–700 nm)")
    ax.axvspan(700, 920, color="#FADBD8", alpha=0.35, label="NIR (>700 nm)")

    rows_map = [
        ("Opt250_0p05nm", "无约束 Opt250 (K10, minΔ=3 nm)", C_GRAY),
        ("VisNIR_400_900_0p20nm", "无约束 Vis-NIR (K10, minΔ=2 nm)", C_SKY),
        ("C1_K10", "商用 C1_K10 (零UV, minΔ=22 nm)", C_GREEN),
        ("C1_K8", "商用 C1_K8 (零UV, minΔ=27 nm)", "#117A65"),
        ("C2_K10_zoned", "商用 C2_K10 分区 (minΔ=20 nm)", C_BLUE),
        ("C2_K8_zoned", "商用 C2_K8 分区 (minΔ=20 nm)", C_ORANGE),
    ]
    for y_i, (k, lbl, col) in enumerate(rows_map):
        w = np.asarray(des[k]["wavelengths_nm"])
        dl = np.asarray(des[k]["linewidth_fwhm_nm"])
        ax.hlines(y_i, w.min(), w.max(), color=col, lw=1.0, alpha=0.55)
        m_narrow = dl <= 0.06
        if np.any(m_narrow):
            ax.scatter(w[m_narrow], np.full(m_narrow.sum(), y_i), s=52, marker="s", color=col, edgecolor=C_DARK, lw=0.6, zorder=4)
        if np.any(~m_narrow):
            ax.scatter(w[~m_narrow], np.full((~m_narrow).sum(), y_i), s=58, marker="o", color=col, edgecolor=C_DARK, lw=0.6, zorder=4)
    ax.set_yticks(range(len(rows_map)))
    ax.set_yticklabels([lbl for _, lbl, _ in rows_map], fontsize=8.0)
    ax.set_xlim(245, 925)
    ax.set_xlabel("波长 (nm)  [方块 = 0.05 nm, 圆点 = 0.20 nm]")
    ax.set_title("(a) 商用激光库 C1/C2 选波谱位分布 (满足 ≥15 nm 间距)")
    ax.legend(loc="lower right", ncol=3, fontsize=7.5, frameon=True)

    # Panel (b): Worst condition number & Dichroic combiner efficiency
    ax = axes[0, 1]
    cmp_keys = [
        ("Opt250_0p05nm", "Opt250\n(无约束)"),
        ("VisNIR_400_900_0p20nm", "Vis-NIR\n(无约束)"),
        ("C1_K10", "C1_K10\n(零UV)"),
        ("C1_K8", "C1_K8\n(零UV)"),
        ("C2_K10_zoned", "C2_K10\n(UV+Vis)"),
        ("C2_K8_zoned", "C2_K8\n(UV+Vis)"),
    ]
    x = np.arange(len(cmp_keys))
    kappas = [des[k]["worst_kappa_scaled"] for k, _ in cmp_keys]
    d_min = [des[k]["dichroic_2pct_97_99"]["min_efficiency"] * 100 for k, _ in cmp_keys]
    d_mean = [des[k]["dichroic_2pct_97_99"]["mean_efficiency"] * 100 for k, _ in cmp_keys]

    b1 = ax.bar(x - 0.18, kappas, width=0.34, color=C_BLUE, alpha=0.80, label="6配方最坏条件数 κ_worst (左轴)", edgecolor=C_DARK, lw=0.6)
    ax.set_ylabel("6配方最坏缩放条件数 κ_worst", color=C_BLUE)
    ax.set_ylim(0, 2650)
    for b, val in zip(b1, kappas):
        ax.text(b.get_x() + b.get_width() / 2, val + 45, f"{val:.0f}", ha="center", va="bottom", fontsize=7.6, color=C_BLUE, fontweight="bold")

    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.grid(False)
    ax2.plot(x + 0.18, d_mean, marker="o", color=C_ORANGE, lw=2.0, ms=6.0, label="二向色镜平均效率 (右轴)")
    ax2.plot(x + 0.18, d_min, marker="s", ls="--", color=C_GREEN, lw=1.8, ms=5.5, label="二向色镜最低通道效率 (右轴)")
    for idx_x, (xi, mn, av) in enumerate(zip(x + 0.18, d_min, d_mean)):
        ax2.text(xi, av + 3.0, f"{av:.1f}%", ha="center", va="bottom", fontsize=7.3, color=C_ORANGE, fontweight="bold")
        dy_mn = -4.5 if idx_x not in (2,) else -5.5
        dx_mn = 0.0 if idx_x != 2 else 0.10
        ax2.text(xi + dx_mn, mn + dy_mn, f"{mn:.1f}%", ha="center", va="top", fontsize=7.3, color=C_GREEN, fontweight="bold")
    ax2.set_ylabel("级联二向色镜合束效率 (%, 2%边/97%T/99%R)", color=C_ORANGE)
    ax2.set_ylim(20, 112)
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in cmp_keys])
    ax.set_title("(b) 条件数 vs 商用级联二向色镜合束效率")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.4, frameon=True)

    # Panel (c): M3 24-case blind |ΔL0| boxplots (A01 vs P2p0 vs A11)
    ax = axes[1, 0]
    m3_show = [
        ("C1_K10", "C1_K10\n(0.20 nm)"),
        ("C1_K8", "C1_K8\n(0.20 nm)"),
        ("C2_K10_zoned", "C2_K10\n(分区)"),
        ("C2_K8_zoned", "C2_K8\n(分区)"),
        ("C2_K10_0p05nm", "C2_K10\n(统一0.05)"),
        ("C2_K8_0p05nm", "C2_K8\n(统一0.05)"),
    ]
    xm = np.arange(len(m3_show))
    w_box = 0.24
    reg_cfg = [("A01", -w_box, C_BLUE, "A01 无先验"), ("P2p0", 0.0, C_AMBER, "σ=2.0 nm 先验"), ("A11", +w_box, C_GREEN, "A11 0.5 nm 先验")]
    handles_c = []
    for reg, off, col, rlbl in reg_cfg:
        arrs = [df4[(df4["config"] == c) & (df4["regime"] == reg)]["abs_gap_nm"].values for c, _ in m3_show]
        bp = ax.boxplot(arrs, positions=xm + off, widths=w_box * 0.85, patch_artist=True, showfliers=True,
                        flierprops=dict(marker="o", markersize=3.2, markerfacecolor=col, markeredgecolor=col, alpha=0.7),
                        medianprops=dict(color=C_DARK, lw=1.3), boxprops=dict(facecolor=col, alpha=0.65, edgecolor=col))
        handles_c.append(bp["boxes"][0])
    ax.axhline(1.0, color=C_ORANGE, ls="--", lw=1.2)
    ax.set_ylim(0, 1.85)
    ax.set_xticks(xm)
    ax.set_xticklabels([lbl for _, lbl in m3_show])
    ax.set_ylabel(r"中心腔长误差 $|\Delta L_0|$ (nm)")
    ax.set_title("(c) M3 商用激光 24 例跨工况盲反演腔长误差分布")
    ax.legend(handles_c + [ax.lines[-1]], ["A01 无先验", "σ=2.0 nm 实用先验", "A11 0.5 nm 先验", "1.0 nm 阈值"], loc="upper left", fontsize=7.6, frameon=True)

    # Panel (d): M3 v4_geom_nobhit pass rates + Wilson 95% CI
    ax = axes[1, 1]
    wb = 0.26
    for reg, off, col, rlbl in reg_cfg:
        rates, elo, ehi = [], [], []
        for c, _ in m3_show:
            row = sum4[(sum4["config"] == c) & (sum4["regime"] == reg)].iloc[0]
            r = row["v4_geom_nobhit_rate"] * 100
            rates.append(r)
            elo.append(max(0.0, r - row["v4_geom_nobhit_ci_lo"] * 100))
            ehi.append(max(0.0, row["v4_geom_nobhit_ci_hi"] * 100 - r))
        bars = ax.bar(xm + off, rates, width=wb, color=col, alpha=0.85, label=rlbl, edgecolor=C_DARK, lw=0.6)
        ax.errorbar(xm + off, rates, yerr=[elo, ehi], fmt="none", ecolor=C_DARK, elinewidth=0.9, capsize=2.2)
        for b, val in zip(bars, rates):
            ax.text(b.get_x() + b.get_width() / 2, val - 3.0 if val >= 85 else val + 2.0,
                    f"{val:.0f}", ha="center", va="top" if val >= 85 else "bottom",
                    fontsize=7.0, fontweight="bold", color="white" if (val >= 85 and col != C_AMBER) else C_DARK)
    ax.annotate("分区线宽净增益\n+37.5 pp (A01)", xy=(2 - wb, 100.5), xytext=(3.88, 49.0),
                arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.3, connectionstyle="arc3,rad=0.18"), color=C_ORANGE, fontweight="bold", fontsize=8.0,
                bbox=dict(boxstyle="round,pad=0.25", fc="#FFF7E6", ec=C_ORANGE, lw=0.8))
    ax.set_ylim(35, 110)
    ax.set_xticks(xm)
    ax.set_xticklabels([lbl for _, lbl in m3_show])
    ax.set_ylabel("v4_geom_nobhit 通过率 (%)")
    ax.set_title("(d) M3 商用激光主门禁通过率与 Wilson 95% CI (柱内数值单位: %)")
    ax.legend(loc="lower left", frameon=True, fontsize=7.8)

    fig.suptitle("验证 B (M3): 商用 CW 激光网格约束 (≥15 nm 间距) 与分区线宽 L2 复核 (口径 II, n=24)")
    out = FIG_DIR / "fig3_commercial_laser_grid.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig4() -> Path:
    des = read_json(OUT_DIR / "m1_m3_designs.json")["designs"]
    sum4 = pd.read_csv(OUT_DIR / "m1_m3_4layer_summary.csv")
    m2_4 = pd.read_csv(OUT_DIR / "m2_prior_sweep_4layer_summary.csv", dtype={"sigma_prior_label": str})

    def get_m1_m3(cfg: str, reg: str) -> pd.Series:
        return sum4[(sum4["config"] == cfg) & (sum4["regime"] == reg)].iloc[0]

    def get_p2(cfg: str) -> pd.Series:
        sub = sum4[(sum4["config"] == cfg) & (sum4["regime"] == "P2p0")]
        if len(sub) > 0:
            return sub.iloc[0]
        sub2 = m2_4[(m2_4["config"] == cfg) & (m2_4["sigma_prior_label"] == "2.0")]
        if len(sub2) > 0:
            return sub2.iloc[0]
        return sum4[(sum4["config"] == cfg) & (sum4["regime"] == "A11")].iloc[0]

    archs = [
        ("5a-C1_K8\n(零UV商用二极管)", "C1_K8", 1.5, "全Si商用二极管\n零UV / 8路二向色镜", C_GREEN, "o"),
        ("4b-VisNIR\n(零UV宽狭缝光谱仪)", "VisNIR_400_900_0p20nm", 2.4, "全Si宽狭缝光谱仪\n零UV / 0.20 nm", C_SKY, "s"),
        ("5a-C2_K8\n(UV+Vis分区激光)", "C2_K8_zoned", 3.3, "266/355 DPSS+二极管\n8路分区线宽合束", C_ORANGE, "^"),
        ("5a-C2_K10\n(UV+Vis分区激光)", "C2_K10_zoned", 3.9, "266/355 DPSS+二极管\n10路分区线宽合束", C_BLUE, "D"),
        ("4b-Opt250\n(UV-Vis窄狭缝光谱仪)", "Opt250_0p05nm", 4.6, "UV-Vis窄狭缝光谱仪\n0.05 nm / 精密定标", C_PURPLE, "P"),
        ("4b-PureNIR\n(纯近红外双探)", "PureNIR_700_1650_0p50nm", 4.1, "Si+InGaAs双探\n0.50 nm / 物理病态", C_GRAY, "X"),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(14.2, 6.0), gridspec_kw={"width_ratios": [1.05, 1.25]}, constrained_layout=True)

    # Panel (a): Engineering complexity vs L2 verified v4_geom_nobhit performance
    ax = axes[0]
    for lbl, cfg, comp_x, desc, col, mk in archs:
        r_a01 = get_m1_m3(cfg, "A01")
        r_p2 = get_p2(cfg)
        y_a01 = r_a01["v4_geom_nobhit_rate"] * 100
        y_p2 = r_p2["v4_geom_nobhit_rate"] * 100
        ax.vlines(comp_x, min(y_a01, y_p2), max(y_a01, y_p2), color=col, lw=2.0, alpha=0.65)
        ax.scatter(comp_x, y_a01, s=110, marker=mk, color=col, edgecolor=C_DARK, lw=0.9, zorder=5)
        ax.scatter(comp_x, y_p2, s=85, marker=mk, facecolors="white", edgecolors=col, lw=1.8, zorder=6)
        # Smart non-overlapping annotation offsets
        offsets = {
            "C1_K8": (0.08, -7.8),
            "VisNIR_400_900_0p20nm": (0.08, -8.5),
            "C2_K8_zoned": (-0.65, -9.0),
            "C2_K10_zoned": (-0.05, 3.0),
            "Opt250_0p05nm": (-0.62, -10.5),
            "PureNIR_700_1650_0p50nm": (-0.95, 4.0),
        }
        dx, dy = offsets[cfg]
        p2_lbl = "0.5nm" if cfg == "PureNIR_700_1650_0p50nm" else "2nm"
        ax.text(comp_x + dx, y_a01 + dy, f"{lbl.splitlines()[0]}\nA01:{y_a01:.1f}% / {p2_lbl}:{y_p2:.1f}%",
                fontsize=7.5, color=col, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=col, alpha=0.88, lw=0.7))

    ax.axhline(90.0, color=C_GREEN, ls="--", lw=1.0, alpha=0.7, label="90% 高可靠工程线")
    ax.scatter([], [], s=80, color=C_DARK, label="实心 = 无先验 (A01)")
    ax.scatter([], [], s=80, facecolors="white", edgecolors=C_DARK, lw=1.6, label="空心 = σ=2.0 nm 实用先验 (PureNIR 为 A11)")
    ax.set_xlim(1.0, 5.2)
    ax.set_ylim(50, 108)
    ax.set_xticks([1.5, 2.4, 3.3, 4.1, 4.8])
    ax.set_xticklabels(["低\n(零UV二极管)", "中低\n(零UV光谱仪)", "中\n(UV+Vis激光)", "中高\n(双探NIR)", "高\n(UV窄缝光谱仪)"], fontsize=8.0)
    ax.set_xlabel("光路复杂度 / 紫外光学与定标工程门槛 (定性分档)")
    ax.set_ylabel("L2 实测 v4_geom_nobhit 通过率 (%)")
    ax.set_title("(a) 工程复杂度 vs 实测几何无触边通过率权衡前沿")
    ax.legend(loc="lower left", fontsize=7.6, frameon=True)

    # Panel (b): Multi-metric quantitative decision heatmap
    ax = axes[1]
    row_cfgs = [
        ("5a-C2_K8 分区 (推荐-高精)", "C2_K8_zoned"),
        ("5a-C2_K10 分区 (高精冗余)", "C2_K10_zoned"),
        ("5a-C1_K8 零UV (推荐-零UV)", "C1_K8"),
        ("4b-Opt250 0.05nm (基准)", "Opt250_0p05nm"),
        ("4b-VisNIR 0.20nm (零UV谱)", "VisNIR_400_900_0p20nm"),
        ("4b-PureNIR 0.50nm (仅辅)", "PureNIR_700_1650_0p50nm"),
    ]
    col_labels = [
        "A01 主门禁\n(%)",
        "2nm先验主门禁\n(%)",
        "A01 |ΔL0| Q95\n(nm)",
        "A01 膜<2nm\n(%)",
        "最坏条件数\nκ_worst",
        "二向色镜均值\n(%)",
        "无UV光路\n简化",
    ]
    raw_txt = []
    norm_mat = np.zeros((len(row_cfgs), len(col_labels)), dtype=float)
    for r_i, (_, cfg) in enumerate(row_cfgs):
        r0 = get_m1_m3(cfg, "A01")
        r2 = get_p2(cfg)
        d = des[cfg]
        v0 = r0["v4_geom_nobhit_rate"] * 100
        v2 = r2["v4_geom_nobhit_rate"] * 100
        q95 = r0["gap_nm_q95"]
        f2 = r0["all_film_lt_2p0nm_rate"] * 100
        kap = d["worst_kappa_scaled"]
        dich = d["dichroic_2pct_97_99"]["mean_efficiency"] * 100
        no_uv = 1.0 if min(d["wavelengths_nm"]) >= 375.0 else 0.0

        norm_mat[r_i, 0] = np.clip((v0 - 50) / 50, 0, 1)
        norm_mat[r_i, 1] = np.clip((v2 - 50) / 50, 0, 1)
        norm_mat[r_i, 2] = np.clip((2.5 - q95) / 1.8, 0, 1)
        norm_mat[r_i, 3] = np.clip(f2 / 100, 0, 1)
        norm_mat[r_i, 4] = np.clip((np.log10(12000) - np.log10(kap)) / (np.log10(12000) - np.log10(400)), 0, 1)
        norm_mat[r_i, 5] = np.clip((dich - 45) / 48, 0, 1)
        norm_mat[r_i, 6] = no_uv

        p2_tag = f"{v2:.1f}%" if cfg != "PureNIR_700_1650_0p50nm" else f"{v2:.1f}%*"
        dich_tag = f"{dich:.1f}%" if cfg.startswith(("C1", "C2")) else f"({dich:.0f}%)"
        uv_tag = "是(全Si)" if min(d["wavelengths_nm"]) >= 375.0 and max(d["wavelengths_nm"]) <= 950.0 else ("是(双探)" if no_uv else "含UV")
        raw_txt.append([f"{v0:.1f}%", p2_tag, f"{q95:.2f}", f"{f2:.1f}%", f"{kap:.0f}", dich_tag, uv_tag])

    im = ax.imshow(norm_mat, cmap="YlGn", vmin=0.0, vmax=1.0, aspect="auto")
    ax.grid(False)
    ax.set_xticks(range(len(col_labels)))
    ax.set_xticklabels(col_labels, fontsize=8.0)
    ax.set_yticks(range(len(row_cfgs)))
    ax.set_yticklabels([lbl for lbl, _ in row_cfgs], fontsize=8.4, fontweight="bold")
    for i in range(len(row_cfgs)):
        for j in range(len(col_labels)):
            txt_col = "white" if norm_mat[i, j] > 0.72 else C_DARK
            ax.text(j, i, raw_txt[i][j], ha="center", va="center", fontsize=8.1, fontweight="bold", color=txt_col)
    ax.set_title("(b) 核心候选架构 L2 量化评分总表 (*PureNIR 栏为 0.5 nm 先验; 括号为光谱仪无需合束)")
    cbar = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cbar.set_label("归一化工程表现 (绿=优)", fontsize=8.2)

    fig.suptitle("验证 B 综合工程架构选型总图: 4b 宽狭缝光谱仪 vs 5a 商用 CW 激光合束 (L2 实测边界)")
    out = FIG_DIR / "fig4_architecture_decision_summary.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def seal_and_verify() -> dict:
    # 1) Verify frozen inputs have 0 changes
    frozen_rec = snapshot_frozen_inputs(OUT_DIR / "frozen_input_hashes.json", phase="after")
    assert frozen_rec["zero_changes_verified"], "Frozen input changed!"

    # 2) Seal all newly created files (code + data/figures + report)
    manifest_p = OUT_DIR / "manifest_sha256.json"
    all_files = set(CODE_DIR.rglob("*")) | set(OUT_DIR.rglob("*"))
    if REPORT_PATH.exists():
        all_files.add(REPORT_PATH)
    files = sorted(p for p in all_files if p.is_file() and p != manifest_p)
    if any("__pycache__" in p.parts for p in files):
        raise RuntimeError("Unexpected __pycache__ found in deliverable directory!")

    digests = {rel_posix(p): file_sha256(p) for p in files}
    manifest = {
        "algorithm": "SHA-256",
        "file_count": len(digests),
        "frozen_inputs_verified_count": frozen_rec["count"],
        "frozen_inputs_zero_changes": frozen_rec["zero_changes_verified"],
        "files": digests,
    }
    atomic_json(manifest_p, manifest)

    # 3) Immediate read-back verify
    loaded = read_json(manifest_p)["files"]
    mismatches = [k for k, v in loaded.items() if file_sha256(ROOT / k) != v]
    assert not mismatches, f"Manifest verify mismatch: {mismatches}"
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seal", action="store_true", help="Also run final frozen hash check & SHA-256 manifest seal")
    args = ap.parse_args()

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    f1 = make_fig1()
    f2 = make_fig2()
    f3 = make_fig3()
    f4 = make_fig4()
    print("Generated 4 figures:")
    for f in (f1, f2, f3, f4):
        print(f"  {rel_posix(f)} ({f.stat().st_size / 1024:.1f} KB)")

    if args.seal:
        man = seal_and_verify()
        print(f"Frozen inputs verified: {man['frozen_inputs_verified_count']} files, zero_changes={man['frozen_inputs_zero_changes']}")
        print(f"Manifest sealed & verified: {man['file_count']} files -> {rel_posix(OUT_DIR / 'manifest_sha256.json')}")


if __name__ == "__main__":
    main()
