"""Generate the 4 scientific comparison figures and seal SHA-256 manifests for Verification B v2."""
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
    V1_OUT,
    ComplexCavityModel8P,
    Port1Radiometry,
    atomic_json,
    file_sha256,
    load_frozen_bundle,
    verify_frozen_inputs,
)
from m1_8p_crlb_band_selection import compute_complex_jacobians_8p

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans", "Arial", "SimHei"],
    "axes.unicode_minus": False,
    "font.size": 9,
})


def plot_fig1() -> Path:
    m1 = json.loads((OUT_DIR / "m1_8p_band_selection.json").read_text(encoding="utf-8"))
    bundle = load_frozen_bundle()
    rad = Port1Radiometry("Diel_5050")
    wave_grid = np.arange(200.0, 600.1, 1.0)
    _, _, cross_w = rad.channel_powers_W(wave_grid, budget_mode="filtered_eq99x", filter_bw_nm=0.05)
    cross_nW_per_nm = np.mean(np.abs(cross_w), axis=0) * 1e9 / (0.05 * np.sqrt(np.pi / (4.0 * np.log(2.0))))

    model = ComplexCavityModel8P(wave_grid, bundle["geometry"])
    jac8 = compute_complex_jacobians_8p(model, np.append(bundle["theta_opt"], 0.0), linewidth_fwhm_nm=0.05)
    j_norm8 = np.linalg.norm(jac8["j_scaled"], axis=(1, 2))

    v1_up = m1["v1_configs_upgraded_to_8p"]
    res8 = m1["reselected_8p_configs"]
    sel_sets = [
        ("v1 FullUV-Eopt-K10", v1_up["FullUV_Eopt_K10|equal_total_power|20s|dl0.05|dz0"]["wavelengths_nm"], "#d62728", "^"),
        ("v1 Opt250-Dopt-K10", v1_up["Opt250_Dopt_K10|equal_total_power|20s|dl0.05|dz0"]["wavelengths_nm"], "#1f77b4", "o"),
        ("v2 FullUV-8P-Eopt-K15", res8["FullUV_8P_Eopt_K15|dl0.05|dz0"]["20s_equal"]["wavelengths_nm"], "#2ca02c", "s"),
        ("v2 Opt250-8P-Dopt-K10", res8["Opt250_8P_Dopt_K10|dl0.05|dz0"]["20s_equal"]["wavelengths_nm"], "#9467bd", "D"),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.4), layout="constrained")
    ax1 = axes[0]
    ax1_r = ax1.twinx()
    ax1.plot(wave_grid, cross_nW_per_nm, color="#333333", lw=1.4, label="Port_1 |C| (nW/nm)")
    ax1_r.plot(wave_grid, j_norm8, color="#ff7f0e", lw=1.1, alpha=0.8, label="8P ||J_scaled||_F")
    for idx_s, (name, wls, col, mk) in enumerate(sel_sets):
        y_pos = np.full(len(wls), 1.4 + idx_s * 1.45)
        ax1.scatter(wls, y_pos, color=col, marker=mk, s=36, zorder=5, label=name)
    ax1.set_xlabel("Wavelength (nm)")
    ax1.set_ylabel("Port_1 mean cross spectral density (nW/nm)")
    ax1_r.set_ylabel("8-param Jacobian Frobenius norm")
    ax1.set_title("(a) 8P Re-Selected vs v1 Wavelengths & Port_1 Throughput")
    ax1.grid(alpha=0.25)
    h1, lb1 = ax1.get_legend_handles_labels()
    h2, lb2 = ax1_r.get_legend_handles_labels()
    ax1.legend(h1 + h2, lb1 + lb2, fontsize=7.5, loc="upper right")

    ax2 = axes[1]
    fts = m1["fts_reference_20s_diel5050"]
    params6 = ["gap_nm", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm", "dz_arm_nm"]
    x = np.arange(len(params6))

    def vals6(d: dict) -> list[float]:
        return [d.get(p, np.nan) for p in params6]

    series = [
        ("FTS 53334 (20s Fisher, 7P)", vals6(fts["20s"]["fisher_1sigma"]), "#000000", "--o"),
        ("FTS 53334 (1s Fisher, 7P)", vals6(fts["1s"]["fisher_1sigma"]), "#666666", ":^"),
        ("v2 Opt250-K10 (20s filt 0.05nm, 8P)", vals6(v1_up["Opt250_Dopt_K10|filtered_eq99x|20s|dl0.05|dz0"]["crlb_8p_1sigma"]), "#ff7f0e", "-D"),
        ("v1 Opt250-K10 (20s Equal, 7P)", vals6(v1_up["Opt250_Dopt_K10|equal_total_power|20s|dl0.05|dz0"]["crlb_7p_1sigma"]), "#1f77b4", "--s"),
        ("v2 Opt250-K10 (20s Equal, 8P)", vals6(v1_up["Opt250_Dopt_K10|equal_total_power|20s|dl0.05|dz0"]["crlb_8p_1sigma"]), "#1f77b4", "-s"),
        ("v1 FullUV-Eopt-K10 (20s Equal, 7P)", vals6(v1_up["FullUV_Eopt_K10|equal_total_power|20s|dl0.05|dz0"]["crlb_7p_1sigma"]), "#d62728", "--^"),
        ("v2 FullUV-Eopt-K10 (20s Equal, 8P)", vals6(v1_up["FullUV_Eopt_K10|equal_total_power|20s|dl0.05|dz0"]["crlb_8p_1sigma"]), "#d62728", "-^"),
        ("v2 FullUV-8P-Eopt-K15 (20s Equal, 8P)", vals6(res8["FullUV_8P_Eopt_K15|dl0.05|dz0"]["20s_equal"]["crlb_8p_1sigma"]), "#2ca02c", "-o"),
    ]
    for label, vals, col, fmt in series:
        ax2.semilogy(x, vals, fmt, color=col, lw=1.4, markersize=5, label=label)
    ax2.axhline(1.0, color="#b22222", ls=":", lw=1.0, label="Strict gap limit (1.0 nm)")
    ax2.axhline(0.5, color="#8b0000", ls="-.", lw=1.0, label="Strict film limit (0.5 nm)")
    ax2.set_xticks(x, ["L0", "HSQ", "PSS", "SOC", "TiO2", "dZ_arm"])
    ax2.set_ylabel("Linear CRLB 1-sigma (nm)")
    ax2.set_title("(b) 7P Fixed-Zero vs 8P Unknown-dZ_arm CRLB (dl=0.05 nm)")
    ax2.grid(which="both", alpha=0.25)
    ax2.legend(fontsize=7.0, loc="lower left", ncol=1)

    fig_dir = OUT_DIR / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    out_path = fig_dir / "fig1_8p_vs_7p_crlb.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig2() -> Path:
    df = pd.read_csv(OUT_DIR / "m2_dz_arm_ablation.csv")
    abl = df[df["task_group"] == "dz_ablation_rf_ar"].copy()
    dz_order = [-5000.0, -500.0, -50.0, -10.0, -2.0, 0.0, 2.0, 10.0, 50.0, 500.0, 5000.0]
    x = np.arange(len(dz_order))
    x_lbl = ["-5um", "-500", "-50", "-10", "-2", "0", "+2", "+10", "+50", "+500", "+5um"]

    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.2), layout="constrained")
    ax1 = axes[0]
    styles = [
        ("Opt250_Dopt_K10", "7P_rigid_zero", "7P Rigid Zero (Opt250-K10)", "#d62728", "--s"),
        ("FullUV_Eopt_K10", "7P_rigid_zero", "7P Rigid Zero (FullUV-K10)", "#ff7f0e", ":^"),
        ("Opt250_Dopt_K10", "8P_blind", "8P Blind Coupled (Opt250-K10)", "#1f77b4", "-o"),
        ("FullUV_Eopt_K10", "8P_blind", "8P Blind Coupled (FullUV-K10)", "#2ca02c", "-D"),
    ]
    for cfg, sm, leg, col, fmt in styles:
        sub = abl[(abl["config"] == cfg) & (abl["solver_mode"] == sm)].set_index("dz_arm_true_nm").reindex(dz_order)
        ax1.semilogy(x, np.maximum(sub["abs_gap_nm"], 1e-4), fmt, color=col, lw=1.6, ms=5, label=leg)
    ax1.axhline(1.0, color="#b22222", ls=":", lw=1.1, label="Strict |dL0| limit (1.0 nm)")
    ax1.axhline(100.0, color="#000000", ls="-.", lw=1.0, label="Fringe skip threshold (100 nm)")
    ax1.set_xticks(x, x_lbl, rotation=25)
    ax1.set_xlabel("True Reference-Arm Offset dZ_arm (nm / um)")
    ax1.set_ylabel("Inverted Cavity Gap Error |dL0| (nm)")
    ax1.set_title("(a) Gap Error Collapse (7P Rigid) vs Closure (8P Blind) [RF AR 0.5%, dT=0.25K]")
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=7.3, loc="upper center")

    ax2 = axes[1]
    for cfg, sm, leg, col, fmt in styles:
        sub = abl[(abl["config"] == cfg) & (abl["solver_mode"] == sm)].set_index("dz_arm_true_nm").reindex(dz_order)
        ax2.semilogy(x, np.maximum(sub["max_film_abs_err_nm"], 1e-4), fmt, color=col, lw=1.6, ms=5, label=leg)
    ax2.axhline(0.5, color="#8b0000", ls=":", lw=1.1, label="Strict max film error limit (0.5 nm)")
    ax2.set_xticks(x, x_lbl, rotation=25)
    ax2.set_xlabel("True Reference-Arm Offset dZ_arm (nm / um)")
    ax2.set_ylabel("Max Film Thickness Error (nm)")
    ax2.set_title("(b) Film Thickness Collapse (7P Rigid) vs Closure (8P Blind)")
    ax2.grid(which="both", alpha=0.25)
    ax2.legend(fontsize=7.3, loc="lower right")

    out_path = OUT_DIR / "figures/fig2_dz_arm_ablation.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig3() -> Path:
    m3 = json.loads((OUT_DIR / "m3_8p_mc_summary.json").read_text(encoding="utf-8"))
    df_g = pd.DataFrame(m3["groups"])
    df_g = df_g[df_g["solver"] == "primary_wls_or_map"].copy()

    # Load FTS v2 & Verification B v1 baselines for direct 3-way horizontal reference
    fts_v2 = json.loads(STAGE2_SUMMARY_JSON.read_text(encoding="utf-8"))
    fts_groups = [g for g in fts_v2["groups"] if g["reference"] == "theta_opt" and g["solver"] == "wls"]
    fts_mc3_mon = next(
        g for g in fts_groups
        if g["batch"] == "mc3" and g["factor"] == "all" and g["tier"] == 1
        and g["point"] == "main" and g["strategy"] == "simultaneous_power_monitor" and g["c4"] == "drift"
    )
    v1_m3 = json.loads((V1_OUT / "m3_mc_summary.json").read_text(encoding="utf-8"))
    v1_df = pd.DataFrame(v1_m3["groups"])
    v1_s4_prior = v1_df[(v1_df["config"] == "FullUV_Eopt_K10") & (v1_df["scenario"] == "S4_ALL_prior") & (v1_df["solver"] == "primary_wls_or_map")].iloc[0]
    v1_s4_free = v1_df[(v1_df["config"] == "FullUV_Eopt_K10") & (v1_df["scenario"] == "S4_ALL_free") & (v1_df["solver"] == "primary_wls_or_map")].iloc[0]

    regimes_order = [
        "C1_E1_1s", "C1_E1_filt20s",
        "C2_S3_B1bE2_T1", "C2_S3_B1bE2_T2",
        "C3_S4_free_stdPZT", "C3_S4_free_closedPZT",
        "C4_S4_prior_stdPZT", "C4_S4_prior_closedPZT",
    ]
    short_lbl = [
        "C1\nE1 1s", "C1\nFilt 0.05nm\n20s",
        "C2\nB1b+E2 T1", "C2\nB1b+E2 T2",
        "C3 Free\nStd PZT", "C3 Free\nClosed PZT",
        "C4 Prior\nStd PZT", "C4 Prior\nClosed PZT",
    ]

    fig, axes = plt.subplots(3, 1, figsize=(13.6, 11.2), sharex=True, layout="constrained")
    x = np.arange(len(regimes_order))
    cfgs = [
        ("FullUV_Eopt_K10", "#d62728", "o"),
        ("Opt250_Dopt_K10", "#1f77b4", "s"),
        ("FullUV_8P_Eopt_K15", "#2ca02c", "^"),
    ]

    # Panel (a): Gap median & Q95 error vs FTS v2 & v1
    ax1 = axes[0]
    for cfg, col, mk in cfgs:
        sub = df_g[df_g["config"] == cfg].set_index("regime").reindex(regimes_order)
        ax1.semilogy(x, np.maximum(sub["gap_abs_median_nm"], 1e-4), marker=mk, color=col, lw=1.6, label=f"v2 {cfg} median")
        ax1.semilogy(x, np.maximum(sub["gap_abs_q95_nm"], 1e-4), marker=mk, ls="--", fillstyle="none", color=col, lw=1.0, alpha=0.75)
    ax1.axhline(1.0, color="#b22222", ls=":", lw=1.2, label="Strict |dL0| limit (1.0 nm)")
    ax1.axhline(fts_mc3_mon["errors"]["d_gap_nm"]["absolute"]["median"], color="#000000", ls="-.", lw=1.2,
                label=f"FTS v2 MC-3 Mon WLS median ({fts_mc3_mon['errors']['d_gap_nm']['absolute']['median']:.3f} nm, 20% skip)")
    ax1.axhline(v1_s4_free["gap_abs_median_nm"], color="#7f7f7f", ls=":", lw=1.1,
                label=f"v1 7P S4_free FullUV-K10 median ({v1_s4_free['gap_abs_median_nm']:.3f} nm)")
    ax1.set_ylim(2e-4, 60.0)
    ax1.set_ylabel("|dL0| Error (nm)")
    ax1.set_title("(a) C1-C4 8P Coupled Cavity Gap Error (Solid: Median, Dashed: Q95) vs v1 & FTS v2")
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=7.3, ncol=2, loc="upper left")

    # Panel (b): Strict 7-param pass rate with Wilson 95% CI
    ax2 = axes[1]
    width = 0.25
    for idx_c, (cfg, col, _) in enumerate(cfgs):
        sub = df_g[df_g["config"] == cfg].set_index("regime").reindex(regimes_order)
        offset = (idx_c - 1.0) * width
        rates = sub["strict_pass_rate"].to_numpy() * 100.0
        lo = np.array([ci[0] for ci in sub["strict_wilson_95"]]) * 100.0
        hi = np.array([ci[1] for ci in sub["strict_wilson_95"]]) * 100.0
        yerr = np.vstack([np.maximum(rates - lo, 0.0), np.maximum(hi - rates, 0.0)])
        ax2.bar(x + offset, rates, width=width, color=col, alpha=0.85, yerr=yerr, capsize=3, error_kw={"lw": 1.0}, label=f"v2 {cfg}")
        for xi, sk in zip(x + offset, sub["fringe_skip_rate"] * 100.0):
            if sk > 0:
                ax2.text(xi, 102, f"skip {sk:.0f}%", ha="center", va="bottom", fontsize=6.5, color=col, rotation=90)
    ax2.axhline(v1_s4_prior["strict_pass_rate"] * 100.0, color="#7f7f7f", ls="--", lw=1.1,
                label=f"v1 7P S4_prior FullUV-K10 ({v1_s4_prior['strict_pass_rate']*100:.0f}%, n=10)")
    ax2.set_ylim(0, 118)
    ax2.set_ylabel("Strict 7P Pass % (Wilson 95% CI)")
    ax2.set_title("(b) Strict 7-Param Joint Pass Rate (<1 nm gap, <0.5 nm films, <0.002 deg; n=20 seeds)")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(fontsize=7.6, ncol=4, loc="upper right")

    # Panel (c): Geometry-only (<1 nm gap & <0.002 deg tilt & 0 skip) pass rate with Wilson 95% CI
    ax3 = axes[2]
    for idx_c, (cfg, col, _) in enumerate(cfgs):
        sub = df_g[df_g["config"] == cfg].set_index("regime").reindex(regimes_order)
        offset = (idx_c - 1.0) * width
        rates = sub["geom_pass_rate"].to_numpy() * 100.0
        lo = np.array([ci[0] for ci in sub["geom_wilson_95"]]) * 100.0
        hi = np.array([ci[1] for ci in sub["geom_wilson_95"]]) * 100.0
        yerr = np.vstack([np.maximum(rates - lo, 0.0), np.maximum(hi - rates, 0.0)])
        ax3.bar(x + offset, rates, width=width, color=col, alpha=0.85, yerr=yerr, capsize=3, error_kw={"lw": 1.0}, label=f"v2 {cfg}")
    ax3.set_ylim(0, 115)
    ax3.set_xticks(x, short_lbl)
    ax3.set_ylabel("Geometry-Only Pass % (Wilson 95% CI)")
    ax3.set_title("(c) Geometry-Only Pass Rate (<1 nm gap, <0.002 deg tilt, no fringe skip; n=20 seeds)")
    ax3.grid(axis="y", alpha=0.25)
    ax3.legend(fontsize=7.6, ncol=3, loc="lower left")

    out_path = OUT_DIR / "figures/fig3_v2_coupled_mc_vs_v1_fts.png"
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


def plot_fig4() -> Path:
    m4 = json.loads((OUT_DIR / "m4_8p_multicavity_summary.json").read_text(encoding="utf-8"))
    df_g = pd.DataFrame(m4["groups"])
    cfgs_tested = m4["configs_tested"]
    gaps = [50.0, 100.0, 500.0]
    x = np.arange(len(gaps))

    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.2), layout="constrained")
    ax1 = axes[0]
    palette = ["#2ca02c", "#d62728", "#1f77b4"]
    for idx, cfg in enumerate(cfgs_tested):
        col = palette[idx % len(palette)]
        sub_c0 = df_g[(df_g["config"] == cfg) & (df_g["regime"] == "C0_zero_coupled")].set_index("gap_um").reindex(gaps)
        sub_c2 = df_g[(df_g["config"] == cfg) & (df_g["regime"] == "C2_S3_B1bE2_T1")].set_index("gap_um").reindex(gaps)
        ax1.semilogy(x, np.maximum(sub_c0["gap_abs_median_nm"], 1e-4), "--o", color=col, lw=1.3, label=f"{cfg} C0_zero_coupled |dL0|")
        ax1.semilogy(x, np.maximum(sub_c2["gap_abs_median_nm"], 1e-4), "-s", color=col, lw=1.7, label=f"{cfg} C2_S3_T1 |dL0| median (n=10)")
        ax1.semilogy(x, np.maximum(sub_c2["gap_abs_q95_nm"], 1e-4), ":^", color=col, lw=1.1, alpha=0.8, label=f"{cfg} C2_S3_T1 |dL0| Q95")
        for xi, sk in zip(x, sub_c2["fringe_skip_rate"] * 100.0):
            if sk > 0:
                ax1.annotate(f"skip {sk:.0f}%", (xi, max(float(sub_c2["gap_abs_q95_nm"].iloc[int(xi)]), 1e-4)),
                             textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7.5, color=col)
    ax1.axhline(1.0, color="#b22222", ls=":", lw=1.2, label="Strict |dL0| limit (1.0 nm)")
    ax1.set_xticks(x, ["50 um", "100 um", "500 um"])
    ax1.set_xlabel("Nominal Cavity Length L0 (um)")
    ax1.set_ylim(2e-4, 15.0)
    ax1.set_ylabel("|dL0| Error (nm)")
    ax1.set_title("(a) 8P Coupled Multi-Cavity Inversion (dl=0.05 nm, 3 mm RF, random dT & dZ_arm)")
    ax1.grid(which="both", alpha=0.25)
    ax1.legend(fontsize=7.2, loc="upper left")

    ax2 = axes[1]
    w_plot = np.linspace(200.0, 600.0, 201)
    for g_um, col in ((50.0, "#2ca02c"), (100.0, "#1f77b4"), (500.0, "#d62728")):
        opd = 2.0 * g_um * 1000.0
        vis = np.exp(-(np.pi ** 2 / (4.0 * np.log(2.0))) * ((0.05 * opd / (w_plot ** 2)) ** 2))
        ax2.plot(w_plot, vis, "-", color=col, lw=1.6, label=f"L0={g_um:.0f} um (dl=0.05 nm)")
    # Also overlay dz_arm median errors on twin axis
    ax2_r = ax2.twinx()
    for idx, cfg in enumerate(cfgs_tested):
        sub_c2 = df_g[(df_g["config"] == cfg) & (df_g["regime"] == "C2_S3_B1bE2_T1")].set_index("gap_um").reindex(gaps)
        w_pts = [240.0 + idx * 15.0, 390.0 + idx * 15.0, 540.0 + idx * 15.0]
        ax2_r.bar(w_pts, sub_c2["dz_arm_abs_median_nm"], width=12.0, alpha=0.55, color=palette[idx % len(palette)],
                  label=f"{cfg} |d(dZ_arm)| med (nm)")
    ax2.set_xlabel("Wavelength (nm) / Cavity Groups (50, 100, 500 um)")
    ax2.set_ylabel("First-Order Cavity Visibility (dl=0.05 nm)")
    ax2_r.set_ylabel("C2_S3_T1 Median |d(dZ_arm)| (nm)")
    ax2.set_title("(b) Spectral Visibility Roll-Off & Reference-Arm Recovery Error")
    ax2.set_ylim(0.0, 1.05)
    ax2.grid(alpha=0.25)
    h1, lb1 = ax2.get_legend_handles_labels()
    h2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, lb1 + lb2, fontsize=7.2, loc="lower right")

    out_path = OUT_DIR / "figures/fig4_v2_multicavity_8p.png"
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
