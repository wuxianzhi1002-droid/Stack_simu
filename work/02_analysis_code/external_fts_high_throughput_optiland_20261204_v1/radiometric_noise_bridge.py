"""Step 4: End-to-end radiometric power waterfall, exact Stage 1/2 adjoint-DFT
noise linkage, 4 summary figures, and design_verification_manifest.json.
Runs in default Anaconda Python 3.12 (pandas + physics_chain + stage1_random_covariance).
"""
from __future__ import annotations

import csv
import hashlib
import json
import platform
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np
import pandas as pd
import scipy

ROOT = Path(__file__).resolve().parents[3]
NOISE_CODE = ROOT / "work/02_analysis_code/external_fts_noise_budget_20261203_v1"
if str(NOISE_CODE) not in sys.path:
    sys.path.insert(0, str(NOISE_CODE))

from physics_chain import (  # noqa: E402
    PointModel,
    compute_jacobian,
    compute_radiometric_arrays,
    load_frozen_bundle,
)
from stage1_random_covariance import (  # noqa: E402
    build_orthonormal_poly_basis,
    evaluate_detector_scenario,
)

OUT_DIR = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1"
FIG_DIR = OUT_DIR / "figures"
CODE_DIR = Path(__file__).resolve().parent
EQ99X_CSV = ROOT / "wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv"

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def duv_al_reflectance_arr(w_nm: np.ndarray) -> np.ndarray:
    knots_w = np.array([200.0, 220.0, 250.0, 300.0, 400.0, 500.0, 600.0])
    knots_r = np.array([0.85,  0.865, 0.88,  0.90,  0.91,  0.91,  0.90])
    return np.interp(w_nm, knots_w, knots_r)


def c79_sellmeier_approx(w_nm: np.ndarray, c79_anchors: dict[float, float]) -> np.ndarray:
    ws = np.array(sorted(c79_anchors.keys()), dtype=float)
    ns = np.array([c79_anchors[w] for w in ws], dtype=float)
    return np.interp(w_nm, ws, ns)


def uncoated_bs_chain_transmittance(n_w: np.ndarray) -> np.ndarray:
    """
    Exact unpolarized Fresnel throughput of BS1 (illum transmit + return reflect at 45 deg)
    times Michelson BS2 DC (Arm A + Arm B at 45 deg) for uncoated C79-80 silica,
    matching the p<->s flip where BS1 s-pol becomes BS2 s/p mix (plane-matched here).
    """
    th = np.deg2rad(45.0)
    ci = np.cos(th)
    ct = np.sqrt(1.0 - (np.sin(th) / n_w) ** 2)
    rs = (ci - n_w * ct) / (ci + n_w * ct)
    rp = (n_w * ci - ct) / (n_w * ci + ct)
    Rs, Rp = rs**2, rp**2
    Ts, Tp = 1.0 - Rs, 1.0 - Rp
    # BS1illum: 2 surfaces (Ts^2, Tp^2); RF: 2 normal surfaces ((4n/(n+1)^2)^2);
    # BS1ret: reflects off sample-facing surface (Rs, Rp);
    # BS2 DC: Arm A (R*T*T_comp^2) + Arm B (T^2*R*T_bs^2) = 2*R*T^3 per polarization
    T_norm2 = (4.0 * n_w / (n_w + 1.0) ** 2) ** 2
    t_s = (Ts**2) * T_norm2 * Rs * (2.0 * Rs * (Ts**3))
    t_p = (Tp**2) * T_norm2 * Rp * (2.0 * Rp * (Tp**3))
    return 0.5 * (t_s + t_p)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_end_to_end_powers(kohler: dict, ret: dict) -> tuple[list[dict], dict]:
    """Combine wavelength-resolved Optiland capture with coating scenarios across 200-600 nm."""
    eq_df = pd.read_csv(EQ99X_CSV)
    w_eq = eq_df["wavelength_nm"].to_numpy(dtype=float)
    rad_eq = eq_df["approx_spectral_radiance_mW_mm2_sr_nm"].to_numpy(dtype=float) * 1e-3
    m_in = (w_eq >= 200.0) & (w_eq <= 600.0)
    w_grid = w_eq[m_in]
    L_w = rad_eq[m_in]
    L_tot = float(np.trapz(L_w, w_grid))
    spec_shape = L_w / L_tot  # integrates to 1 over [200, 600]

    r_al = duv_al_reflectance_arr(w_grid)
    c79_anchors = {float(c["wave_nm"]): float(c["n_glass"]) for c in kohler["cases"]}
    n_grid = c79_sellmeier_approx(w_grid, c79_anchors)

    # Coating transmission multipliers excluding the 7 Al mirrors & geometric capture:
    # Illumination mirrors: OAP1, OAP2, M_illum, OAP3 (4); Return/FTS mirrors: OAP4, M_scan/fixed, OAP5 (3) => 7 total Al mirrors!
    # Scenario A (Conservative Broadband UV Metallic 50:50 BS):
    #   BS1 illum (T=0.38 * T_AR=0.99), RF (T_AR^2=0.99^2), BS1 ret (R=0.38),
    #   BS2 DC (2*R*T = 2*0.38*0.38 = 0.2888) * BS2/Comp AR passes (5 surfaces -> 0.99^5)
    t_coated_metal = (r_al**7) * (0.38 * 0.99) * (0.99**2) * 0.38 * (2.0 * 0.38 * 0.38) * (0.99**5)
    # Scenario B (Low-Loss Broadband Dielectric/Hybrid 50:50 BS): R=T=0.47, AR=0.995
    t_coated_diel = (r_al**7) * (0.47 * 0.995) * (0.995**2) * 0.47 * (2.0 * 0.47 * 0.47) * (0.995**5)
    # Scenario C (Control: Bare Uncoated C79-80 BS1 & BS2 on the new high-throughput layout)
    t_uncoated_ctrl = (r_al**7) * uncoated_bs_chain_transmittance(n_grid)

    records = []
    for na in [0.0100, 0.0125, 0.0150]:
        k_rows = sorted([c for c in kohler["cases"] if abs(c["na_sample"] - na) < 1e-6], key=lambda x: x["wave_nm"])
        r_rows = sorted(
            [c for c in ret["crosstalk_records"] if abs(c["na_sample"] - na) < 1e-6 and abs(c["dz_mm"] - 4.0) < 1e-6],
            key=lambda x: x["wave_nm"],
        )
        kw = np.array([c["wave_nm"] for c in k_rows], dtype=float)
        kp_lossless = np.array([c["roi_mean_lossless_uW"] for c in k_rows], dtype=float)  # uW over full 200-600 eq weight
        k_fill = np.array([c["roi_fill_factor_vs_etendue"] for c in k_rows], dtype=float)
        k_unif = np.array([c["roi_uniformity_min_over_max"] for c in k_rows], dtype=float)

        rw = np.array([c["wave_nm"] for c in r_rows], dtype=float)
        r_cap_mean = np.array([float(np.mean(c["self_capture_per_roi"])) for c in r_rows], dtype=float)
        r_cap_min = np.array([float(c["min_self_capture"]) for c in r_rows], dtype=float)

        p_lossless_w = np.interp(w_grid, kw, kp_lossless) * np.interp(w_grid, rw, r_cap_mean)
        p_lossless_mean_uW = float(np.trapz(spec_shape * p_lossless_w, w_grid))

        for scen_id, scen_name, t_w in [
            ("Metal_5050", "Broadband UV Metallic 50:50 BS (R=T=0.38)", t_coated_metal),
            ("Diel_5050", "Low-Loss Broadband 50:50 BS (R=T=0.47)", t_coated_diel),
            ("Uncoated_Control", "Bare Uncoated C79-80 BS Control", t_uncoated_ctrl),
        ]:
            p_det_uW = float(np.trapz(spec_shape * p_lossless_w * t_w, w_grid))
            eff_400 = float(np.interp(400.0, w_grid, t_w))
            eff_mean = p_det_uW / p_lossless_mean_uW
            records.append({
                "na_sample": na,
                "scenario_id": scen_id,
                "scenario_name": scen_name,
                "roi_incident_lossless_uW": float(np.mean(kp_lossless)),
                "kohler_fill_factor_400": float(np.interp(400.0, kw, k_fill)),
                "kohler_unif_min": float(np.min(k_unif)),
                "return_capture_mean": float(np.mean(r_cap_mean)),
                "return_capture_min": float(np.min(r_cap_min)),
                "coating_mirror_eff_mean": float(eff_mean),
                "coating_mirror_eff_400nm": eff_400,
                "detector_dc_power_uW": p_det_uW,
            })

    summary_meta = {
        "L_inband_200_600_W_mm2_sr": L_tot,
        "eff_400nm_metal": float(np.interp(400.0, w_grid, t_coated_metal)),
        "eff_400nm_diel": float(np.interp(400.0, w_grid, t_coated_diel)),
        "eff_400nm_uncoated": float(np.interp(400.0, w_grid, t_uncoated_ctrl)),
    }
    return records, summary_meta


def make_figures(kohler: dict, ret: dict, power_records: list[dict], noise_rows: list[dict], rad_old: dict):
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. optical_layout_3d_2d.png
    comps = ret["mechanical_audit"]["components_xyz_mm"]
    fig = plt.figure(figsize=(14.5, 6.4), dpi=180)
    ax1 = fig.add_subplot(1, 2, 1)
    ax2 = fig.add_subplot(1, 2, 2, projection="3d")

    illum_chain = ["EQ99X", "OAP1", "FS", "OAP2", "M_illum", "AS", "OAP3", "BS1", "RF_Sample"]
    ret_chain = ["RF_Sample", "BS1", "OAP4", "BS2", "M_scan", "BS2", "OAP5", "Detector"]
    armA_chain = ["BS2", "Comp", "M_fixed"]

    def chain_pts(names):
        return np.array([comps[n]["center_mm"] for n in names], dtype=float)

    p_il = chain_pts(illum_chain)
    p_rt = chain_pts(ret_chain)
    p_aA = chain_pts(armA_chain)

    ax1.plot(p_il[:, 0], p_il[:, 1], "-o", color="#1f77b4", lw=2.0, ms=6, label="柯勒照明链 (EQ-99X → RF)")
    ax1.plot(p_rt[:, 0], p_rt[:, 1], "-s", color="#d62728", lw=2.0, ms=6, label="返回路与 FTS 扫描臂 (RF → M_scan → Det)")
    ax1.plot(p_aA[:, 0], p_aA[:, 1], "--^", color="#2ca02c", lw=1.8, ms=6, label="FTS 固定补偿臂 (BS2 → Comp → M_fixed)")
    offsets_2d = {
        "EQ99X": (10, -14), "OAP1": (10, 6), "FS": (10, -10), "OAP2": (12, -10),
        "M_illum": (-38, -14), "AS": (-28, 8), "OAP3": (-36, -12), "BS1": (8, -14),
        "RF_Sample": (8, 8), "OAP4": (10, -10), "BS2": (-28, 8), "Comp": (-10, 12),
        "M_fixed": (10, 8), "M_scan": (-35, 10), "OAP5": (-38, 10), "Detector": (10, 8),
    }
    for name, info in comps.items():
        x, y, z = info["center_mm"]
        r = info["outer_radius_mm"]
        c = Circle((x, y), r, fill=False, ls=":", lw=0.8, color="#555555", alpha=0.65)
        ax1.add_patch(c)
        dx_t, dy_t = offsets_2d.get(name, (6, 6))
        ax1.annotate(name, (x, y), xytext=(dx_t, dy_t), textcoords="offset points", fontsize=8, fontweight="bold")
    ax1.set_xlabel("全局 X (mm)")
    ax1.set_ylabel("全局 Y (mm)")
    ax1.set_title("俯视 X-Y 物理布局与通光包络（最小净空 +10.7 mm）")
    ax1.grid(True, alpha=0.3)
    ax1.axis("equal")
    ax1.legend(loc="lower right", fontsize=8)

    ax2.plot(p_il[:, 0], p_il[:, 1], p_il[:, 2], "-o", color="#1f77b4", lw=2.0, ms=5)
    ax2.plot(p_rt[:, 0], p_rt[:, 1], p_rt[:, 2], "-s", color="#d62728", lw=2.0, ms=5)
    ax2.plot(p_aA[:, 0], p_aA[:, 1], p_aA[:, 2], "--^", color="#2ca02c", lw=1.8, ms=5)
    # Draw sample wafer Z=0 reference patch
    xx, yy = np.meshgrid(np.linspace(-60, 60, 2), np.linspace(-60, 60, 2))
    ax2.plot_surface(xx, yy, np.zeros_like(xx), alpha=0.18, color="#888888")
    for name in ["EQ99X", "OAP2", "OAP3", "RF_Sample", "OAP4", "BS2", "M_scan", "Detector"]:
        x, y, z = comps[name]["center_mm"]
        ax2.text(x, y, z + 10.0, name, fontsize=8)
    ax2.set_xlabel("X (mm)")
    ax2.set_ylabel("Y (mm)")
    ax2.set_zlabel("Z (mm, 光路全在 Z<0)")
    ax2.set_title("三维立体光路（全反射柯勒 + 共轭外置 FTS）")
    ax2.view_init(elev=22, azim=-58)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "optical_layout_3d_2d.png", bbox_inches="tight")
    plt.close(fig)

    # 2. kohler_sample_irradiance_and_na.png
    sr = np.load(OUT_DIR / "kohler_sample_rays_400nm.npz")
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.6), dpi=180)
    x_um = sr["x_mm"] * 1000.0
    y_um = sr["y_mm"] * 1000.0
    w_uW = sr["weight_W"] * 1e6
    hb = axes[0].hist2d(x_um, y_um, bins=55, range=[[-620, 620], [-620, 620]], weights=w_uW, cmap="viridis")
    plt.colorbar(hb[3], ax=axes[0], label="箱内功率 (μW)")
    for idx, (rx, ry) in enumerate([(0, 0), (-250, 0), (250, 0), (0, -250), (0, 250)]):
        axes[0].add_patch(Circle((rx, ry), 100.0, fill=False, ec="white", lw=1.4))
        axes[0].text(rx, ry, f"{idx}", color="white", ha="center", va="center", fontsize=8, fontweight="bold")
    axes[0].set_title("400 nm 样品腔面柯勒光斑与五 ROI")
    axes[0].set_xlabel("样品 X (μm)")
    axes[0].set_ylabel("样品 Y (μm)")
    axes[0].set_aspect("equal")

    # Angular NA distribution inside central ROI vs full spot
    in_r0 = (sr["x_mm"]**2 + sr["y_mm"]**2) <= 0.100**2
    axes[1].hist(sr["na_air"][in_r0], bins=30, range=(0, 0.015), weights=sr["weight_W"][in_r0]*1e6,
                 color="#1f77b4", alpha=0.8, edgecolor="black", lw=0.4)
    axes[1].axvline(0.0125, color="#d62728", ls="--", lw=1.6, label="目标 NA=0.0125")
    axes[1].set_title("ROI 0 入射角分布（空气中有效 NA）")
    axes[1].set_xlabel("空气孔径角 sin θ ≈ NA")
    axes[1].set_ylabel("功率直方 (μW/bin)")
    axes[1].legend(fontsize=8)
    axes[1].grid(True, alpha=0.25)

    # Per-ROI lossless power across 200 / 400 / 600 nm at NA=0.0125
    rois = np.arange(5)
    bw = 0.25
    for k_i, (w_nm, col) in enumerate([(200.0, "#6a3d9a"), (400.0, "#1f77b4"), (600.0, "#ff7f00")]):
        row = next(c for c in kohler["cases"] if abs(c["na_sample"] - 0.0125) < 1e-6 and c["wave_nm"] == w_nm)
        vals = [r["p_lossless_uW"] for r in row["roi_stats"]]
        axes[2].bar(rois + (k_i - 1) * bw, vals, width=bw, color=col, label=f"{int(w_nm)} nm (unif={row['roi_uniformity_min_over_max']:.3f})")
    axes[2].set_xticks(rois)
    axes[2].set_xticklabels([f"ROI {i}" for i in rois])
    axes[2].set_ylabel("无损入射功率 (μW)")
    axes[2].set_title("NA=0.0125 五芯入射功率全波段均匀性")
    axes[2].legend(fontsize=8, loc="lower right")
    axes[2].grid(True, axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "kohler_sample_irradiance_and_na.png", bbox_inches="tight")
    plt.close(fig)

    # 3. relay_spots_crosstalk_visibility.png
    spz = np.load(OUT_DIR / "return_spot_data.npz")
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.6), dpi=180)
    cols = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]
    for idx in range(5):
        xyA = spz[f"xyA_w400_dz4_roi{idx}"] * 1000.0
        xyB = spz[f"xyB_w400_dz4_roi{idx}"] * 1000.0
        axes[0].scatter(xyA[:, 0], xyA[:, 1], s=14, color=cols[idx], marker="o", alpha=0.75, label=f"ROI {idx}")
        axes[0].scatter(xyB[:, 0], xyB[:, 1], s=14, color=cols[idx], marker="x", alpha=0.75)
    axes[0].set_title("400 nm OPD=+8 mm 五芯相对像点离散\n(双臂配准差 ≤0.009 μm，RMS ≤0.038 μm)")
    axes[0].set_xlabel("ΔX (μm)")
    axes[0].set_ylabel("ΔY (μm)")
    axes[0].set_xlim(-0.15, 0.15)
    axes[0].set_ylim(-0.15, 0.15)
    axes[0].legend(fontsize=7.5, loc="upper right")
    axes[0].grid(True, alpha=0.3)

    # U vs Z bar comparison
    uz = ret["u_vs_z_oap4_oap5"]
    u_vals = uz["U_same_side_x"]["roi_rms_um"]
    z_vals = uz["Z_opposite_side_y"]["roi_rms_um"]
    axes[1].bar(rois - 0.18, u_vals, width=0.35, color="#2ca02c", label="U 型共侧消慧差 (最大 0.038 μm)")
    axes[1].bar(rois + 0.18, z_vals, width=0.35, color="#d62728", label="Z 型反侧叠加 (最大 1.824 μm)")
    axes[1].set_xticks(rois)
    axes[1].set_xticklabels([f"ROI {i}" for i in rois])
    axes[1].set_ylabel("RMS 点列半径 (μm)")
    axes[1].set_title("OAP4–OAP5 对称布局慧差对比 (400 nm)")
    axes[1].legend(fontsize=8)
    axes[1].grid(True, axis="y", alpha=0.25)

    # Full-disk self-apodization visibility at OPD=+8mm vs wavelength & NA
    for na, mk, col in [(0.0100, "o", "#1f77b4"), (0.0125, "s", "#2ca02c"), (0.0150, "^", "#d62728")]:
        rows = sorted([c for c in ret["crosstalk_records"] if abs(c["na_sample"] - na) < 1e-6 and c["dz_mm"] == 4.0], key=lambda x: x["wave_nm"])
        axes[2].plot([r["wave_nm"] for r in rows], [r["min_disk_visibility"] for r in rows], marker=mk, lw=1.8, color=col,
                     label=f"NA={na:.4f} (自接收≥{min(r['min_self_capture'] for r in rows)*100:.1f}%)")
    axes[2].set_ylim(0.985, 1.001)
    axes[2].set_xlabel("波长 (nm)")
    axes[2].set_ylabel("全芯积分最低条纹可见度 V (OPD=+8 mm)")
    axes[2].set_title("色散补偿平衡与 +8 mm OPD 自切趾可见度\n(5×5 相邻串扰严格为 0.00)")
    axes[2].legend(fontsize=7.5, loc="lower right")
    axes[2].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "relay_spots_crosstalk_visibility.png", bbox_inches="tight")
    plt.close(fig)

    # 4. power_waterfall_and_stage2_workpoint.png
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=180)
    # Left panel: Power comparison bar (log scale) across old baseline vs new designs
    p_old_nW = float(np.mean(rad_old["ref_dc_W_mean"]) * 1e9)
    p_unctrl_uW = next(r["detector_dc_power_uW"] for r in power_records if r["na_sample"] == 0.0125 and r["scenario_id"] == "Uncoated_Control")
    p_metal_010_uW = next(r["detector_dc_power_uW"] for r in power_records if r["na_sample"] == 0.0100 and r["scenario_id"] == "Metal_5050")
    p_metal_125_uW = next(r["detector_dc_power_uW"] for r in power_records if r["na_sample"] == 0.0125 and r["scenario_id"] == "Metal_5050")
    p_diel_125_uW = next(r["detector_dc_power_uW"] for r in power_records if r["na_sample"] == 0.0125 and r["scenario_id"] == "Diel_5050")
    p_diel_150_uW = next(r["detector_dc_power_uW"] for r in power_records if r["na_sample"] == 0.0150 and r["scenario_id"] == "Diel_5050")

    labels = [
        "旧冻结光路\n(硬光阑+裸石英)",
        "新柯勒+共轭FTS\n(未镀膜裸石英对照)",
        "新架构 NA=0.010\n(金属 50:50 膜)",
        "新架构 NA=0.0125\n(金属 50:50 膜)",
        "新架构 NA=0.0125\n(介电 50:50 膜)",
        "新架构 NA=0.015\n(介电 50:50 膜)",
    ]
    vals_uW = [p_old_nW * 1e-3, p_unctrl_uW, p_metal_010_uW, p_metal_125_uW, p_diel_125_uW, p_diel_150_uW]
    cols_b = ["#7f7f7f", "#ff7f0e", "#1f77b4", "#2ca02c", "#17becf", "#9467bd"]
    bars = axes[0].bar(np.arange(len(labels)), vals_uW, color=cols_b, alpha=0.9)
    axes[0].axhline(2.0, color="#d62728", ls="--", lw=1.6, label="工程目标门槛 (2.0 μW)")
    axes[0].set_yscale("log")
    axes[0].set_ylim(1e-4, 30.0)
    axes[0].set_xticks(np.arange(len(labels)))
    axes[0].set_xticklabels(labels, fontsize=7.5, rotation=15)
    axes[0].set_ylabel("单芯探测器直流光功率 P_dc (μW)")
    axes[0].set_title("不换光源下的单芯功率跃升（0.4 nW → 2–10 μW）")
    for b, v in zip(bars, vals_uW):
        txt = f"{v*1e3:.2f} nW" if v < 0.01 else f"{v:.2f} μW"
        axes[0].text(b.get_x() + b.get_width()/2, v * 1.25, txt, ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    axes[0].legend(loc="upper left", fontsize=8)
    axes[0].grid(True, axis="y", which="both", alpha=0.25)

    # Right panel: Exact adjoint-DFT cavity gap precision vs P_dc
    df_n = pd.DataFrame(noise_rows)
    for dt_s, lbl, col in [(1e-5, "连续 2 s (0.01 ms/pt)", "#d62728"),
                           (1e-4, "连续 20 s (0.1 ms/pt)", "#1f77b4"),
                           (1e-3, "连续 200 s (1.0 ms/pt)", "#2ca02c")]:
        sub = df_n[(df_n["mode"] == "continuous") & (np.isclose(df_n["dt_int_s"], dt_s))].sort_values("detector_dc_power_uW")
        axes[1].loglog(sub["detector_dc_power_uW"], sub["fisher_1sigma_gap_nm"], "-o", color=col, lw=2.0, label=f"{lbl} 加权 Fisher")
        axes[1].loglog(sub["detector_dc_power_uW"], sub["ols_1sigma_gap_nm"], "--s", color=col, lw=1.2, alpha=0.65, label=f"{lbl} 等权 OLS")
    axes[1].axvline(2.0, color="#d62728", ls="--", lw=1.4)
    axes[1].axhline(0.10, color="#444444", ls=":", lw=1.4, label="0.1 nm 腔长精度线")
    axes[1].axvspan(2.0, 5.5, color="#2ca02c", alpha=0.12, label="第二阶段推荐工作区")
    axes[1].set_xlabel("单芯探测器直流光功率 P_dc (μW)")
    axes[1].set_ylabel("腔长精度 1σ_L (nm)")
    axes[1].set_title("精确伴随 DFT 探测链精度与工作点选定（24-bit ADC）")
    axes[1].legend(fontsize=7.2, loc="upper right", ncol=1)
    axes[1].grid(True, which="both", alpha=0.25)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "power_waterfall_and_stage2_workpoint.png", bbox_inches="tight")
    plt.close(fig)


def main():
    kohler = json.loads((OUT_DIR / "kohler_verification.json").read_text(encoding="utf-8"))
    ret = json.loads((OUT_DIR / "return_fts_verification.json").read_text(encoding="utf-8"))

    power_records, coat_meta = compute_end_to_end_powers(kohler, ret)
    print("=== End-to-End Single-Core Detector Power (EQ-99X Unchanged) ===")
    for r in power_records:
        print(
            f"  NA={r['na_sample']:.4f} | {r['scenario_id']:16s} | "
            f"incident={r['roi_incident_lossless_uW']:5.1f} uW -> detector P_dc={r['detector_dc_power_uW']:6.3f} uW"
        )

    # Exact Stage 1 adjoint-DFT covariance linkage
    bundle = load_frozen_bundle()
    rad = compute_radiometric_arrays(bundle, qe_mode="uv_si")
    model = PointModel(bundle["wave_valid"], bundle["geometry"])
    jac_info = compute_jacobian(model, bundle["theta_opt"])
    q_dc = build_orthonormal_poly_basis(bundle["opd_m"][:-1], deg=4)
    p_old_uW = float(np.mean(rad["ref_dc_W_mean"]) * 1e6)  # ~0.0004154 uW

    # Grid of anchor P_dc levels: old (T=1), Uncoated New Control, Metal NA=0.010/0.0125/0.015, DualPort Metal, Diel NA=0.010/0.0125/0.015
    workpoints = [("Old_Baseline_T1", 0.0, p_old_uW)]
    for r in power_records:
        if r["scenario_id"] in ("Uncoated_Control", "Metal_5050", "Diel_5050") and (
            r["scenario_id"] != "Uncoated_Control" or abs(r["na_sample"] - 0.0125) < 1e-6
        ):
            workpoints.append((f"{r['scenario_id']}_NA{r['na_sample']:.4f}", r["na_sample"], r["detector_dc_power_uW"]))
    p_metal_125 = next(
        r["detector_dc_power_uW"] for r in power_records if r["na_sample"] == 0.0125 and r["scenario_id"] == "Metal_5050"
    )
    workpoints.append(("Metal_5050_DualPort_NA0.0125", 0.0125, 2.0 * p_metal_125))

    noise_rows = []
    print("\n=== Exact Adjoint-DFT Precision Bridge ===")
    for tag, na_val, p_dc_uW in workpoints:
        t_eff = p_dc_uW / p_old_uW
        for mode, dt_s in [("continuous", 1e-5), ("continuous", 1e-4), ("continuous", 1e-3), ("step", 1e-3)]:
            res = evaluate_detector_scenario(rad, bundle, jac_info, q_dc, mode, dt_s, t_eff, 24)
            res["workpoint_tag"] = tag
            res["na_sample"] = na_val
            res["detector_dc_power_uW"] = p_dc_uW
            noise_rows.append(res)
            if mode == "continuous" and dt_s in (1e-5, 1e-4, 1e-3) and tag in (
                "Old_Baseline_T1", "Uncoated_Control_NA0.0125", "Metal_5050_NA0.0125", "Metal_5050_DualPort_NA0.0125", "Diel_5050_NA0.0125", "Diel_5050_NA0.0150"
            ):
                print(
                    f"  {tag:22s} | scan={res['scan_wall_s']:5.1f}s | P_dc={p_dc_uW:6.3f} uW (T={t_eff:7.1f}x) | "
                    f"Rf={res['rf_ohm']:.0e} | medSNR_R={res['median_snr_ref']:5.2f} | "
                    f"OLS_L={res['ols_1sigma_gap_nm']:.4f} nm | Fisher_L={res['fisher_1sigma_gap_nm']:.4f} nm"
                )

    make_figures(kohler, ret, power_records, noise_rows, rad)

    pd.DataFrame(noise_rows).to_csv(OUT_DIR / "radiometric_stage2_workpoint.csv", index=False)
    summary = {
        "old_baseline_single_core_dc_uW": p_old_uW,
        "coating_meta": coat_meta,
        "power_records": power_records,
        "noise_workpoints": noise_rows,
        "recommended_stage2_baseline": {
            "na_sample": 0.0125,
            "conservative_bs_coating_single_port_uW": p_metal_125,
            "conservative_bs_coating_dual_port_uW": 2.0 * p_metal_125,
            "upside_diel_single_core_power_uW": next(
                r["detector_dc_power_uW"] for r in power_records if r["na_sample"] == 0.0125 and r["scenario_id"] == "Diel_5050"
            ),
            "scan_mode": "continuous",
            "dt_int_s": 1e-4,
            "scan_wall_s": 20.0,
            "adc_bits": 24,
        },
    }
    (OUT_DIR / "radiometric_stage2_workpoint.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    code_files = sorted(CODE_DIR.glob("*.py"))
    output_files = sorted([p for p in OUT_DIR.glob("*") if p.is_file() and p.name != "design_verification_manifest.json"])
    fig_files = sorted(FIG_DIR.glob("*.png"))
    manifest = {
        "python_noise_env": platform.python_version(),
        "platform": platform.platform(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "pandas": pd.__version__,
        "matplotlib": matplotlib.__version__,
        "code_sha256": {p.name: sha256_file(p) for p in code_files},
        "output_sha256": {p.name: sha256_file(p) for p in output_files},
        "figure_sha256": {p.name: sha256_file(p) for p in fig_files},
    }
    (OUT_DIR / "design_verification_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Saved radiometric_stage2_workpoint.json/csv, 4 PNG figures, and design_verification_manifest.json")


if __name__ == "__main__":
    main()