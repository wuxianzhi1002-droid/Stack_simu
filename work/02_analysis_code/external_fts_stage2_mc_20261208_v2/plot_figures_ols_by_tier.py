"""Generate OLS-only Stage 2 diagnostic figures split by perturbation tier."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2"
SUMMARY_JSON = OUT_DIR / "stage2_summary.json"
FIG_OUT_DIR = OUT_DIR / "figures/ols_by_tier"

PARAMETERS = (
    "d_gap_nm",
    "d_beta_x_deg",
    "d_beta_y_deg",
    "d_HSQ_nm",
    "d_PSS_nm",
    "d_SOC_nm",
    "d_TiO2_nm",
)

BATCH_INFO = {
    "mc1": ("mc1_top6_errors", "MC-1 Top-6 Error Sources"),
    "mc2": ("mc2_combined_power", "MC-2 Full-24 Combined & C4a/C4b Ablation"),
    "mc3": ("mc3_reference_strategy", "MC-3 Reference Acquisition Strategy"),
    "mc4": ("mc4_zpd_estimators", "MC-4 Bidirectional ZPD Offset & Estimators"),
}


def category_label(batch: str, g: dict) -> str:
    if batch == "mc1":
        return f'{g["factor"]} / {g["point"]}'
    if batch == "mc2":
        return f'{g["point"]} / {g["c4"]}'
    if batch == "mc3":
        return str(g["strategy"])
    if batch == "mc4":
        return f'{g["zpd"]:g} nm / {g["estimator"]}'
    raise ValueError(f"Unknown batch: {batch}")


def plot_batch_tier(batch: str, tier: int, groups: list[dict], out_path: Path) -> None:
    stem, batch_title = BATCH_INFO[batch]
    selected = sorted(
        groups,
        key=lambda g: (g["zpd"] or 0.0, category_label(batch, g)),
    )
    categories = list(dict.fromkeys(category_label(batch, g) for g in selected))

    figsize = (22, 10.0) if batch == "mc4" else (16.5, 8.8)
    fig, axes = plt.subplots(2, 4, figsize=figsize, layout="constrained")

    legend_handles = None
    for ax, param in zip(axes.flat, PARAMETERS):
        x = np.array([categories.index(category_label(batch, g)) for g in selected], dtype=float)
        medians = np.array([g["errors"][param]["absolute"]["median"] for g in selected], dtype=float)
        q95s = np.array([g["errors"][param]["absolute"]["q95"] for g in selected], dtype=float)

        h_med, = ax.plot(
            x, medians, "o", color="#1f77b4", markersize=6.5, label="OLS median", zorder=4
        )
        h_q95, = ax.plot(
            x, q95s, "o", color="#ff7f0e", fillstyle="none", markeredgewidth=1.6, markersize=7.5,
            label="OLS q95", zorder=3
        )
        if legend_handles is None:
            legend_handles = [h_med, h_q95]

        all_vals = np.concatenate([medians, q95s])
        vmin, vmax = float(np.min(all_vals)), float(np.max(all_vals))
        span = vmax - vmin
        if span < 0.01 * max(abs(vmax), 1e-6):
            pad = max(0.05 * max(abs(vmax), 1e-6), 1e-4)
            ax.set_ylim(max(0.0, vmin - pad), vmax + pad)
        else:
            ax.set_ylim(max(0.0, vmin - 0.06 * span) if vmin >= 0 else vmin - 0.06 * span, vmax + 0.08 * span)

        ax.ticklabel_format(useOffset=False, axis="y")
        ax.set_xticks(range(len(categories)))
        rot = 65 if batch == "mc4" else 35
        fsize = 7.8 if batch == "mc4" else 9.0
        ax.set_xticklabels(categories, rotation=rot, ha="right", fontsize=fsize)
        ax.set_ylabel(param.removeprefix("d_"), fontsize=10)
        ax.grid(True, axis="y", alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    ax_leg = axes.flat[-1]
    ax_leg.axis("off")
    if legend_handles is not None:
        ax_leg.legend(
            handles=legend_handles,
            loc="center",
            frameon=True,
            fontsize=11,
            title=f"{batch.upper()} | OLS Only | Tier {tier}\n(n = {selected[0]['count']} seeds/group)",
            title_fontsize=10.5,
        )

    fig.suptitle(f"{batch_title} — OLS Only (Tier {tier})", fontsize=13.5, fontweight="bold")
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def main() -> None:
    FIG_OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    ols_groups = [
        g for g in summary["groups"]
        if g["reference"] == "theta_opt" and g["solver"] == "ols"
    ]

    generated = []
    for batch in ("mc1", "mc2", "mc3", "mc4"):
        stem, _ = BATCH_INFO[batch]
        sub = [g for g in ols_groups if g["batch"] == batch]
        tiers = sorted({int(g["tier"]) for g in sub})
        for tier in tiers:
            tier_groups = [g for g in sub if int(g["tier"]) == tier]
            out_path = FIG_OUT_DIR / f"{stem}_ols_tier{tier}.png"
            plot_batch_tier(batch, tier, tier_groups, out_path)
            generated.append(out_path)
            print(f"Saved {out_path} ({len(tier_groups)} groups)")


if __name__ == "__main__":
    main()
