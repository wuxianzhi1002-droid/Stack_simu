"""Generate 5 publication-grade 300 dpi figures, verify frozen-input after-snapshot,
check zero __pycache__, and emit/verify manifest_sha256.json.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from stage_b_config import (
    FIG_DIR,
    HERE,
    INPUTS_DIR,
    OUT,
    REPORT_PATH,
    ROOT,
    atomic_json,
    file_sha256,
    read_json,
    rel_posix,
    sha256_bytes,
    snapshot_frozen_inputs,
    utc_now_iso,
    verify_file_sha256,
)

# Configure clean typography supporting Chinese & ASCII labels without glyph warnings
plt.rcParams.update(
    {
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "axes.grid": True,
        "grid.alpha": 0.28,
        "grid.linestyle": "--",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.labelsize": 9.5,
        "legend.fontsize": 8.2,
    }
)

C_4B = "#1f77b4"
C_5A = "#d62728"
C_4B_P = "#6baed6"
C_5A_P = "#fc9272"
C_GRAY = "#555555"


def _load_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _find_summary(rows: list[dict], **flt) -> dict:
    hits = [r for r in rows if all(r[k] == v for k, v in flt.items())]
    assert len(hits) == 1, f"Expected 1 summary row for {flt}, got {len(hits)}"
    return hits[0]


def make_fig1_p1_tier0() -> Path:
    lp_rows = _load_csv(INPUTS_DIR / "filter_405nm_od5_table.csv")
    w_lp = np.array([float(r["wavelength_nm"]) for r in lp_rows])
    t_lp = np.array([float(r["transmittance"]) for r in lp_rows])
    uv = read_json(INPUTS_DIR / "uv_405nm_od5_verification.json")
    t0_sum = read_json(OUT / "scores_tier0_summary.json")["summary"]

    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.3), gridspec_kw={"width_ratios": [1.05, 0.95, 1.3]})

    # Panel A: 405 nm / OD 5 filter transmittance (log scale)
    ax = axes[0]
    m = (w_lp >= 385.0) & (w_lp <= 425.0)
    ax.semilogy(w_lp[m], t_lp[m], color="#2ca02c", lw=2.0, label="405 nm / OD 5 表格曲线")
    ax.axvline(400.0, color="#d62728", ls=":", lw=1.3, label="400 nm 零紫外红线")
    ax.axvline(405.0, color="#333333", ls="--", lw=1.2, label="405 nm 截止中心")
    ax.axvline(406.0, color=C_4B, ls="-.", lw=1.1, label="4b 最短通道 406 nm")
    ax.axvline(413.0, color=C_5A, ls="-.", lw=1.1, label="5a 最短通道 413 nm")
    ax.set_ylim(5e-6, 1.8)
    ax.set_xlabel("波长 (nm)")
    ax.set_ylabel("滤光片透射率 T(λ)")
    ax.set_title("(a) 统一 405 nm / OD 5 长通截止表")
    ax.legend(loc="lower right", frameon=True, framealpha=0.9, fontsize=7.6)

    # Panel B: Sample-plane sub-400 nm power ratio (< 1e-4 gate)
    ax = axes[1]
    labels = ["4b\n(0 nm)", "4b\n(-1 nm)", "5a\n(0 nm)", "5a\n(-1 nm)"]
    vals = [
        uv["blue_shift_+0nm"]["4b_EQ99X_sub400_ratio"] * 1e5,
        uv["blue_shift_-1nm"]["4b_EQ99X_sub400_ratio"] * 1e5,
        uv["blue_shift_+0nm"]["5a_K8_margin_worst_minus5nm_sub400_ratio"] * 1e5,
        uv["blue_shift_-1nm"]["5a_K8_margin_worst_minus5nm_sub400_ratio"] * 1e5,
    ]
    colors = [C_4B, C_4B_P, C_5A, C_5A_P]
    bars = ax.bar(labels, vals, color=colors, edgecolor="#222222", width=0.58)
    ax.axhline(10.0, color="#d62728", ls="--", lw=1.5, label=r"门禁上限 $10\times 10^{-5}$ (1e-4)")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.35, f"{v:.2f}", ha="center", va="bottom", fontsize=8.3)
    ax.set_ylim(0, 12.2)
    ax.set_ylabel(r"亚 400 nm 功率占比 ($\times 10^{-5}$)")
    ax.set_title("(b) 样品面 200-400 / 200-1100 nm 预算")
    ax.legend(loc="upper right", frameon=True, framealpha=0.9)

    # Panel C: Tier-0 CSV-table kernel closure (max 5-ROI error, log scale)
    ax = axes[2]
    scens = ["T0_C2_cal", "T0_C3_plus", "T0_C3_minus"]
    slabels = ["T0-C2\n表格核闭合", "T0-C3 (+1σ)\n有界不完美校准", "T0-C3 (-1σ)\n有界不完美校准"]
    x = np.arange(len(scens))
    w = 0.34
    y4 = [next(s["max_5roi_nm"] for s in t0_sum if s["design_key"] == "4b_K10" and s["scenario"] == sc) for sc in scens]
    y5 = [next(s["max_5roi_nm"] for s in t0_sum if s["design_key"] == "5a_K8_margin" and s["scenario"] == sc) for sc in scens]
    b4 = ax.bar(x - w / 2, y4, width=w, color=C_4B, edgecolor="#222222", label="4b_K10 (CSV 表格核)")
    b5 = ax.bar(x + w / 2, y5, width=w, color=C_5A, edgecolor="#222222", label="5a_K8_margin (CSV 表格核)")
    ax.set_yscale("log")
    ax.axhline(1e-3, color="#2ca02c", ls="--", lw=1.2, label="T0-C2 严格闭合线 (0.001 nm)")
    ax.axhline(1.0, color="#ff7f0e", ls=":", lw=1.4, label="T0-C3 几何门禁 (1.0 nm)")
    for bars_g in (b4, b5):
        for b in bars_g:
            h = b.get_height()
            txt = f"{h:.1e}" if h < 1e-3 else f"{h:.3f}"
            ax.text(b.get_x() + b.get_width() / 2, h * 1.45, txt, ha="center", va="bottom", fontsize=7.5)
    ax.set_xticks(x)
    ax.set_xticklabels(slabels)
    ax.set_ylim(1e-11, 5.0)
    ax.set_ylabel("最大五区域腔长误差 max-5ROI (nm)")
    ax.set_title("(c) Tier-0 校准贯通 (n=8；±1σ 为模型压力档位)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, frameon=True, fontsize=7.0)

    fig.tight_layout()
    out = FIG_DIR / "fig1_p1_405nm_tier0_closure.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig2_confirmatory_t1_t2() -> Path:
    srows = read_json(OUT / "scores_stage_b_summary.json")["summary"]
    pinf = read_json(OUT / "paired_inference_stage_b.json")

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.7), gridspec_kw={"width_ratios": [1.35, 1.15, 1.05]})

    # Panel A: Joint hard-gate pass rates + Wilson 95% CI
    ax = axes[0]
    cats = [
        ("M1 轨1\nTier-1 A01", "M1_Track1_Tier1", "A01", "4b_K10", "5a_K8_margin"),
        ("M1 轨1\nTier-1 P2p0", "M1_Track1_Tier1", "P2p0", "4b_K10", "5a_K8_margin"),
        ("M2 轨1\nTier-2 A01", "M2_Track1_Tier2", "A01", "4b_K10", "5a_K8_margin"),
        ("M2 轨1\nTier-2 P2p0", "M2_Track1_Tier2", "P2p0", "4b_K10", "5a_K8_margin"),
        ("M3 轨2\nTier-1 A01", "M3_Track2_Tier1", "A01", "4b_K10", "5a_K8_margin"),
        ("M3 same8\n对照 A01", "M3_Track2_same8_control", "A01", "same8", "same8"),
    ]
    x = np.arange(len(cats))
    w = 0.36
    r4, e4_lo, e4_hi = [], [], []
    r5, e5_lo, e5_hi = [], [], []
    for _lbl, mod, prot, d4, d5 in cats:
        s4 = _find_summary(srows, module=mod, protocol=prot, route="4b", design_key=d4)
        s5 = _find_summary(srows, module=mod, protocol=prot, route="5a", design_key=d5)
        p4 = s4["joint_pass_rate"] * 100
        p5 = s5["joint_pass_rate"] * 100
        r4.append(p4)
        e4_lo.append(max(0.0, p4 - s4["joint_wilson95_low"] * 100))
        e4_hi.append(max(0.0, s4["joint_wilson95_high"] * 100 - p4))
        r5.append(p5)
        e5_lo.append(max(0.0, p5 - s5["joint_wilson95_low"] * 100))
        e5_hi.append(max(0.0, s5["joint_wilson95_high"] * 100 - p5))

    b4 = ax.bar(x - w / 2, r4, width=w, yerr=[e4_lo, e4_hi], capsize=3, color=C_4B, edgecolor="#222222", label="4b_K10 (含 same8 对照)")
    b5 = ax.bar(x + w / 2, r5, width=w, yerr=[e5_lo, e5_hi], capsize=3, color=C_5A, edgecolor="#222222", label="5a_K8_margin (含 same8)")
    ax.axhline(91.67, color="#2ca02c", ls="--", lw=1.1, label="44/48 参考线 (Wilson下限80.45%)")
    ax.axhline(83.33, color="#ff7f0e", ls=":", lw=1.2, label="40/48 参考线 (Wilson下限70.42%)")
    for bars_g, vals, errs_hi in ((b4, r4, e4_hi), (b5, r5, e5_hi)):
        for b, v, eh in zip(bars_g, vals, errs_hi):
            ax.text(b.get_x() + b.get_width() / 2, v + eh + 1.8, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.0)
    ax.set_xticks(x)
    ax.set_xticklabels([c[0] for c in cats], fontsize=8.0)
    ax.set_ylim(0, 118)
    ax.set_ylabel("联立硬门禁通过率 (%) [Wilson 95% CI]")
    ax.set_title("(a) 主确认轨 1 与探索性轨 2 联立通过率")
    ax.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.3)

    # Panel B: Median & Q95 max_5roi_nm on M1/M2/M3
    ax = axes[1]
    sub_cats = cats[:5]
    xs = np.arange(len(sub_cats))
    m4 = [_find_summary(srows, module=c[1], protocol=c[2], route="4b", design_key=c[3])["roi5_max_median_nm"] for c in sub_cats]
    q4 = [_find_summary(srows, module=c[1], protocol=c[2], route="4b", design_key=c[3])["roi5_max_q95_nm"] for c in sub_cats]
    m5 = [_find_summary(srows, module=c[1], protocol=c[2], route="5a", design_key=c[4])["roi5_max_median_nm"] for c in sub_cats]
    q5 = [_find_summary(srows, module=c[1], protocol=c[2], route="5a", design_key=c[4])["roi5_max_q95_nm"] for c in sub_cats]
    ax.scatter(xs - 0.14, m4, color=C_4B, s=42, marker="o", zorder=4, label="4b 中位数")
    ax.scatter(xs - 0.14, q4, color=C_4B, s=48, marker="^", zorder=4, label="4b Q95")
    ax.vlines(xs - 0.14, m4, q4, color=C_4B, lw=1.8, alpha=0.8)
    ax.scatter(xs + 0.14, m5, color=C_5A, s=42, marker="o", zorder=4, label="5a 中位数")
    ax.scatter(xs + 0.14, q5, color=C_5A, s=48, marker="^", zorder=4, label="5a Q95")
    ax.vlines(xs + 0.14, m5, q5, color=C_5A, lw=1.8, alpha=0.8)
    ax.axhline(2.5, color="#d62728", ls="--", lw=1.4, label="五区域硬门槛 2.5 nm")
    ax.set_yscale("log")
    ax.set_ylim(min(0.55, 0.8 * min(m4 + m5)), max(6.2, 1.25 * max(q4 + q5)))
    ax.set_xticks(xs)
    ax.set_xticklabels([c[0] for c in sub_cats], fontsize=7.8)
    ax.set_ylabel("五区域最大误差 max-5ROI (nm)")
    ax.set_title("(b) max-5ROI 中位数与 Q95")
    ax.legend(loc="upper left", ncol=2, frameon=True, framealpha=0.9, fontsize=7.2)

    # Panel C: Paired pass-rate difference (4b - 5a) with stratified bootstrap 95% CI
    ax = axes[2]
    p_entries = [
        ("M1 Tier-1 A01\n(主确认 #1)", pinf["primary_confirmatory_fwer_0p05"]["M1_Track1_Tier1_A01_4b_vs_5a"]),
        ("M2 Tier-2 A01\n(主确认 #2)", pinf["primary_confirmatory_fwer_0p05"]["M2_Track1_Tier2_A01_4b_vs_5a"]),
        ("M1 Tier-1 P2p0\n(探索性)", pinf["exploratory_paired"]["M1_Track1_Tier1_P2p0_4b_vs_5a"]),
        ("M2 Tier-2 P2p0\n(探索性)", pinf["exploratory_paired"]["M2_Track1_Tier2_P2p0_4b_vs_5a"]),
        ("M3 轨2 A01\n(探索性)", pinf["exploratory_paired"]["M3_Track2_Tier1_A01_4b_vs_5a"]),
    ]
    yp = np.arange(len(p_entries))
    diffs = [e[1]["rate_diff_a_minus_b"] * 100 for e in p_entries]
    lo_e = [max(0.0, d - e[1]["rate_diff_boot_95ci"][0] * 100) for d, e in zip(diffs, p_entries)]
    hi_e = [max(0.0, e[1]["rate_diff_boot_95ci"][1] * 100 - d) for d, e in zip(diffs, p_entries)]
    cols_p = ["#2ca02c" if i < 2 else "#7f7f7f" for i in range(len(p_entries))]
    ax.axvline(0.0, color="#222222", ls="--", lw=1.2)
    for i, (d, l, h, c, (lbl, rec)) in enumerate(zip(diffs, lo_e, hi_e, cols_p, p_entries)):
        ax.errorbar(d, i, xerr=[[l], [h]], fmt="o", color=c, capsize=4, lw=2.0, markersize=6)
        p_txt = f"p_H={rec['holm_bonferroni_p_adj']:.3f}" if "holm_bonferroni_p_adj" in rec else f"p={rec['mcnemar_exact_p']:.3f}"
        ax.text(d, i - 0.30, f"{d:+.1f}% ({p_txt})", ha="center", va="top", fontsize=7.5)
    ax.set_yticks(yp)
    ax.set_yticklabels([e[0] for e in p_entries], fontsize=8.0)
    ax.set_ylim(len(p_entries) - 0.35, -0.78)
    ax.set_xlabel("配对通过率差 4b − 5a (% 百分点, 分层 Bootstrap 95% CI)")
    ax.set_title("(c) 配对通过率差与 Holm-Bonferroni 检验")

    fig.tight_layout()
    out = FIG_DIR / "fig2_confirmatory_track1_and_track2.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig3_m4_drift() -> Path:
    srows = read_json(OUT / "scores_stage_b_summary.json")["summary"]
    modes = [
        ("additive_common", "(a) 加性共模漂移 a(t)"),
        ("axis_scale", "(b) 轴尺度漂移 b(t)·(λ − 650 nm)"),
        ("channel_independent_zero_mean", "(c) 通道独立零均值漂移 ε_k"),
        ("joint", "(d) 联合漂移 (共模+尺度+独立+帧抖)"),
    ]
    pms = [1.0, 2.0, 5.0]
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 7.6))

    for ax, (mode, title) in zip(axes.ravel(), modes):
        p4, p5, q4, q5 = [], [], [], []
        for pm in pms:
            s4 = _find_summary(srows, module="M4_Wavelength_Drift", design_key="4b_K10", wl_drift_mode=mode, wl_drift_pm=pm)
            s5 = _find_summary(srows, module="M4_Wavelength_Drift", design_key="5a_K8_margin", wl_drift_mode=mode, wl_drift_pm=pm)
            p4.append(s4["joint_pass_rate"] * 100)
            p5.append(s5["joint_pass_rate"] * 100)
            q4.append(s4["roi5_max_q95_nm"])
            q5.append(s5["roi5_max_q95_nm"])

        l1 = ax.plot(pms, p4, "-o", color=C_4B, lw=2.0, ms=6, label="4b_K10 通过率 (%)")
        l2 = ax.plot(pms, p5, "-s", color=C_5A, lw=2.0, ms=6, label="5a_K8_margin 通过率 (%)")
        ax.set_ylim(-5, 110)
        ax.set_xticks(pms)
        ax.set_xticklabels(["±1 pm", "±2 pm", "±5 pm"])
        ax.set_ylabel("联立硬门禁通过率 (%)")
        ax.set_title(title)

        ax2 = ax.twinx()
        ax2.spines["top"].set_visible(False)
        ax2.grid(False)
        l3 = ax2.plot(pms, q4, "--^", color=C_4B_P, lw=1.6, ms=5.5, label="4b Q95 max-5ROI (nm)")
        l4 = ax2.plot(pms, q5, "--v", color=C_5A_P, lw=1.6, ms=5.5, label="5a Q95 max-5ROI (nm)")
        ax2.axhline(2.5, color="#888888", ls=":", lw=1.2)
        ax2.set_yscale("log")
        ax2.set_ylabel("Q95 max-5ROI (nm)", color="#444444")
        if mode == "additive_common":
            shared_lns = l1 + l2 + l3 + l4

    fig.legend(shared_lns, [l.get_label() for l in shared_lns], loc="upper center", bbox_to_anchor=(0.5, 0.965), ncol=4, frameon=True, framealpha=0.95, fontsize=8.5)
    fig.suptitle("M4 波长漂移（±1 / ±2 / ±5 pm 为模型压力档位，n=24）", y=1.005, fontsize=11.5)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    out = FIG_DIR / "fig3_m4_wavelength_drift_levels.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig4_m5_m6() -> Path:
    srows = read_json(OUT / "scores_stage_b_summary.json")["summary"]
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.6), gridspec_kw={"width_ratios": [1.15, 1.15, 1.1]})

    # Panel A: M5 5a fiber frontends joint pass rate vs 4D speckle
    ax = axes[0]
    fes = [("FS", "#1f77b4", "o", "FS 自由空间基线"),
           ("F1", "#2ca02c", "s", "F1 双支路SM/PM+1DM"),
           ("F3", "#ff7f0e", "^", "F3 1×8 MMF开关(±0.46%)+扰模"),
           ("F4", "#d62728", "D", "F4 8×1 MMF合束(515封顶)+扰模")]
    sps = [0.0, 1.0, 3.0]
    for fe, col, mk, lbl in fes:
        rates = [_find_summary(srows, module="M5_5a_Fiber_Speckle", frontend_5a=fe, speckle_pct=sp)["joint_pass_rate"] * 100 for sp in sps]
        ax.plot(sps, rates, f"-{mk}", color=col, lw=2.0, ms=6.2, label=lbl)
    ax.set_xticks(sps)
    ax.set_xticklabels(["0%", "1%", "3%"])
    ax.set_ylim(-5, 110)
    ax.set_xlabel("复场 RMS 模型压力档位 (%)")
    ax.set_ylabel("5a_K8_margin 联立通过率 (%)")
    ax.set_title("(a) M5: 5a 四类前端联立通过率退化 (n=24)")
    ax.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.6)

    # Panel B: M5 Q95 max_5roi_nm vs 4D speckle
    ax = axes[1]
    for fe, col, mk, lbl in fes:
        q95s = [_find_summary(srows, module="M5_5a_Fiber_Speckle", frontend_5a=fe, speckle_pct=sp)["roi5_max_q95_nm"] for sp in sps]
        ax.plot(sps, q95s, f"-{mk}", color=col, lw=2.0, ms=6.2, label=fe)
    ax.axhline(2.5, color="#333333", ls="--", lw=1.3, label="五区域硬门槛 2.5 nm")
    ax.set_yscale("log")
    ax.set_xticks(sps)
    ax.set_xticklabels(["0%", "1%", "3%"])
    ax.set_xlabel("复场 RMS 模型压力档位 (%)")
    ax.set_ylabel("Q95 max-5ROI (nm)")
    ax.set_title("(b) M5: 5a 四类前端 Q95 五区域误差")
    ax.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.8)

    # Panel C: M6 4b light sources (EQ-99X vs Xenon 75W vs Halogen 3200K)
    ax = axes[2]
    srcs = [
        ("EQ-99X\nLDLS", "M1_Track1_Tier1", "EQ99X_LDLS"),
        ("75W 氙灯\nXenon", "M6_4b_Source_Comparison", "Xenon_Arc_75W"),
        ("卤钨灯\nQTH 3200K", "M6_4b_Source_Comparison", "Halogen_QTH_3200K"),
    ]
    x = np.arange(len(srcs))
    w = 0.34
    pa01 = [_find_summary(srows, module=m, protocol="A01", design_key="4b_K10", source_4b=s)["joint_pass_rate"] * 100 for _, m, s in srcs]
    pp20 = [_find_summary(srows, module=m, protocol="P2p0", design_key="4b_K10", source_4b=s)["joint_pass_rate"] * 100 for _, m, s in srcs]
    ne_m = [_find_summary(srows, module=m, protocol="A01", design_key="4b_K10", source_4b=s)["total_mod_electrons_roi_mean"] for _, m, s in srcs]
    b1 = ax.bar(x - w / 2, pa01, width=w, color=C_4B, edgecolor="#222222", label="A01 无先验通过率")
    b2 = ax.bar(x + w / 2, pp20, width=w, color=C_4B_P, edgecolor="#222222", label="P2p0 (2 nm) 通过率")
    for b, v in zip(b1, pa01):
        ax.text(b.get_x() + b.get_width() / 2, v + 2.2, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.8)
    for b, v in zip(b2, pp20):
        ax.text(b.get_x() + b.get_width() / 2, v + 2.2, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{lbl}\n({ne:.1e} e-)" for (lbl, _, _), ne in zip(srcs, ne_m)], fontsize=8.0)
    ax.set_ylim(0, 114)
    ax.set_ylabel("4b_K10 联立硬门禁通过率 (%)")
    ax.set_title("(c) M6: 4b 光源通量与通过率对照 (n=48)")
    ax.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.8)

    fig.tight_layout()
    out = FIG_DIR / "fig4_m5_fiber_speckle_and_m6_sources.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig5_paired_strata_and_8param() -> Path:
    crows = _load_csv(OUT / "scores_stage_b_cases.csv")
    srows = read_json(OUT / "scores_stage_b_summary.json")["summary"]

    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.6), gridspec_kw={"width_ratios": [1.0, 1.0, 1.25]})
    strata_colors = {
        "nominal_interior": ("#1f77b4", "常规内部 (16)"),
        "near_gap_and_film_boundary": ("#d62728", "近腔长/膜厚边界 (12)"),
        "large_tilt_and_arm_stress": ("#2ca02c", "大倾角/大参考臂 (10)"),
        "recipe_weak_and_strong_extremes": ("#9467bd", "配方极值 (10)"),
    }

    for ax, (mod, title) in zip(axes[:2], [("M1_Track1_Tier1", "(a) M1 Tier-1 配对五区域误差 (A01)"),
                                           ("M2_Track1_Tier2", "(b) M2 Tier-2 配对五区域误差 (A01)")]):
        d4 = {r["specimen_id"]: r for r in crows if r["module"] == mod and r["protocol"] == "A01" and r["design_key"] == "4b_K10"}
        d5 = {r["specimen_id"]: r for r in crows if r["module"] == mod and r["protocol"] == "A01" and r["design_key"] == "5a_K8_margin"}
        for st, (col, lbl) in strata_colors.items():
            ids = [sid for sid in d4 if d4[sid]["stratum"] == st]
            x = [float(d4[sid]["max_5roi_nm"]) for sid in ids]
            y = [float(d5[sid]["max_5roi_nm"]) for sid in ids]
            ax.scatter(x, y, c=col, s=36, alpha=0.85, edgecolors="#222222", linewidths=0.4, label=lbl)
        lim_hi = max(12.0, max(float(r["max_5roi_nm"]) for r in d4.values()), max(float(r["max_5roi_nm"]) for r in d5.values())) * 1.4
        ax.plot([0.02, lim_hi], [0.02, lim_hi], "--", color="#666666", lw=1.1)
        ax.axvline(2.5, color="#d62728", ls=":", lw=1.2)
        ax.axhline(2.5, color="#d62728", ls=":", lw=1.2)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(0.02, lim_hi)
        ax.set_ylim(0.02, lim_hi)
        ax.set_xlabel("4b_K10 max-5ROI (nm)")
        ax.set_ylabel("5a_K8_margin max-5ROI (nm)")
        ax.set_title(title)
        if mod == "M1_Track1_Tier1":
            ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=7.4)

    # Panel C: Per-parameter median absolute errors (M1 & M2, A01)
    ax = axes[2]
    p_cols = [
        ("L0_abs_median_nm", "L0"),
        ("roi5_max_median_nm", "5ROI"),
        ("PMMA_abs_median_nm", "PMMA"),
        ("PSS_abs_median_nm", "PSS"),
        ("SOC_abs_median_nm", "SOC"),
        ("TiO2_abs_median_nm", "TiO2"),
        ("dz_arm_abs_median_nm", "ΔZ_arm"),
    ]
    x = np.arange(len(p_cols))
    w = 0.20
    s_m1_4 = _find_summary(srows, module="M1_Track1_Tier1", protocol="A01", design_key="4b_K10")
    s_m1_5 = _find_summary(srows, module="M1_Track1_Tier1", protocol="A01", design_key="5a_K8_margin")
    s_m2_4 = _find_summary(srows, module="M2_Track1_Tier2", protocol="A01", design_key="4b_K10")
    s_m2_5 = _find_summary(srows, module="M2_Track1_Tier2", protocol="A01", design_key="5a_K8_margin")
    ax.bar(x - 1.5 * w, [s_m1_4[k] for k, _ in p_cols], width=w, color=C_4B, label="M1 4b_K10")
    ax.bar(x - 0.5 * w, [s_m1_5[k] for k, _ in p_cols], width=w, color=C_5A, label="M1 5a_K8")
    ax.bar(x + 0.5 * w, [s_m2_4[k] for k, _ in p_cols], width=w, color=C_4B_P, label="M2 4b_K10")
    ax.bar(x + 1.5 * w, [s_m2_5[k] for k, _ in p_cols], width=w, color=C_5A_P, label="M2 5a_K8")
    ax.set_yscale("log")
    ax.set_ylim(0.18, 8.5)
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in p_cols], fontsize=8.4)
    ax.set_ylabel("中位绝对误差 (nm)")
    ax.set_title("(c) M1 / M2 逐参数中位绝对误差对比 (A01)")
    ax.legend(loc="upper left", ncol=2, frameon=True, framealpha=0.92, fontsize=7.4)

    fig.tight_layout()
    out = FIG_DIR / "fig5_paired_deltas_and_5roi_outer.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def build_manifest_and_audit() -> dict:
    # 1. Verify zero __pycache__ in code and output directories
    pycaches = list(HERE.rglob("__pycache__")) + list(OUT.rglob("__pycache__")) + list(HERE.rglob("*.pyc")) + list(OUT.rglob("*.pyc"))
    if pycaches:
        raise RuntimeError(f"Found forbidden __pycache__/.pyc artifacts: {pycaches}")

    # 2. Run frozen baseline 'after' snapshot (asserts 0 changes on old 942, a_v1 473, a_v2 396 & 3 shared wiki files)
    frozen_after = read_json(OUT / "post_snapshot.json")
    assert frozen_after["scientific_zero_change"] is True
    assert frozen_after["shared_wiki_zero_change"] is True

    # 3. Collect all delivered files across code dir, output dir (excluding manifest_sha256.json itself), and report
    files: dict[str, str] = {}
    targets = [HERE, OUT]
    for base in targets:
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.name != "manifest_sha256.json":
                files[rel_posix(p)] = file_sha256(p)
    files[rel_posix(REPORT_PATH)] = file_sha256(REPORT_PATH)

    manifest = {
        "created_utc": utc_now_iso(),
        "tag": HERE.name,
        "file_count": len(files),
        "zero_pycache_verified": True,
        "frozen_baselines_zero_change": {
            "scientific_zero_change": frozen_after["scientific_zero_change"],
            "shared_wiki_zero_change": frozen_after["shared_wiki_zero_change"],
            "historical_counts_verified": frozen_after["historical_counts_verified"],
        },
        "files": files,
    }
    mpath = OUT / "manifest_sha256.json"
    atomic_json(mpath, manifest)

    # 4. Self-verify every single entry in manifest_sha256.json (0 deviations required)
    loaded = read_json(mpath)
    for rel, expected in loaded["files"].items():
        verify_file_sha256(ROOT / rel, expected)
    m_sha = file_sha256(mpath)
    print(f"Manifest verified: {len(loaded['files'])} files, 0 deviations, 0 __pycache__.", flush=True)
    print(f"manifest_sha256.json self SHA-256: {m_sha}", flush=True)
    return {"file_count": len(loaded["files"]), "manifest_self_sha256": m_sha}


def run() -> None:
    args = sys.argv[1:]
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    if "--manifest-only" not in args:
        figs = [
            make_fig1_p1_tier0(),
            make_fig2_confirmatory_t1_t2(),
            make_fig3_m4_drift(),
            make_fig4_m5_m6(),
            make_fig5_paired_strata_and_8param(),
        ]
        for f in figs:
            print("Saved figure:", rel_posix(f), flush=True)
        print(f"executed_count={len(figs)} skipped_count=0", flush=True)
    if "--figures-only" not in args:
        build_manifest_and_audit()


if __name__ == "__main__":
    run()
