"""Generate 4 high-resolution figures, verify frozen inputs unchanged, and write manifest_sha256.json."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"
sys.dont_write_bytecode = True

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pmma_baseline import (
    CODE_DIR,
    OUT_DIR,
    ROOT,
    atomic_json,
    file_sha256,
    verify_frozen_inputs_all,
)

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "legend.fontsize": 8.5,
    "figure.dpi": 300,
})


def make_fig1_a1_common_pzt(fig_dir: Path) -> Path:
    df_scan = pd.read_csv(OUT_DIR / "a1_common_pzt_step_scan.csv")
    df_best = pd.read_csv(OUT_DIR / "a1_common_pzt_best_steps.csv")
    df_tol = pd.read_csv(OUT_DIR / "a1_pzt_tolerance_comparison.csv")

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))
    bands = [
        ("Opt250_250_600", "Opt250 (250–600 nm)", "#1f77b4"),
        ("VisNIR_400_1050", "Vis-NIR (400–1050 nm)", "#ff7f0e"),
        ("NIR_700_1600", "NIR (700–1600 nm)", "#2ca02c"),
    ]

    # Panel A: 8-step vs 5-step & 6-step noise amplification vs step size
    ax = axes[0]
    for b_key, b_lbl, col in bands:
        sub8 = df_scan[(df_scan["band"] == b_key) & (df_scan["n_steps"] == 8)]
        sub6 = df_scan[(df_scan["band"] == b_key) & (df_scan["n_steps"] == 6)]
        ax.semilogy(sub8["step_opd_nm"], np.minimum(sub8["dense_max_amp_ortho"], 50.0), color=col, lw=2.0, label=f"{b_lbl} (M=8)")
        ax.semilogy(sub6["step_opd_nm"], np.minimum(sub6["dense_max_amp_ortho"], 50.0), color=col, lw=1.4, ls="--", alpha=0.8, label=f"{b_lbl} (M=6)")
    ax.axvline(75.0, color="crimson", ls=":", lw=1.5, label="公共步长 75 nm")
    ax.axhline(1.0, color="gray", ls="-.", lw=1.0)
    ax.set_xlabel("公共机械步长 ΔOPD (nm)")
    ax.set_ylabel("最坏波长正交噪声放大因子 η_ortho")
    ax.set_title("A1: 公共 OPD 步长扫描 (GLS 噪声放大)")
    ax.set_ylim(0.95, 55.0)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=7.2, ncol=1)

    # Panel B: Ref 8x75nm vs Optimal M=5, 6, 8 across the 3 bands
    ax = axes[1]
    tags = ["ref_8step_75nm", "opt_M5", "opt_M6", "opt_M8"]
    tag_lbls = ["8步×75nm", "优选5步", "优选6步", "优选8步"]
    x = np.arange(len(tags))
    w_bar = 0.25
    for idx_b, (b_key, b_lbl, col) in enumerate(bands):
        vals = []
        for t in tags:
            row = df_best[(df_best["band"] == b_key) & (df_best["tag"] == t)].iloc[0]
            vals.append(min(float(row["dense_max_cond"]), 50.0))
        ax.bar(x + (idx_b - 1) * w_bar, vals, width=w_bar, color=col, alpha=0.88, label=b_lbl)
        for xi, v in zip(x + (idx_b - 1) * w_bar, vals):
            ax.text(xi, v + 0.6, f"{v:.1f}" if v < 49.9 else ">50", ha="center", va="bottom", fontsize=7)
    ax.axhline(np.sqrt(2.0), color="black", ls=":", lw=1.0, label="理想正交 κ=√2")
    ax.set_xticks(x)
    ax.set_xticklabels(tag_lbls)
    ax.set_ylabel("最坏波长 GLS 矩阵条件数 κ(A)")
    ax.set_title("A1: 8×75 nm vs 优选 5/6/8 步条件数对比")
    ax.set_ylim(0, 56)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="upper right", fontsize=7.5)

    # Panel C: Closed-loop PZT tolerance comparison on Opt250 PMMA (A01)
    ax = axes[2]
    x_t = np.arange(len(df_tol))
    w_t = 0.35
    ax.bar(x_t - w_t / 2, df_tol["gap_abs_median_nm"], width=w_t, color="#1f77b4", label="中位 |ΔL0| (nm)")
    ax.bar(x_t + w_t / 2, df_tol["max_film_abs_median_nm"], width=w_t, color="#ff7f0e", label="中位最大膜厚误差 (nm)")
    ax.axhline(0.5, color="crimson", ls="--", lw=1.1, label="严苛膜厚 0.5 nm")
    ax.set_xticks(x_t)
    ax.set_xticklabels([s.replace("common_", "").replace("per_ch_", "单波长") for s in df_tol["scheme"]], rotation=15)
    ax.set_ylabel("盲反演绝对误差中位数 (nm)")
    ax.set_title("A1: 闭环 PZT 扰动下 Opt250 PMMA 误差")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    out_path = fig_dir / "fig1_a1_common_pzt_demod_and_band_coverage.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def make_fig2_a2_spectrometer(fig_dir: Path) -> Path:
    df_vis = pd.read_csv(OUT_DIR / "a2_slit_etalon_visibility.csv")
    a2_sum = json.loads((OUT_DIR / "a2_spectrometer_summary.json").read_text(encoding="utf-8"))
    mc_groups = pd.DataFrame(a2_sum["mc_groups"])

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))

    # Panel A: RF Etalon visibility (597 nm) vs 100 um cavity visibility (289 nm)
    ax = axes[0]
    for ls, mkr, col in (("Gaussian", "o", "#1f77b4"), ("Triangular", "s", "#d62728")):
        sub_597 = df_vis[(df_vis["lineshape"] == ls) & (df_vis["wl_nm"] == 597.0)].sort_values("slit_fwhm_nm")
        sub_289 = df_vis[(df_vis["lineshape"] == ls) & (df_vis["wl_nm"] == 289.0)].sort_values("slit_fwhm_nm")
        ax.semilogx(sub_597["slit_fwhm_nm"], sub_597["rf_etalon_visibility"], marker=mkr, lw=2.0, color=col, label=f"RF窗 597nm ({ls})")
        ax.semilogx(sub_289["slit_fwhm_nm"], sub_289["cav_100um_visibility"], marker=mkr, lw=1.8, ls="--", color=col, alpha=0.75, label=f"100µm腔 289nm ({ls})")
    ax.axvspan(0.045, 0.105, color="green", alpha=0.10, label="推荐狭缝窗口 0.05–0.10 nm")
    ax.set_xlabel("光谱仪狭缝 FWHM δλ_spec (nm)")
    ax.set_ylabel("干涉条纹可见度 V")
    ax.set_title("A2: 狭缝分辨率 vs RF Etalon 与 100 µm 腔可见度")
    ax.set_ylim(-0.04, 1.06)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="center left", fontsize=7.2)

    # Panel B: Blind inversion A11 & A01 error vs slit FWHM
    ax = axes[1]
    sw = mc_groups[mc_groups["study"] == "slit_fwhm_sweep"]
    for ls, reg, col, ls_style in (
        ("Gaussian", "A11", "#1f77b4", "-"),
        ("Triangular", "A11", "#d62728", "-"),
        ("Gaussian", "A01", "#1f77b4", "--"),
        ("Triangular", "A01", "#d62728", "--"),
    ):
        sub = sw[(sw["lineshape_true"] == ls) & (sw["regime"] == reg)].sort_values("slit_fwhm_nm")
        ax.plot(sub["slit_fwhm_nm"], sub["gap_abs_median_nm"], marker="o", color=col, ls=ls_style, lw=1.8, label=f"{ls} {reg} |ΔL0|")
    ax.axhline(1.0, color="crimson", ls=":", lw=1.2, label="几何腔长红线 1.0 nm")
    ax.set_xscale("log")
    ax.set_xlabel("光谱仪狭缝 FWHM δλ_spec (nm)")
    ax.set_ylabel("100 µm 盲反演 |ΔL0| 中位数 (nm)")
    ax.set_title("A2: 狭缝 FWHM 对 100 µm PMMA 盲反演腔长影响")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left", fontsize=7.5)

    # Panel C: Wavelength calibration error & pixel sampling
    ax = axes[2]
    wl_sub = mc_groups[(mc_groups["study"] == "wl_cal_error") & (mc_groups["regime"] == "A11")].copy()
    wl_sub["pm_val"] = wl_sub["wl_offset_desc"].str.replace("pm", "").astype(float)
    wl_sub = wl_sub.sort_values("pm_val")
    px_sub = mc_groups[(mc_groups["study"] == "pixel_sampling") & (mc_groups["regime"] == "A11")].copy()

    ax.plot(wl_sub["pm_val"], wl_sub["gap_abs_median_nm"], "o-", color="#1f77b4", lw=2.0, label="波长轴系统偏移 (A11 |ΔL0|)")
    ax.plot(wl_sub["pm_val"], wl_sub["max_film_abs_median_nm"], "s--", color="#ff7f0e", lw=1.8, label="波长轴系统偏移 (A11 最大膜厚)")
    ax.axhline(1.0, color="crimson", ls=":", lw=1.1, label="1.0 nm 红线")
    ax.axhline(0.5, color="purple", ls="-.", lw=1.0, label="0.5 nm 严苛膜厚红线")
    ax.axvspan(-1.0, 1.0, color="green", alpha=0.10, label="±1 pm 标定红线")
    ax.set_xlabel("光谱仪波长轴定标偏移 δλ_cal (pm)")
    ax.set_ylabel("A11 中位绝对误差 (nm)")
    ax.set_title("A2: 波长标定偏差与几何/膜厚误差")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper center", fontsize=7.2)

    fig.tight_layout()
    out_path = fig_dir / "fig2_a2_spectrometer_slit_etalon_and_blind_err.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def make_fig3_a3_b1_sld_and_combiner(fig_dir: Path) -> Path:
    df_crlb = pd.read_csv(OUT_DIR / "a3_band_crlb_comparison.csv")
    a3_sum = json.loads((OUT_DIR / "a3_sld_summary.json").read_text(encoding="utf-8"))
    mc_a3 = pd.DataFrame(a3_sum["mc_groups"])
    df_flux = pd.read_csv(OUT_DIR / "b1_combiner_c24_flux_budget.csv")

    fig, axes = plt.subplots(1, 3, figsize=(16.0, 4.9))

    # Panel A: 8P Scaled Condition Number (4a SLD bands vs 4b Opt250)
    ax = axes[0]
    cfgs = df_crlb["config"].tolist()
    short_lbls = ["4b Opt250\n(冻结K10)", "4b Opt250\n(PMMA优选)", "4a SLD\n(405-1050)", "4a Vis-NIR\n(400-1050)", "4a SLD\n(650-1600)"]
    conds = df_crlb["cond_scaled"].tolist()
    cols = ["#1f77b4", "#17becf", "#ff7f0e", "#bcbd22", "#d62728"]
    bars = ax.bar(range(len(cfgs)), conds, color=cols, alpha=0.88)
    for b, c in zip(bars, conds):
        ax.text(b.get_x() + b.get_width() / 2, c * 1.03, f"{c:,.0f}", ha="center", va="bottom", fontsize=8)
    ax.set_yscale("log")
    ax.set_xticks(range(len(cfgs)))
    ax.set_xticklabels(short_lbls, fontsize=8)
    ax.set_ylabel("8参数缩放 Jacobian 条件数 κ(J)")
    ax.set_title("A3: 缺 <400 nm 锚点导致条件数急剧恶化")
    ax.set_ylim(100, max(conds) * 2.5)
    ax.grid(True, axis="y", alpha=0.3)

    # Panel B: Blind A01 four-film < 1 nm & A11 strict pass rates (4a vs 4b)
    ax = axes[1]
    r_order = ["4a_VisNIR_405_1050_SLD", "4a_VisNIR_405_1050_Speckle3pct", "4a_NIR_650_1600_SLD", "4b_Opt250_EQ99X_Spec_2s", "4b_Opt250_PMMA_Dopt_2s"]
    r_lbls = ["4a SLD\n405-1050", "4a SLD\n+3%散斑", "4a SLD\n650-1600", "4b EQ-99X\nOpt250", "4b EQ-99X\nPMMA-Dopt"]
    a01_film = [float(mc_a3[(mc_a3["route"] == r) & (mc_a3["regime"] == "A01")]["four_film_lt1_rate"].iloc[0]) * 100 for r in r_order]
    a01_geom = [float(mc_a3[(mc_a3["route"] == r) & (mc_a3["regime"] == "A01")]["geom_pass_rate"].iloc[0]) * 100 for r in r_order]
    a11_geom = [float(mc_a3[(mc_a3["route"] == r) & (mc_a3["regime"] == "A11")]["geom_pass_rate"].iloc[0]) * 100 for r in r_order]
    x = np.arange(len(r_order))
    w = 0.26
    ax.bar(x - w, a01_film, width=w, color="#ff7f0e", label="A01 四膜<1nm")
    ax.bar(x, a01_geom, width=w, color="#1f77b4", label="A01 几何达标")
    ax.bar(x + w, a11_geom, width=w, color="#2ca02c", label="A11 几何达标")
    ax.set_xticks(x)
    ax.set_xticklabels(r_lbls, fontsize=7.8)
    ax.set_ylabel("通过率 (%) [n=20]")
    ax.set_title("A3: 商用 SLD (4a) vs 宽带光谱仪 (4b) 盲反演")
    ax.set_ylim(0, 112)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="upper left", fontsize=7.5)

    # Panel C: B1 Combiner efficiencies & C24 flux gain vs H1
    ax = axes[2]
    sub_f = df_flux[df_flux["architecture"] != "H1_EQ99X_Mono_eta0p30_C24"].copy()
    names_map = {
        "Dichroic_Opt250K10_Std2pct": "二向色镜\nOpt250(2%)",
        "Dichroic_Opt250K10_Steep1pct": "二向色镜\nOpt250(1%)",
        "Dichroic_Spaced15nm_K10_Std2pct": "二向色镜\nSpaced15nm",
        "Dichroic_Spaced15nm_K8_Std2pct": "二向色镜\nSpaced K8",
        "Fiber_MMF_Passive10x1": "被动MMF\n10×1合束",
        "Fiber_MMF_1x10_Switch": "MMF 1×10\n光开关",
        "Fiber_SMF_1x10_Switch": "SMF 1×10\n开关(UV受限)",
        "ReverseGrating_Opt250K10": "反向光栅\nOpt250 K10",
        "ReverseGrating_Spaced15nm_K10": "反向光栅\nSpaced K10",
    }
    y_pos = np.arange(len(sub_f))
    ax.barh(y_pos - 0.18, sub_f["combiner_mean_eff"] * 100, height=0.35, color="#1f77b4", label="平均合束效率 (%)")
    ax.barh(y_pos + 0.18, sub_f["combiner_min_eff"] * 100, height=0.35, color="#ff7f0e", label="最弱通道效率 (%)")
    ax.set_yticks(y_pos)
    ax.set_yticklabels([names_map.get(n, n) for n in sub_f["architecture"]], fontsize=7.5)
    ax.set_xlabel("合束光学透过率 (%)")
    ax.set_title("B1: 三大合束拓扑通道效率对比")
    ax.set_xlim(0, 108)
    ax.grid(True, axis="x", alpha=0.3)
    ax.legend(loc="upper right", fontsize=7.5)

    fig.tight_layout()
    out_path = fig_dir / "fig3_a3_b1_sld_band_vs_combiner_budget.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def make_fig4_b2_collapse_and_matrix(fig_dir: Path) -> Path:
    b2_sum = json.loads((OUT_DIR / "b2_narrowband_summary.json").read_text(encoding="utf-8"))
    mc_b2 = pd.DataFrame(b2_sum["mc_groups"])
    df_mat = pd.read_csv(OUT_DIR / "b2_full_architecture_decision_matrix.csv")

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.2))

    # Panel A: SLM 1e-4 nm Etalon collapse vs 0.05-0.10 nm broadening on PMMA
    ax = axes[0]
    ec = mc_b2[(mc_b2["study"] == "etalon_collapse") & (mc_b2["regime"] == "A11")].copy()
    ec_a01 = mc_b2[(mc_b2["study"] == "etalon_collapse") & (mc_b2["regime"] == "A01")].copy()
    tags_ec = ["SLM_1e-4nm_vs_nom0p05", "SLM_1e-4nm_ideal_matched", "Broadened_0p05nm_matched", "Broadened_0p10nm_matched"]
    lbls_ec = ["SLM 1e-4 nm\n(标称0.05求解)", "SLM 1e-4 nm\n(真线宽求解)", "展宽 0.05 nm\n(PMMA基准)", "展宽 0.10 nm\n(PMMA基准)"]
    dL_11 = [float(ec[ec["arch_tag"] == t]["gap_abs_median_nm"].iloc[0]) for t in tags_ec]
    film_11 = [float(ec[ec["arch_tag"] == t]["max_film_abs_median_nm"].iloc[0]) for t in tags_ec]
    dL_01 = [float(ec_a01[ec_a01["arch_tag"] == t]["gap_abs_median_nm"].iloc[0]) for t in tags_ec]

    x = np.arange(len(tags_ec))
    w = 0.26
    ax.bar(x - w, dL_01, width=w, color="#d62728", label="A01 中位 |ΔL0| (nm)")
    ax.bar(x, dL_11, width=w, color="#1f77b4", label="A11 中位 |ΔL0| (nm)")
    ax.bar(x + w, film_11, width=w, color="#ff7f0e", label="A11 最大膜厚中位差 (nm)")
    ax.set_yscale("log")
    ax.axhline(1.0, color="crimson", ls=":", lw=1.2, label="1.0 nm 阈值")
    ax.set_xticks(x)
    ax.set_xticklabels(lbls_ec, fontsize=8.2)
    ax.set_ylabel("中位绝对误差 (nm, 对数坐标)")
    ax.set_title("B2: 单纵模激光 Etalon 崩塌 vs 0.05–0.10 nm 展宽恢复")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)

    # Panel B: Full architecture decision comparison (Task 4 vs Task 5 vs H1 vs H3b)
    ax = axes[1]
    r_lbls = [
        "4a SLD\n405-1050 (1s)",
        "4b EQ-99X\n+光谱仪 (2s)",
        "5a 合束分时\n+C24 PD (1s)",
        "5b 合束常亮\n+光谱仪 (1s)",
        "H1 现行基准\n单色仪 (20s)",
        "H3b 可调脉冲\n+C24 PD (1s)",
    ]
    x_m = np.arange(len(df_mat))
    wm = 0.25
    ax.bar(x_m - wm, df_mat["A01_four_film_lt1_rate"] * 100, width=wm, color="#ff7f0e", label="A01无先验 四膜<1nm")
    ax.bar(x_m, df_mat["A01_geom_pass_rate"] * 100, width=wm, color="#1f77b4", label="A01无先验 几何达标")
    ax.bar(x_m + wm, df_mat["A11_geom_pass_rate"] * 100, width=wm, color="#2ca02c", label="A11有先验 几何达标")
    for xi, v1, v2 in zip(x_m, df_mat["A01_four_film_lt1_rate"] * 100, df_mat["A11_geom_pass_rate"] * 100):
        ax.text(xi - wm, v1 + 1.5, f"{v1:.0f}%", ha="center", va="bottom", fontsize=7.2)
        ax.text(xi + wm, v2 + 1.5, f"{v2:.0f}%", ha="center", va="bottom", fontsize=7.2)
    ax.set_xticks(x_m)
    ax.set_xticklabels(r_lbls, fontsize=8)
    ax.set_ylabel("100 µm PMMA 盲反演通过率 (%) [n=20]")
    ax.set_title("B2: 任务4 vs 任务5 vs H1/H3b 综合工程对比")
    ax.set_ylim(0, 114)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="upper left", fontsize=8)

    fig.tight_layout()
    out_path = fig_dir / "fig4_b2_etalon_collapse_and_architecture_pareto.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def main() -> None:
    fig_dir = OUT_DIR / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    f1 = make_fig1_a1_common_pzt(fig_dir)
    f2 = make_fig2_a2_spectrometer(fig_dir)
    f3 = make_fig3_a3_b1_sld_and_combiner(fig_dir)
    f4 = make_fig4_b2_collapse_and_matrix(fig_dir)
    print("Generated 4 figures:", [p.name for p in (f1, f2, f3, f4)])

    ok, n_frozen = verify_frozen_inputs_all(OUT_DIR / "frozen_input_hashes.json")
    print(f"Verified {n_frozen} frozen upstream inputs unchanged: {ok}")

    # Collect SHA-256 manifest of all code, datasets, figures, and report (if exists)
    manifest_entries = {}
    for folder in (CODE_DIR, OUT_DIR):
        for p in sorted(folder.rglob("*")):
            if p.is_file() and p.name != "manifest_sha256.json" and "__pycache__" not in p.parts:
                manifest_entries[p.relative_to(ROOT).as_posix()] = {
                    "sha256": file_sha256(p),
                    "bytes": p.stat().st_size,
                }
    report_path = ROOT / "wiki/04_Experiments/MultiWavelength_SLD_Spectrometer_vs_Combiner_20261216_v1.md"
    if report_path.is_file():
        manifest_entries[report_path.relative_to(ROOT).as_posix()] = {
            "sha256": file_sha256(report_path),
            "bytes": report_path.stat().st_size,
        }

    atomic_json(OUT_DIR / "manifest_sha256.json", {
        "frozen_input_count": n_frozen,
        "frozen_inputs_verified": ok,
        "artifact_count": len(manifest_entries),
        "artifacts": manifest_entries,
    })
    print(f"Wrote manifest_sha256.json with {len(manifest_entries)} items.")


if __name__ == "__main__":
    main()
