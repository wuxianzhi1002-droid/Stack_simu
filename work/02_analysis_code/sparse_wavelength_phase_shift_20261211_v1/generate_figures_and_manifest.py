"""Generate the 4 scientific comparison figures and seal SHA-256 manifests for Verification B."""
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
    STAGE2_SUMMARY_JSON,
    ComplexCavityModel,
    Port1Radiometry,
    atomic_json,
    file_sha256,
    load_frozen_bundle,
    verify_frozen_inputs,
)
from m1_band_selection_crlb import compute_complex_jacobians

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans", "Arial", "SimHei"],
    "axes.unicode_minus": False,
    "font.size": 9,
})


def plot_fig1() -> Path:
    m1 = json.loads((OUT_DIR / "m1_band_selection_results.json").read_text(encoding="utf-8"))
    bundle = load_frozen_bundle()
    rad = Port1Radiometry("Diel_5050")
    wave_grid = np.arange(200.0, 600.1, 1.0)
    _, _, cross_w = rad.channel_powers_W(wave_grid, budget_mode="filtered_eq99x", filter_bw_nm=0.3)
    cross_uW_per_nm = np.mean(np.abs(cross_w), axis=0) * 1e6 / (0.3 * np.sqrt(np.pi / (4.0 * np.log(2.0))))

    model = ComplexCavityModel(wave_grid, bundle["geometry"])
    jac = compute_complex_jacobians(model, bundle["theta_opt"])
    j_norm = np.linalg.norm(jac["j_scaled"], axis=(1, 2))

    cfgs = m1["configs"]
    sel_sets = [
        ("FullUV-Eopt-K10", cfgs["Diel_5050|equal_total_power|20s|FullUV_200_600|K10|e_opt"]["wavelengths_nm"], "#d62728", "^"),
        ("Opt250-Dopt-K10", cfgs["Diel_5050|equal_total_power|20s|NoDUV_250_600|K10|d_opt"]["wavelengths_nm"], "#1f77b4", "o"),
        ("Opt250-Dopt-K15", cfgs["Diel_5050|equal_total_power|20s|NoDUV_250_600|K15|d_opt"]["wavelengths_nm"], "#2ca02c", "s"),
        ("NUV300-Dopt-K10", cfgs["Diel_5050|equal_total_power|20s|NUV_300_600|K10|d_opt"]["wavelengths_nm"], "#9467bd", "D"),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), layout="constrained")
    ax1 = axes[0]
    ax1_r = ax1.twinx()
    l1 = ax1.plot(wave_grid, cross_uW_per_nm * 1e3, color="#333333", lw=1.4, label="Port_1 |C| (nW/nm)")
    l2 = ax1_r.plot(wave_grid, j_norm, color="#ff7f0e", lw=1.1, alpha=0.8, label="||J_scaled||_F")
    ax1.axvspan(205.5, 207.5, color="#cccccc", alpha=0.35, label="206-207 nm (smooth in 0-deg window)")
    for idx_s, (name, wls, col, mk) in enumerate(sel_sets):
        y_pos = np.full(len(wls), 1.5 + idx_s * 1.4)
        ax1.scatter(wls, y_pos, color=col, marker=mk, s=36, zorder=5, label=name)
    ax1.set_xlabel("Wavelength (nm)")
    ax1.set_ylabel("Port_1 mean cross spectral density (nW/nm)")
    ax1_r.set_ylabel("7-param Jacobian Frobenius norm")
    ax1.set_title("(a) Optimal Discrete Wavelengths & Port_1 UV-Vis Throughput")
    ax1.grid(alpha=0.25)
    h1, lb1 = ax1.get_legend_handles_labels()
    h2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(h1 + h2, lb1 + lb2, fontsize=7.5, loc="upper right", ncol=1)

    ax2 = axes[1]
    fts = m1["fts_reference_53334_bins"]["Diel_5050"]
    params = ["gap_nm", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm"]
    x = np.arange(len(params))
    series = [
        ("FTS 53334 (20s OLS)", [fts["20s"]["ols_1sigma"][p] for p in params], "#555555", "--s"),
        ("FTS 53334 (20s Fisher)", [fts["20s"]["fisher_1sigma"][p] for p in params], "#000000", "-o"),
        ("FTS 53334 (1s Fisher)", [fts["1s"]["fisher_1sigma"][p] for p in params], "#7f7f7f", ":^"),
        ("PZT Opt250-K10 (20s EQ99X filt 0.3nm)", [cfgs["Diel_5050|filtered_eq99x|20s|NoDUV_250_600|K10|d_opt"]["crlb_1sigma"][p] for p in params], "#ff7f0e", "-D"),
        ("PZT Opt250-K10 (1s Equal Power)", [cfgs["Diel_5050|equal_total_power|1s|NoDUV_250_600|K10|d_opt"]["crlb_1sigma"][p] for p in params], "#1f77b4", "-o"),
        ("PZT Opt250-K10 (20s Equal Power)", [cfgs["Diel_5050|equal_total_power|20s|NoDUV_250_600|K10|d_opt"]["crlb_1sigma"][p] for p in params], "#2ca02c", "-s"),
        ("PZT FullUV-Eopt-K10 (20s Equal Power)", [cfgs["Diel_5050|equal_total_power|20s|FullUV_200_600|K10|e_opt"]["crlb_1sigma"][p] for p in params], "#d62728", "-^"),
    ]
    for label, vals, col, fmt in series:
        ax2.semilogy(x, vals, fmt, color=col, lw=1.4, markersize=5, label=label)
    ax2.axhline(1.0, color="#b22222", ls=":", lw=1.0, label="Strict gap limit (1.0 nm)")
    ax2.axhline(0.5, color="#8b0000", ls="-.", lw=1.0, label="Strict film limit (0.5 nm)")
    ax2.set_xticks(x, ["L0", "HSQ", "PSS", "SOC", "TiO2"])
    ax2.set_ylabel("Linear CRLB 1-sigma (nm)")
    ax2.set_title("(b) CRLB Comparison: Discrete PZT vs 53,334-bin FTS (Diel_5050)")
    ax2.grid(which="both", alpha=0.25)
    ax2.legend(fontsize=7.2, loc="lower left")

    fig_dir = OUT_DIR / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    out_path = fig_dir / "fig1_band_selection_crlb.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig2() -> Path:
    df_sw = pd.read_csv(OUT_DIR / "m2_coherence_sweep.csv")
    drift = json.loads((OUT_DIR / "m2_thermal_drift_bias.json").read_text(encoding="utf-8"))["thermal_drift_bias_results"]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), layout="constrained")
    ax1 = axes[0]
    ar_sub = df_sw[df_sw["r_top_mode"] == "diel_ar_0p5pct"]
    for wl, col, ls in ((200.0, "#d62728", "--"), (400.0, "#1f77b4", "-"), (600.0, "#9467bd", "-.")):
        s_rf = ar_sub[(ar_sub["wl_nm"] == wl) & (ar_sub["gap_um"] == 100.0)].sort_values("dl_fwhm_nm")
        ax1.loglog(s_rf["dl_fwhm_nm"], np.maximum(s_rf["v_rf_etalon_coh"], 1e-12), ls, color=col, lw=1.6,
                   label=f"3 mm RF Etalon @ {wl:.0f} nm")
    for gap, col, mk in ((50.0, "#2ca02c", "^"), (100.0, "#000000", "o"), (300.0, "#ff7f0e", "s"), (1000.0, "#8c564b", "v")):
        s_c = ar_sub[(ar_sub["wl_nm"] == 400.0) & (ar_sub["gap_um"] == gap)].sort_values("dl_fwhm_nm")
        ax1.loglog(s_c["dl_fwhm_nm"], np.maximum(s_c["v_cavity_1st_order"], 1e-12), marker=mk, ms=4.5, color=col, lw=1.4,
                   label=f"Air Cavity {gap:.0f} um @ 400 nm")
    s_c250 = ar_sub[(ar_sub["wl_nm"] == 250.0) & (ar_sub["gap_um"] == 100.0)].sort_values("dl_fwhm_nm")
    ax1.loglog(s_c250["dl_fwhm_nm"], np.maximum(s_c250["v_cavity_1st_order"], 1e-12), ":", color="#000000", lw=1.4,
               label="Air Cavity 100 um @ 250 nm")
    ax1.axvspan(0.05, 0.12, color="#2ca02c", alpha=0.18, label="Golden linewidth window (0.05-0.12 nm)")
    ax1.set_ylim(1e-10, 2.0)
    ax1.set_xlabel("Source FWHM Linewidth (nm)")
    ax1.set_ylabel("Coherence Fringe Visibility")
    ax1.set_title("(a) 3 mm RF Etalon Suppression vs Cavity Visibility")
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=7.2, loc="lower left")

    ax2 = axes[1]
    df_dr = pd.DataFrame(drift)
    plot_items = [
        ("diel_ar_0p5pct", "narrow_laser_1e-4nm", "Narrow 1e-4 nm (AR 0.5%)", "#d62728", "-o"),
        ("uncoated_fresnel", "narrow_laser_1e-4nm", "Narrow 1e-4 nm (Uncoated 4%)", "#8b0000", "--^"),
        ("diel_ar_0p5pct", "medium_0p05nm_uncomp", "0.05 nm Uncompensated (AR 0.5%)", "#ff7f0e", ":s"),
        ("diel_ar_0p5pct", "medium_0p05nm_model_lw", "0.05 nm Model-LW (AR 0.5%)", "#1f77b4", "-s"),
        ("diel_ar_0p5pct", "medium_0p10nm_model_lw", "0.10 nm Model-LW (AR 0.5%)", "#2ca02c", "-D"),
        ("diel_ar_0p5pct", "const_Lc_adaptive_model_lw", "Const-Lc Adaptive Model-LW", "#9467bd", "-^"),
    ]
    for r_m, lbl, leg, col, fmt in plot_items:
        sub = df_dr[(df_dr["r_top_mode"] == r_m) & (df_dr["linewidth_label"] == lbl)].sort_values("delta_T_K")
        ax2.semilogy(sub["delta_T_K"], np.maximum(sub["abs_dL_nm"], 1e-4), fmt, color=col, lw=1.5, label=leg)
    ax2.axhline(1.0, color="#b22222", ls=":", lw=1.1, label="Strict |dL| limit (1.0 nm)")
    ax2.set_xlabel("RF Window Temperature Drift dT (K)")
    ax2.set_ylabel("Inverted Cavity Gap Error |dL0| (nm)")
    ax2.set_title("(b) Thermal-Drift Bias: Narrow Laser vs Golden Medium Linewidth")
    ax2.grid(which="both", alpha=0.25)
    ax2.legend(fontsize=7.3, loc="center right")

    out_path = OUT_DIR / "figures/fig2_rf_etalon_coherence_window.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig3() -> Path:
    m3 = json.loads((OUT_DIR / "m3_mc_summary.json").read_text(encoding="utf-8"))
    df_g = pd.DataFrame(m3["groups"])
    df_g = df_g[df_g["solver"] == "primary_wls_or_map"].copy()

    # Load FTS v2 summary for direct horizontal comparison
    fts_v2 = json.loads(STAGE2_SUMMARY_JSON.read_text(encoding="utf-8"))
    fts_groups = [g for g in fts_v2["groups"] if g["reference"] == "theta_opt" and g["solver"] == "wls"]

    def find_fts(batch, factor, tier=1, point="main", strategy="delayed", c4="drift"):
        for g in fts_groups:
            if (g["batch"] == batch and g["factor"] == factor and g["tier"] == tier
                    and g["point"] == point and g["strategy"] == strategy and g["c4"] == c4):
                return g
        return None

    fts_e1 = find_fts("mc1", "E1", tier=1)
    fts_c5be = find_fts("mc1", "C5_B1b_E2", tier=1)
    fts_mc3_del = find_fts("mc3", "all", tier=1, strategy="delayed")
    fts_mc3_mon = find_fts("mc3", "all", tier=1, strategy="simultaneous_power_monitor")

    scenarios_order = [
        "S1_high_1s", "S1_low_filt_20s", "S2_pzt_unmon", "S2_pzt_mon",
        "S3_B1b_T1", "S3_B1b_T2", "S3_E2_T1", "S3_E2_T2",
        "S3_B1b_E2_T1", "S3_B1b_E2_T2", "S4_ALL_free", "S4_ALL_prior",
    ]
    short_lbl = [
        "S1\n1s", "S1\nFilt20s", "S2\nUnmon", "S2\nMon",
        "S3\nB1b-T1", "S3\nB1b-T2", "S3\nE2-T1", "S3\nE2-T2",
        "S3\nComb-T1", "S3\nComb-T2", "S4\nFree", "S4\nPrior",
    ]

    fig, axes = plt.subplots(2, 1, figsize=(13.5, 8.2), sharex=True, layout="constrained")
    x = np.arange(len(scenarios_order))
    cfgs = [
        ("FullUV_Eopt_K10", "#d62728", "o"),
        ("Opt250_Dopt_K10", "#1f77b4", "s"),
        ("Opt250_Dopt_K15", "#2ca02c", "^"),
        ("NUV300_Dopt_K10", "#9467bd", "D"),
    ]

    ax1 = axes[0]
    for cfg, col, mk in cfgs:
        sub = df_g[df_g["config"] == cfg].set_index("scenario").reindex(scenarios_order)
        ax1.semilogy(x, np.maximum(sub["gap_abs_median_nm"], 1e-4), marker=mk, color=col, lw=1.4, label=f"{cfg} median")
        ax1.semilogy(x, np.maximum(sub["gap_abs_q95_nm"], 1e-4), marker=mk, ls="--", fillstyle="none", color=col, lw=1.0, alpha=0.7)
    ax1.axhline(1.0, color="#b22222", ls=":", lw=1.1, label="Strict |dL| limit (1.0 nm)")
    if fts_mc3_mon:
        ax1.axhline(fts_mc3_mon["errors"]["d_gap_nm"]["absolute"]["median"], color="#000000", ls="-.", lw=1.1,
                    label=f"FTS v2 MC-3 Mon WLS median ({fts_mc3_mon['errors']['d_gap_nm']['absolute']['median']:.2f} nm)")
    if fts_c5be:
        ax1.axhline(fts_c5be["errors"]["d_gap_nm"]["absolute"]["median"], color="#555555", ls=":", lw=1.1,
                    label=f"FTS v2 MC-1 C5_B1b_E2 T1 median ({fts_c5be['errors']['d_gap_nm']['absolute']['median']:.3f} nm)")
    ax1.set_ylabel("|dL0| Error (nm)")
    ax1.set_title("(a) S1-S4 Cavity Gap Error (Solid: Median, Dashed: Q95) vs FTS v2")
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=7.3, ncol=2, loc="upper left")

    ax2 = axes[1]
    width = 0.19
    for idx_c, (cfg, col, _) in enumerate(cfgs):
        sub = df_g[df_g["config"] == cfg].set_index("scenario").reindex(scenarios_order)
        offset = (idx_c - 1.5) * width
        ax2.bar(x + offset, sub["strict_pass_rate"] * 100.0, width=width, color=col, alpha=0.85, label=f"{cfg} Strict Pass %")
        # Annotate nonzero fringe skip rates
        for xi, sk in zip(x + offset, sub["fringe_skip_rate"] * 100.0):
            if sk > 0:
                ax2.text(xi, 102, f"{sk:.0f}%", ha="center", va="bottom", fontsize=6.5, color=col, rotation=90)
    ax2.set_ylim(0, 118)
    ax2.set_xticks(x, short_lbl)
    ax2.set_ylabel("Strict 7-Param Joint Pass Rate (%)")
    ax2.set_title("(b) Strict Joint Pass Rate (<1 nm gap, <0.5 nm film, <0.002 deg; top labels = fringe skip % if >0)")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(fontsize=7.8, ncol=4, loc="upper right")

    out_path = OUT_DIR / "figures/fig3_mc_stress_vs_fts.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig4() -> Path:
    df_m4 = pd.read_csv(OUT_DIR / "m4_multi_cavity_cases.csv")
    df_s3 = df_m4[df_m4["regime"] == "S3_B1b_E2_T1"]

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), layout="constrained")
    ax1 = axes[0]
    gaps = [50.0, 100.0, 500.0]
    x = np.arange(len(gaps))
    styles = [
        ("Opt250_Dopt_K10", 0.00, "#1f77b4", "-o"),
        ("Opt250_Dopt_K10", 0.05, "#1f77b4", "--s"),
        ("Opt250_Dopt_K10", 0.10, "#1f77b4", ":^"),
        ("Opt250_Dopt_K15", 0.05, "#2ca02c", "--D"),
        ("FullUV_Eopt_K10", 0.05, "#d62728", "--v"),
    ]
    for cfg, dl, col, fmt in styles:
        vals = []
        for g in gaps:
            sub = df_s3[(df_s3["config"] == cfg) & (df_s3["gap_um"] == g) & (df_s3["linewidth_nm"] == dl)]
            vals.append(float(sub["abs_gap_nm"].median()))
        ax1.semilogy(x, np.maximum(vals, 1e-4), fmt, color=col, lw=1.5, label=f"{cfg} (dl={dl:.2f} nm)")
    ax1.axhline(1.0, color="#b22222", ls=":", lw=1.1, label="Strict |dL| limit (1.0 nm)")
    ax1.set_xticks(x, ["50 um", "100 um", "500 um"])
    ax1.set_xlabel("Nominal Cavity Length L0 (um)")
    ax1.set_ylabel("S3 (B1b+E2 T1) Median |dL0| (nm)")
    ax1.set_title("(a) Multi-Cavity Blind Inversion Error under S3 Mismatch")
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=7.5, loc="upper left")

    ax2 = axes[1]
    w_plot = np.linspace(200.0, 600.0, 201)
    for g_um, col in ((50.0, "#2ca02c"), (100.0, "#1f77b4"), (500.0, "#d62728")):
        for dl, ls in ((0.05, "-"), (0.10, "--")):
            opd = 2.0 * g_um * 1000.0
            vis = np.exp(-(np.pi ** 2 / (4.0 * np.log(2.0))) * ((dl * opd / (w_plot ** 2)) ** 2))
            ax2.plot(w_plot, vis, ls, color=col, lw=1.5, label=f"L0={g_um:.0f} um, dl={dl:.2f} nm")
    ax2.set_xlabel("Wavelength (nm)")
    ax2.set_ylabel("First-Order Cavity Fringe Visibility")
    ax2.set_title("(b) Cavity Visibility Spectral Roll-Off at 50 / 100 / 500 um")
    ax2.set_ylim(-0.02, 1.05)
    ax2.grid(alpha=0.25)
    ax2.legend(fontsize=7.5, loc="lower right")

    out_path = OUT_DIR / "figures/fig4_multi_cavity_adaptivity.png"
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
