"""Render the three report figures and export the full design matrices."""
from __future__ import annotations

import os

from audit_freeze import OUT, read
from design import CONTROLS, NEW, PARAM_COLS_8P
from score_cases import FILMS, read_csv, write_csv

os.environ["MPLCONFIGDIR"] = str(OUT / "plot_runtime")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

CONFIGS = (*NEW, *CONTROLS)
SHORT = dict(zip(CONFIGS, ("Vis400 D-opt", "Vis400 E-opt", "Opt250", "FullUV")))
COLORS = dict(zip(CONFIGS, ("#336c91", "#16826c", "#b2682d", "#893e66")))
ROLES = ("equal_1s", "equal_20s", "eq99x_eta030_20s")


def save(fig, name):
    fig.savefig(OUT / name, dpi=180, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def design_figure(design, rows):
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.1), layout="constrained",
                            gridspec_kw={"width_ratios": [1.5, 1.0, 1.1]})
    for index, cfg in enumerate(CONFIGS):
        w = design["downstream_wavelengths_nm"][cfg]
        axs[0].scatter(w, np.full(len(w), index), color=COLORS[cfg], s=21)
    axs[0].set(yticks=np.arange(len(CONFIGS)), yticklabels=[SHORT[c] for c in CONFIGS],
               xlabel="Wavelength (nm)", xlim=(191, 608), title="Downstream wavelength sets")
    axs[0].invert_yaxis()
    axs[0].grid(axis="x", alpha=0.22)
    for i, cfg in enumerate(CONFIGS):
        row = next(r for r in rows if (r["config"], r["regime"]) == (cfg, "equal_20s"))
        cond = row["scaled_condition"]
        axs[1].barh(i, cond, color=COLORS[cfg], height=0.52)
        axs[1].text(cond * 1.07, i, f"{cond:,.0f}", va="center", fontsize=9)
    axs[1].set(xscale="log", xlim=(100, 11000), yticks=[], xlabel="Condition number",
               title="Scaled 8P Jacobian")
    axs[1].invert_yaxis()
    axs[1].grid(axis="x", which="both", alpha=0.18)
    x = np.arange(3)
    for cfg in CONFIGS:
        v = [next(r for r in rows if (r["config"], r["regime"]) == (cfg, mode))["sigma_1"]["PSS_nm"]
             for mode in ROLES]
        axs[2].plot(x, v, label=SHORT[cfg], marker="o", color=COLORS[cfg], lw=1.8)
    axs[2].set(yscale="log", xticks=x, xticklabels=["Equal\n1 s", "Equal\n20 s", "EQ-99X\n20 s"],
               ylabel=r"PSS $1\sigma$ CRLB (nm)", title="Detector-noise limit")
    axs[2].grid(axis="y", which="both", alpha=0.20)
    axs[2].legend(frameon=False, fontsize=8)
    save(fig, "fig1_wavelength_condition_crlb.png")


def nominal_figure(rows):
    fig, axs = plt.subplots(1, 2, figsize=(13.7, 4.4), sharey=True, layout="constrained")
    regimes = (
        ("C2_B1b_T1", "B1b"), ("C2_E2_T1", "E2"), ("C2_S3_B1bE2_T1", "B1b + E2"),
        ("C3_floor001_closedPZT", "All, no prior"), ("C4_S4_prior_closedPZT", "All, with prior"),
    )
    colors = ("#c56a36", "#4687b5", "#7e6496", "#087f71", "#303541")
    offsets = np.linspace(-0.30, 0.30, len(regimes))
    for ax, cfg in zip(axs, NEW):
        for offset, color, (regime, label) in zip(offsets, colors, regimes):
            g = next(r for r in rows if r["stage"] == "M3" and r["source"] == "specialty"
                     and r["config"] == cfg and r["regime"] == regime)
            med = np.array([g[f"{f}_nm_median"] for f in FILMS])
            q95 = np.array([g[f"{f}_nm_Q95"] for f in FILMS])
            x = np.arange(len(FILMS)) + offset
            ax.vlines(x, med, q95, color=color, linewidth=1.7)
            ax.plot(x, med, "o", color=color, label=label, ms=4.5)
        ax.axhline(1.0, color="#555555", linestyle="--", lw=1)
        ax.set(xticks=np.arange(len(FILMS)), xticklabels=FILMS, title=SHORT[cfg], yscale="log")
        ax.grid(axis="y", which="both", alpha=0.18)
    axs[0].set_ylabel("Absolute film error (nm)\nDot = median, line = median to Q95")
    axs[1].legend(frameon=False, fontsize=8, ncols=2)
    save(fig, "fig2_nominal_film_error_ablation.png")


def blind_figure(rows, cases):
    fig, axs = plt.subplots(1, 2, figsize=(13.4, 4.6), layout="constrained")
    x = np.arange(len(CONFIGS))
    for c, off in zip(CONFIGS, x):
        loc = [r for r in rows if r["stage"] == "M4" and r["config"] == c]
        for i, field in enumerate(("films_lt_1p0", "films_lt1_and_L0", "films_lt1_and_geometry")):
            row = next(r for r in loc if r["regime"] == "A01")
            rate = row[f"{field}_rate"]
            lo, hi = row[f"{field}_wilson_lo"], row[f"{field}_wilson_hi"]
            pos = off + (i - 1) * 0.20
            color = ("#2d8792", "#65476c", "#47494e")[i]
            axs[0].errorbar(pos, rate, [[max(0.0, rate - lo)], [max(0.0, hi - rate)]], fmt="o", color=color,
                            capsize=3, ms=4.5, label=("Four films", "Films + L0", "Films + geometry")[i] if off == 0 else None)
    axs[0].set(xticks=x, xticklabels=[SHORT[c] for c in CONFIGS], ylim=(-0.04, 1.07),
               ylabel="Pass fraction and Wilson 95% CI", title="A01, same ten frozen truth cases")
    axs[0].tick_params(axis="x", labelrotation=15)
    axs[0].legend(loc="upper left", fontsize=8, frameon=False)
    axs[0].grid(axis="y", alpha=0.18)
    for cfg in CONFIGS:
        vals = sorted((int(r["case_id"]), float(r["abs_max_film_nm"]))
                      for r in cases if r["stage"] == "M4" and r["config"] == cfg and r["regime"] == "A01")
        axs[1].plot(*zip(*vals), "o-", color=COLORS[cfg], label=SHORT[cfg], lw=1.3, ms=4)
    axs[1].axhline(1, color="#555555", linestyle="--", lw=1)
    axs[1].set(xticks=np.arange(10,20), xlabel="Frozen case ID", ylabel="Maximum film error (nm)", yscale="log",
               title="Paired A01 errors")
    axs[1].grid(axis="y", which="both", alpha=0.18)
    axs[1].legend(frameon=False, fontsize=8)
    save(fig, "fig3_mid100_blind_benchmark.png")


def main():
    design = read(OUT / "m1_design.json")
    raw = design["metrics"]
    stats = read(OUT / "all_group_statistics.json")
    cases = read_csv(OUT / "all_case_scores.csv")
    main_rows = [r for r in raw if r["selection"] in (design["downstream_selection"], "frozen_k10")]
    design_figure(design, main_rows)
    nominal_figure(stats)
    blind_figure(stats, cases)
    crlb, correlation = [], []
    for row in raw:
        ident = {k: row[k] for k in ("config", "selection", "regime", "K", "scaled_condition",
                                    "weighted_scaled_condition", "tol_fisher_min_eigenvalue", "tol_fisher_logdet")}
        crlb.append({**ident, "wavelengths_nm": ";".join(f"{w:g}" for w in row["wavelengths_nm"]), **row["sigma_1"]})
        for name, vectors in zip(PARAM_COLS_8P, row["correlation"]):
            correlation.append({**ident, "parameter": name, **dict(zip(PARAM_COLS_8P, vectors))})
    write_csv(OUT / "m1_crlb_comparison.csv", crlb)
    write_csv(OUT / "m1_correlation_matrices.csv", correlation)


if __name__ == "__main__":
    main()

