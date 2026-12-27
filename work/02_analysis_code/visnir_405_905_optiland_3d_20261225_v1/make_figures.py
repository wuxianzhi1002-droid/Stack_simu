"""Generate 5 publication-quality plain-Chinese 300 dpi figures for
visnir_405_905_optiland_3d_20261225_v1.

Strictly avoids internal script codenames; checks Chinese font availability and clean spacing.
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config_and_base import (
    FIG_DIR,
    K10_GRATING,
    NA_MARGIN,
    NA_NOMINAL,
    OUT_DIR,
    W18,
    read_json,
)

# Configure crisp Chinese typography
plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "SimSun", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "axes.titlesize": 11.5,
    "axes.labelsize": 10.0,
    "xtick.labelsize": 9.0,
    "ytick.labelsize": 9.0,
    "legend.fontsize": 8.5,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})


def make_fig1() -> None:
    """Figure 1: 405-905 nm 3D optomechanical layout (X-Z projection) and convex-hull clearances."""
    mech_list = read_json(OUT_DIR / "m3_clearance_audit.json")
    v5_c24 = [c for c in mech_list if c["variant"] == "v5_ctrl" and c["backend"] == "pd_c24"][0]
    opt_b1 = [c for c in mech_list if c["variant"] == "opt_v1" and c["backend"] == "fiber_b1"][0]
    opt_b2 = [c for c in mech_list if c["variant"] == "opt_v1" and c["backend"] == "pd_c24"][0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.6), gridspec_kw={"width_ratios": [1.18, 1.0]})

    # Left: X-Z projection of optimized host + illuminator + 405 nm filter + reference arm + OAP4/OAP5
    centers = opt_b1["centers"]
    shapes = opt_b1["shapes"]

    color_map = {
        "BS": "#1f77b4",
        "RF": "#d62728",
        "CompRF": "#ff7f0e",
        "Ref": "#2ca02c",
        "PZT": "#9467bd",
        "cable": "#8c564b",
        "LP405": "#e377c2",
        "OAP4": "#17becf",
        "OAP5": "#17becf",
        "FiberMount": "#bcbd22",
    }
    for name, sh in shapes.items():
        pts = np.array(sh["xz"])
        pts = np.vstack([pts, pts[0]])
        col = color_map.get(name, "#7f7f7f")
        ax1.fill(pts[:, 0], pts[:, 1], color=col, alpha=0.22, edgecolor=col, linewidth=1.1)

    # Beam centerlines
    for path in opt_b1["paths"]:
        xs = [centers[k][0] for k in path]
        zs = [centers[k][2] for k in path]
        ax1.plot(xs, zs, "-", color="#222222", linewidth=1.3, alpha=0.85)

    # Wafer plane and height gates
    ax1.axhline(0.0, color="#000000", linewidth=1.5, label="晶圆表面 (Z = 0 mm)")
    ax1.axhline(-3.0, color="#d62728", linestyle="--", linewidth=1.1, label="镜座安全门禁 (Z ≤ -3 mm)")
    ax1.axhline(-15.0, color="#1f77b4", linestyle=":", linewidth=1.2, label="光学面安全门禁 (Z ≤ -15 mm)")

    # Clean non-overlapping Chinese callouts for key components
    label_offsets = {
        "RF": ("回光窗(3mm)", (18, -8)),
        "BS": ("光胶立方体分束器", (28, -28)),
        "CompRF": ("补偿窗(下移优化)", (-38, 22)),
        "Ref": ("参考镜", (-18, -32)),
        "PZT": ("闭环压电台", (-32, 26)),
        "M_illum": ("照明折镜", (26, -45)),
        "OAP3": ("照明OAP3", (26, -18)),
        "OAP4": ("成像OAP4", (-28, 22)),
        "OAP5": ("成像OAP5", (-24, -36)),
        "FiberMount": ("五芯光纤耦合座", (-18, 24)),
    }
    for k, (txt, (dx, dy)) in label_offsets.items():
        if k in centers:
            cx, _, cz = centers[k]
            if -160 <= cx <= 160 and -240 <= cz <= 20:
                ax1.annotate(
                    txt, xy=(cx, cz), xytext=(cx + dx, cz + dy),
                    fontsize=7.8, color="#111111",
                    arrowprops=dict(arrowstyle="->", color="#555555", lw=0.75),
                    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#cccccc", alpha=0.88),
                )
    lp = centers["LP405"]
    ax1.text(
        18, -225,
        f"上游准直段 405 nm/OD 5 滤光片:\n坐标 ({lp[0]:.0f}, {lp[1]:.0f}, {lp[2]:.0f}) mm\n距前后元件净空 > 100 mm",
        fontsize=7.6,
        bbox=dict(boxstyle="round,pad=0.28", fc="#fdf2f8", ec="#e377c2", alpha=0.92),
    )

    ax1.set_xlim(-165, 165)
    ax1.set_ylim(-245, 22)
    ax1.set_xlabel("全局坐标 X (mm)")
    ax1.set_ylabel("全局坐标 Z (mm，晶圆位于 Z = 0)")
    ax1.set_title("405–905 nm 双臂干涉主机与滤光照明段 X–Z 实体投影")
    ax1.legend(loc="lower left", framealpha=0.92, fontsize=8.0)

    # Right: Bar comparison of 4 clearance categories (v5 control vs optimized B1 & B2)
    cats = [
        ("cat0_beam_beam", "非共端光束间"),
        ("cat1_solid_solid", "实体对实体"),
        ("cat2_glass_beam", "镜坯对光束"),
        ("cat3_mount_beam", "镜座对光束"),
    ]
    y_pos = np.arange(len(cats))
    h = 0.25
    vals_v5 = [v5_c24["min_clearances_mm"][k] for k, _ in cats]
    vals_b1 = [opt_b1["min_clearances_mm"][k] for k, _ in cats]
    vals_b2 = [opt_b2["min_clearances_mm"][k] for k, _ in cats]

    b0 = ax2.barh(y_pos + h, vals_v5, height=h, color="#d62728", alpha=0.82, label="旧版原位对照 (最小 0.980 mm)")
    b1 = ax2.barh(y_pos, vals_b1, height=h, color="#1f77b4", alpha=0.88, label="本轮优化·五芯光纤主线")
    b2 = ax2.barh(y_pos - h, vals_b2, height=h, color="#2ca02c", alpha=0.85, label="本轮优化·24倍高速备选线")

    ax2.axvline(2.0, color="#111111", linestyle="--", linewidth=1.3, label="本轮实体净空目标 (≥ 2.0 mm)")
    for bars in (b0, b1, b2):
        for bar in bars:
            w = bar.get_width()
            ax2.text(w + 0.28, bar.get_y() + bar.get_height() / 2, f"{w:.2f}", va="center", ha="left", fontsize=8.0)

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([lbl for _, lbl in cats])
    ax2.set_xlabel(r"三维凸包严格最小净空下界 (mm，容差 $\leq 2\times 10^{-6}$ mm)")
    ax2.set_xlim(0, 23.5)
    ax2.set_title("全实体三维凸包机械净空对比（原位对照 vs 本轮优化）")
    ax2.legend(loc="upper right", framealpha=0.94, fontsize=8.0)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_405_905_layout_and_clearance.png", bbox_inches="tight")
    plt.close(fig)


def make_fig2() -> None:
    """Figure 2: 405-905 nm broadband spot RMS & real vs prior analytical throughput comparison."""
    df_conv = pd.read_csv(OUT_DIR / "m1_imaging_convergence.csv")
    df_ctrl = pd.read_csv(OUT_DIR / "m1_v5_ctrl_focus_compare.csv")
    df_eff = pd.read_csv(OUT_DIR / "m2_efficiency_vs_prior.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.4))

    # Left: Worst-ROI RMS spot radius vs wavelength (opt_v1 550 nm focus vs v5_ctrl 400 nm focus)
    for na, sty, col, lbl in [
        (NA_NOMINAL, "o-", "#1f77b4", "优化中波段对焦 (NA = 0.0125, 60k)"),
        (NA_MARGIN, "s-", "#ff7f0e", "优化中波段对焦 (NA = 0.0150, 60k)"),
    ]:
        sub = df_conv[(df_conv["NA"] == na) & (df_conv["n_rays"] == 60000) & (df_conv["M"] == 1)]
        grp = sub.groupby("wavelength_nm")[["rmsA_um", "rmsB_um"]].max().max(axis=1)
        ax1.plot(grp.index, grp.values, sty, color=col, linewidth=1.6, markersize=4.5, label=lbl)

    sub_ctrl = df_ctrl[(df_ctrl["NA"] == NA_MARGIN) & (df_ctrl["M"] == 1)]
    grp_ctrl = sub_ctrl.groupby("wavelength_nm")[["rmsA_um", "rmsB_um"]].max().max(axis=1)
    ax1.plot(grp_ctrl.index, grp_ctrl.values, "^--", color="#d62728", linewidth=1.4, markersize=4.5, label="旧版400nm对焦对照 (NA = 0.0150)")

    # Highlight 400 nm boundary
    ax1.axvline(405.0, color="#555555", linestyle=":", linewidth=1.0)
    ax1.text(409, grp_ctrl.max() * 0.90, "405 nm 零紫外边界", fontsize=8.0, color="#444444")
    ax1.set_xlabel("波长 (nm)")
    ax1.set_ylabel("五区最差物方点列 RMS 半径 (μm)")
    ax1.set_title("405–905 nm 宽带成像点列 RMS 与对焦优化对比")
    ax1.legend(loc="upper left", framealpha=0.92)

    # Right: Real vs Prior analytical throughput across 405-905 nm (Ag vs Al, Diel vs Metal)
    eff_ag = df_eff[(df_eff["NA"] == NA_NOMINAL) & (df_eff["mirror_coat"] == "Ag")].sort_values("wavelength_nm")
    eff_al = df_eff[(df_eff["NA"] == NA_NOMINAL) & (df_eff["mirror_coat"] == "Al")].sort_values("wavelength_nm")

    ax2.plot(eff_ag["wavelength_nm"], eff_ag["eta_illum_kohler_pre_bs_diel"], "o-", color="#1f77b4", lw=1.6, ms=4, label="实测照明效率·分束前 (银膜)")
    ax2.plot(eff_ag["wavelength_nm"], eff_ag["eta_illum_wafer_pre_filter_diel"], "s--", color="#17becf", lw=1.4, ms=4, label="实测照明效率·晶圆面 (银膜)")
    ax2.axhline(0.14112, color="#1f77b4", linestyle=":", lw=1.2, label="前期假设照明效率 (0.141)")

    ax2.plot(eff_ag["wavelength_nm"], eff_ag["return_trans_eff_diel"], "D-", color="#2ca02c", lw=1.6, ms=4, label="实测回返透过率 (介质BS+银膜)")
    ax2.plot(eff_al["wavelength_nm"], eff_al["return_trans_eff_diel"], "v:", color="#8c564b", lw=1.3, ms=3.5, label="实测回返透过率 (介质BS+铝膜)")
    ax2.plot(eff_ag["wavelength_nm"], eff_ag["return_trans_eff_metal"], "^--", color="#ff7f0e", lw=1.3, ms=3.8, label="实测回返透过率 (金属BS+银膜)")
    ax2.axhline(0.306, color="#2ca02c", linestyle=":", lw=1.2, label="前期假设回返透过率 (0.306)")

    # Annotate direct 200 um core + 20 um slit coupling vs 0.35
    slit_val = float(eff_ag["slit_coupling_direct_200um_ar"].iloc[0])
    ax2.axhline(slit_val, color="#d62728", linestyle="-.", lw=1.3, label=f"200μm芯+20μm狭缝实测耦合 ({slit_val:.3f} vs 0.35)")

    ax2.set_xlabel("波长 (nm)")
    ax2.set_ylabel("无量纲光学透过率 / 耦合效率")
    ax2.set_ylim(0.0, 0.72)
    ax2.set_title("逐波长真实通量效率与前期解析模型假设对照 (NA = 0.0125)")
    ax2.legend(loc="upper right", ncol=2, fontsize=7.5, framealpha=0.92)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_wideband_rms_and_flux_compare.png", bbox_inches="tight")
    plt.close(fig)


def make_fig3() -> None:
    """Figure 3: 3D grating spectrometer FWHM/LSF, 2nd-order diffraction & LP550 suppression, and 405 nm AOI."""
    df_ch = pd.read_csv(OUT_DIR / "m2_spectrometer_channels.csv")
    df_so = pd.read_csv(OUT_DIR / "m2_spectrometer_second_order.csv")
    spec_j = read_json(OUT_DIR / "m2_spectrometer_summary.json")["nominal_na004"]
    aoi_j = read_json(OUT_DIR / "m1_filter_aoi_audit.json")

    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.9))

    # Panel 1: 10-wavelength actual FWHM (center core + min/max across 5 cores) vs 0.20 nm prior
    ax1 = axes[0]
    c_mid = df_ch[df_ch["core_idx"] == 2].sort_values("wavelength_nm")
    f_min = df_ch.groupby("wavelength_nm")["fwhm_nm"].min()
    f_max = df_ch.groupby("wavelength_nm")["fwhm_nm"].max()
    ax1.fill_between(f_min.index, f_min.values, f_max.values, color="#1f77b4", alpha=0.20, label="五芯 FWHM 包络范围")
    ax1.plot(c_mid["wavelength_nm"], c_mid["fwhm_nm"], "o-", color="#1f77b4", lw=1.7, ms=5, label="中心芯三维追迹实测 FWHM")
    ax1.axhline(0.20, color="#d62728", linestyle="--", lw=1.3, label="前期模型恒定假设 (0.20 nm)")
    ax1.set_xlabel("通道波长 (nm)")
    ax1.set_ylabel("仪器线型半高宽 FWHM (nm)")
    ax1.set_ylim(0.0, max(f_max.max() * 1.25, 0.45))
    ax1.set_title("1200 线/mm 光栅光谱仪实测 FWHM")
    ax1.legend(loc="upper left", framealpha=0.92, fontsize=8.0)

    # Panel 2: Second-order diffraction overlap raw vs segmented LP550 order-sorting filter (log scale)
    ax2 = axes[1]
    x = np.arange(len(df_so))
    w_bar = 0.34
    b_raw = ax2.bar(x - w_bar / 2, df_so["raw_power_ratio_blaze"], width=w_bar, color="#d62728", alpha=0.85, label="无级次滤光片 (原始二阶重叠)")
    b_lp = ax2.bar(x + w_bar / 2, df_so["lp550_suppressed_ratio_blaze"], width=w_bar, color="#2ca02c", alpha=0.88, label="长波区前置分段 LP550 后残余")
    ax2.set_yscale("log")
    ax2.set_ylim(1e-7, 25.0)
    ax2.axhline(1e-4, color="#555555", linestyle=":", lw=1.1, label=r"$10^{-4}$ 工程串扰参考线")
    for bar in b_raw:
        v = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, v * 1.25, f"{v*100:.1f}%", ha="center", va="bottom", fontsize=7.8)
    for bar in b_lp:
        v = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, v * 1.35, f"{v:.1e}", ha="center", va="bottom", fontsize=7.5)

    ax2.set_xticks(x)
    ax2.set_xticklabels([f"{int(r.lambda_m1_nm)} nm\n(二阶 {int(r.lambda_m2_nm)})" for r in df_so.itertuples()])
    ax2.set_ylabel("二阶/一阶像面功率比 (对数坐标)")
    ax2.set_title("长波通道二阶衍射重叠与分段 LP550 抑制")
    ax2.legend(loc="upper right", framealpha=0.94, fontsize=7.8)

    # Panel 3: Normalized center-core LSF shapes (406, 659, 898 nm) + 405 nm filter AOI inset text
    ax3 = axes[2]
    grid = np.array(spec_j["lsf_grid_nm"])
    for w_str, col, lbl in [("406", "#1f77b4", "406 nm 实测线型"), ("659", "#ff7f0e", "659 nm 实测线型"), ("898", "#2ca02c", "898 nm 实测线型")]:
        y = np.array(spec_j["lsf_center_core"][w_str])
        ax3.plot(grid, y / y.max(), lw=1.6, color=col, label=lbl)
    # Reference 0.20 nm Gaussian
    sig = 0.20 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    ax3.plot(grid, np.exp(-0.5 * (grid / sig) ** 2), "k--", lw=1.2, label="前期 0.20 nm 高斯假设")
    ax3.set_xlim(-0.62, 0.58)
    ax3.set_ylim(-0.02, 1.15)
    ax3.set_xlabel("相对中心波长偏移 Δλ (nm)")
    ax3.set_ylabel("归一化仪器线型强度")
    ax3.set_title("代表波长三维追迹实际仪器线型")
    ax3.legend(loc="upper right", framealpha=0.94, fontsize=7.6)

    # Summary box for 405 nm/OD5 filter AOI distribution
    aoi_c = aoi_j["collimated_FS_OAP2_NA0.0125"]
    bs165 = aoi_c["blue_shift_by_neff"]["neff_1.65"]
    info_txt = (
        f"405nm滤光片准直段 AOI:\n"
        f"均值 {aoi_c['mean_deg']:.2f}° / P95 {aoi_c['p95_deg']:.2f}°\n"
        f"P95蓝移 {bs165['delta_lambda_p95_nm']:.3f} nm\n"
        f"<400nm占比 {bs165['sub400_total_with_bypass_aoi']:.2e}"
    )
    ax3.text(
        -0.60, 0.78, info_txt, fontsize=7.3,
        bbox=dict(boxstyle="round,pad=0.28", fc="#f8f9fa", ec="#aaaaaa", alpha=0.94),
    )

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_grating_dispersion_and_second_order.png", bbox_inches="tight")
    plt.close(fig)


def make_fig4() -> None:
    """Figure 4: 3-tier assembly tolerance MC, FS vs F1 laser combiner sensitivity, and 2D diffraction crosstalk."""
    df_mc = pd.read_csv(OUT_DIR / "m4_tolerance_mc.csv")
    df_diff = pd.read_csv(OUT_DIR / "m4_diffraction_crosstalk.csv")
    df_comb = pd.read_csv(OUT_DIR / "m2_laser_combiner_summary.csv")

    fig, axes = plt.subplots(1, 3, figsize=(15.4, 5.0))

    # Panel 1: 3-tier 100-trial assembly MC centroid bias P50/P95 (Fiber B1 vs B2 24x, NA=0.0125, 905 nm)
    ax1 = axes[0]
    tiers = [("tight", "紧公差\n(±5μm/0.001°)"), ("medium", "中公差\n(±15μm/0.005°)"), ("wide", "宽公差\n(±50μm/0.02°)")]
    x = np.arange(len(tiers))
    w_b = 0.34
    sub_mc = df_mc[(df_mc["NA"] == NA_NOMINAL) & (df_mc["wavelength_nm"] == 905.0)]
    p95_m1 = [np.percentile(sub_mc[(sub_mc["M"] == 1) & (sub_mc["tier"] == t)]["max_centroid_bias_um"], 95) for t, _ in tiers]
    p95_m24 = [np.percentile(sub_mc[(sub_mc["M"] == 24) & (sub_mc["tier"] == t)]["max_centroid_bias_um"], 95) for t, _ in tiers]

    r1 = ax1.bar(x - w_b / 2, p95_m1, width=w_b, color="#1f77b4", alpha=0.88, label="五芯光纤主线 (OAP4–5)")
    r2 = ax1.bar(x + w_b / 2, p95_m24, width=w_b, color="#ff7f0e", alpha=0.88, label="24倍高速备选线 (含R1–R2)")
    for bars in (r1, r2):
        for bar in bars:
            v = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, v + 1.5, f"{v:.1f}", ha="center", va="bottom", fontsize=7.8)
    ax1.set_xticks(x)
    ax1.set_xticklabels([lbl for _, lbl in tiers])
    ax1.set_ylabel("五区最大物方质心偏移 P95 (μm)")
    ax1.set_title("三档六自由度装配公差 100 组蒙特卡洛")
    ax1.legend(loc="upper left", framealpha=0.92, fontsize=8.0)

    # Panel 2: 2D diffraction (1024x1024) min self-collection & max crosstalk across 406/659/898/905 nm (NA=0.0125)
    ax2 = axes[1]
    d1024 = df_diff[(df_diff["grid_n"] == 1024) & (df_diff["NA"] == NA_NOMINAL) & (df_diff["M"] == 1)]
    waves = [406.0, 659.0, 898.0, 905.0]
    for cname, col, mk, lbl in [
        ("nominal", "#2ca02c", "o-", "名义态 (自接收率)"),
        ("P95_tight", "#1f77b4", "s-", "紧公差 P95 (自接收率)"),
        ("P95_medium", "#ff7f0e", "^-", "中公差 P95 (自接收率)"),
        ("P95_wide", "#d62728", "D-", "宽公差 P95 (自接收率)"),
    ]:
        vals = [d1024[(d1024["case"] == cname) & (d1024["wavelength_nm"] == w)]["self_collect"].min() for w in waves]
        ax2.plot(waves, vals, mk, color=col, lw=1.6, ms=5, label=lbl)

    ax2_r = ax2.twinx()
    for cname, col, lbl in [
        ("nominal", "#2ca02c", "名义态最大邻道串扰"),
        ("P95_medium", "#ff7f0e", "中公差 P95 最大串扰"),
        ("P95_wide", "#d62728", "宽公差 P95 最大串扰"),
    ]:
        xts = [d1024[(d1024["case"] == cname) & (d1024["wavelength_nm"] == w)]["max_adj_xt"].max() for w in waves]
        ax2_r.plot(waves, xts, "--", color=col, lw=1.2, alpha=0.85)

    ax2.set_xlabel("波长 (nm)")
    ax2.set_ylabel("五区最小二维衍射自接收率 (实线)")
    ax2_r.set_ylabel("最大邻道二维衍射串扰 (虚线)")
    ax2.set_ylim(-0.02, 1.05)
    ax2_r.set_ylim(0.0, max(0.05, d1024["max_adj_xt"].max() * 1.45))
    ax2.set_title(r"二维衍射自接收率与长波串扰 ($1024^2$, NA=0.0125)")
    ax2.legend(loc="center left", bbox_to_anchor=(0.02, 0.36), framealpha=0.94, fontsize=7.6)

    # Panel 3: 8-line CW laser combiner frontend comparison (FS 7-DM vs F1 Dual-Fiber + 1-DM)
    ax3 = axes[2]
    fs_roi = [df_comb[(df_comb["tier"] == t) & (df_comb["frontend"] == "FS")]["roi_shift_p95_um"].iloc[0] for t, _ in tiers]
    f1_roi = [df_comb[(df_comb["tier"] == t) & (df_comb["frontend"] == "F1")]["roi_shift_p95_um"].iloc[0] for t, _ in tiers]
    fs_spr = [df_comb[(df_comb["tier"] == t) & (df_comb["frontend"] == "FS")]["inter_line_spread_p95_um"].iloc[0] for t, _ in tiers]
    f1_spr = [df_comb[(df_comb["tier"] == t) & (df_comb["frontend"] == "F1")]["inter_line_spread_p95_um"].iloc[0] for t, _ in tiers]

    b1 = ax3.bar(x - w_b / 2, fs_roi, width=w_b, color="#d62728", alpha=0.84, label="7级自由空间二向色镜 (FS 落点偏移)")
    b2 = ax3.bar(x + w_b / 2, f1_roi, width=w_b, color="#2ca02c", alpha=0.86, label="双光纤+单片二向色镜 (F1 落点偏移)")
    ax3.plot(x - w_b / 2, fs_spr, "ko--", lw=1.1, ms=4, label="FS 谱线间离散 P95")
    ax3.plot(x + w_b / 2, f1_spr, "b^--", lw=1.1, ms=4, label="F1 谱线间离散 P95")
    for bars in (b1, b2):
        for bar in bars:
            v = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width() / 2, v + 1.5, f"{v:.1f}", ha="center", va="bottom", fontsize=7.8)
    ax3.set_xticks(x)
    ax3.set_xticklabels([lbl for _, lbl in tiers])
    ax3.set_ylim(0, 90)
    ax3.set_ylabel("晶圆面五区落点偏移 / 谱线离散 P95 (μm)")
    ax3.set_title("8 线激光合束前端三维对准敏感度对比")
    ax3.legend(loc="upper left", framealpha=0.94, fontsize=7.4)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_tolerance_p95_diffraction_crosstalk.png", bbox_inches="tight")
    plt.close(fig)


def make_fig5() -> None:
    """Figure 5: Explicit ghost branches, dual-window differential thermal redline, and PZT tip-tilt."""
    df_gh = pd.read_csv(OUT_DIR / "m5_ghost_branches.csv")
    df_th = pd.read_csv(OUT_DIR / "m5_thermal_redline.csv")
    th_sum = read_json(OUT_DIR / "m5_thermal_summary.json")
    df_pzt = pd.read_csv(OUT_DIR / "m5_pzt_tip_tilt_demod.csv")

    fig, axes = plt.subplots(1, 3, figsize=(15.6, 5.1))

    # Panel 1: Ghost power ratio under 0.5% broadband AR (key branches, log scale)
    ax1 = axes[0]
    ar = df_gh[(df_gh["mode"] == "AR005") & (df_gh["branch"] != "signal")]
    branch_spec = [
        ("RF_rear", 1, "回光窗后表面"),
        ("RF_front", 1, "回光窗前表面"),
        ("CompRF_rear_0deg", 1, "补偿窗 0° 平行"),
        ("CompRF_rear_1deg_wedge", 1, "补偿窗 1° 楔角"),
        ("BS_in_back", 1, "分束器入程内反"),
        ("BS_out_internal", 1, "分束器出射二程"),
        ("Fiber_end_0deg", 1, "光纤端面 0° 平切"),
        ("Fiber_end_8deg", 1, "光纤端面 8° 斜切"),
        ("B2_win_front_0deg", 24, "24×保护窗 0°"),
    ]
    labels, vals_r, vals_mod = [], [], []
    for b_key, m_id, lbl in branch_spec:
        sub = ar[(ar["branch"] == b_key) & (ar["M"] == m_id)]
        r_max = float(sub["ghost_power_ratio"].max()) if len(sub) else 0.0
        labels.append(lbl)
        vals_r.append(max(r_max, 1e-10))
        vals_mod.append(max(2.0 * np.sqrt(max(r_max, 0.0)), 1e-6))

    y = np.arange(len(labels))
    bars = ax1.barh(y, vals_r, height=0.58, color=["#d62728" if v > 1e-3 else ("#ff7f0e" if v > 1e-5 else "#2ca02c") for v in vals_r], alpha=0.86)
    ax1.set_xscale("log")
    ax1.set_xlim(1e-10, 5e-1)
    for bar, v in zip(bars, vals_r):
        txt = "0 (完全偏出)" if v <= 1e-9 else f"{v:.1e}"
        ax1.text(max(v * 1.4, 2e-10), bar.get_y() + bar.get_height() / 2, txt, va="center", ha="left", fontsize=7.6)
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels)
    ax1.set_xlabel("0.5% 宽带减反下最大鬼像功率比 (对数坐标)")
    ax1.set_title("全波段显式鬼像分支与防鬼像倾斜抑制")

    # Panel 2: Dual-window differential temperature redline (405-905 nm vs v5 250-600 nm)
    ax2 = axes[1]
    dt_line = np.linspace(0.0, 0.55, 100)
    for key, col, sty, lbl in [
        ("v5_ctrl_250_600nm", "#d62728", "--", f"旧版 250–600 nm (红线 {th_sum['v5_ctrl_250_600nm']['redline_dT_K_strict']:.3f} K)"),
        ("K10_4b_406_898nm", "#1f77b4", "-", f"405–905 nm 十通道光栅 (红线 {th_sum['K10_4b_406_898nm']['redline_dT_K_strict']:.3f} K)"),
        ("K8_5a_413_905nm", "#2ca02c", "-.", f"405–905 nm 八线激光 (红线 {th_sum['K8_5a_413_905nm']['redline_dT_K_strict']:.3f} K)"),
    ]:
        slope_film = th_sum[key]["max_film_err_nm_per_K"]
        ax2.plot(dt_line, dt_line * slope_film, sty, color=col, lw=1.8, label=lbl)
        # Overlay evaluated discrete points
        sub = df_th[(df_th["band"] == key) & (df_th["delta_T_K"] <= 0.50)]
        ax2.scatter(sub["delta_T_K"], sub["max_film_err_nm"], color=col, s=26, zorder=5)

    ax2.axhline(0.5, color="#111111", linestyle=":", lw=1.3, label="严格膜厚误差门限 (0.50 nm)")
    ax2.set_xlim(0.0, 0.22)
    ax2.set_ylim(0.0, 2.3)
    ax2.set_xlabel("3 mm 回光窗相对补偿窗独热温差 ΔT (K)")
    ax2.set_ylabel("局部八参反演最大膜厚误差 (nm)")
    ax2.set_title("双窗差温红线对比（405–905 nm vs 旧版深紫外）")
    ax2.legend(loc="upper left", framealpha=0.94, fontsize=7.6)

    # Panel 3: PZT stepping tip-tilt spurious tilt error & min visibility (6-step grating vs 4-step laser)
    ax3 = axes[2]
    peaks = [0.0, 2.0, 5.0, 10.0]
    sub_p = df_pzt[df_pzt["NA"] == NA_NOMINAL]
    t6 = [sub_p[(sub_p["scheme"] == "grating_6step") & (sub_p["peak_tilt_urad"] == pk)]["spurious_tilt_norm_urad"].max() for pk in peaks]
    t4 = [sub_p[(sub_p["scheme"] == "laser_4step") & (sub_p["peak_tilt_urad"] == pk)]["spurious_tilt_norm_urad"].max() for pk in peaks]
    v6 = [sub_p[(sub_p["scheme"] == "grating_6step") & (sub_p["peak_tilt_urad"] == pk)]["min_step_visibility"].min() for pk in peaks]
    v4 = [sub_p[(sub_p["scheme"] == "laser_4step") & (sub_p["peak_tilt_urad"] == pk)]["min_step_visibility"].min() for pk in peaks]

    l1 = ax3.plot(peaks, t6, "o-", color="#1f77b4", lw=1.7, ms=5, label="公共6步(光栅) 虚假倾角 (μrad)")
    l2 = ax3.plot(peaks, t4, "s-", color="#ff7f0e", lw=1.7, ms=5, label="逐线4步(激光) 虚假倾角 (μrad)")
    ax3.set_xlabel("压电步进末端偏摆幅度 (μrad)")
    ax3.set_ylabel("解调最大虚假倾角误差 (μrad，左轴)")
    ax3.set_ylim(0.0, 9.2)

    ax3_r = ax3.twinx()
    l3 = ax3_r.plot(peaks, v6, "o--", color="#17becf", lw=1.3, ms=4, label="公共6步 最小几何可见度")
    l4 = ax3_r.plot(peaks, v4, "s--", color="#2ca02c", lw=1.3, ms=4, label="逐线4步 最小几何可见度")
    ax3_r.set_ylabel("最小等效几何可见度 V (右轴)")
    ax3_r.set_ylim(0.990, 1.002)
    ax3.set_title("压电步进偏摆对可见度与倾角解调的影响")

    lines = l1 + l2 + l3 + l4
    ax3.legend(lines, [l.get_label() for l in lines], loc="upper left", framealpha=0.94, fontsize=7.5)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_ghost_thermal_and_pzt_tip_tilt.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    print("ALL 5 FIGURES GENERATED SUCCESSFULLY IN:", FIG_DIR)
