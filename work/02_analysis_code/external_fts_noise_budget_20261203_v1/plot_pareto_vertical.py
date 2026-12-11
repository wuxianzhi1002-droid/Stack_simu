"""Generate vertical Pareto error budget figure with concise item codes only."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "work/04_results_and_datasets/external_fts_noise_budget_20261203_v1"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

SHORT_LABEL_MAP = {
    "E1_T1e-3_20s": "E1",
    "C2a_random_jitter": "C2a_rand",
    "A1_unmonitored": "A1_unmon",
    "A1_sim_monitor": "A1_mon",
    "D3_oob_shot_penalty": "D3_shot",
}


def short_code(item_id: str) -> str:
    return SHORT_LABEL_MAP.get(item_id, item_id)


def build_combined_table(bias_df: pd.DataFrame, rand_df: pd.DataFrame, det_df: pd.DataFrame) -> pd.DataFrame:
    med = bias_df[bias_df["tier"] == "medium"].copy()
    med_sys = med[med["item_id"] != "A1"][
        ["item_id", "name", "refit_gap_nm", "refit_HSQ_nm"]
    ].copy()
    med_sys["gap_abs_nm"] = med_sys["refit_gap_nm"].abs()
    med_sys["kind"] = "Systematic (Medium)"

    rand_med = rand_df[rand_df["tier"] == "medium"].copy()
    extra = []
    for _, r in rand_med.iterrows():
        extra.append(
            {
                "item_id": r["item_id"],
                "name": r["item_id"],
                "gap_abs_nm": abs(r["ols_1sigma_gap_nm"]),
                "refit_HSQ_nm": abs(r["ols_1sigma_HSQ_nm"]),
                "kind": "Random 1-sigma (Medium)",
            }
        )

    det_nom = det_df[
        (det_df["mode"] == "continuous")
        & np.isclose(det_df["dt_int_s"], 1e-4)
        & np.isclose(det_df["t_throughput"], 1e-3)
        & (det_df["adc_bits"] == 24)
    ]
    if len(det_nom) > 0:
        r = det_nom.iloc[0]
        extra.append(
            {
                "item_id": "E1_T1e-3_20s",
                "name": "Detector E1 (20s, T=1e-3)",
                "gap_abs_nm": abs(r["ols_1sigma_gap_nm"]),
                "refit_HSQ_nm": abs(r["ols_1sigma_HSQ_nm"]),
                "kind": "Random 1-sigma (Medium)",
            }
        )

    comb = pd.concat(
        [med_sys[["item_id", "name", "gap_abs_nm", "refit_HSQ_nm", "kind"]], pd.DataFrame(extra)],
        ignore_index=True,
    )
    comb["short_id"] = comb["item_id"].map(short_code)
    return comb


def plot_pareto_vertical(comb: pd.DataFrame, out_path: Path) -> None:
    comb_l = comb.sort_values("gap_abs_nm", ascending=False).head(15).reset_index(drop=True)
    comb_hsq = (
        comb.assign(hsq_abs=comb["refit_HSQ_nm"].abs())
        .sort_values("hsq_abs", ascending=False)
        .head(15)
        .reset_index(drop=True)
    )

    fig, axes = plt.subplots(2, 1, figsize=(8.4, 9.6), dpi=200)

    specs = [
        (
            axes[0],
            comb_l,
            "gap_abs_nm",
            "#d62728",
            "#1f77b4",
            r"$|\Delta L|$ or $1\sigma(L)$ (nm)",
            "Top-15 Error Sources on Cavity Length L (Medium Tier)",
        ),
        (
            axes[1],
            comb_hsq,
            "hsq_abs",
            "#ff7f0e",
            "#2ca02c",
            r"$|\Delta \mathrm{HSQ}|$ or $1\sigma(\mathrm{HSQ})$ (nm)",
            "Top-15 Error Sources on HSQ Thickness (Medium Tier)",
        ),
    ]

    for ax, df_sub, val_col, sys_col, rnd_col, ylabel, title in specs:
        x = np.arange(len(df_sub))
        vals = df_sub[val_col].to_numpy(dtype=float)
        colors = [sys_col if "Systematic" in k else rnd_col for k in df_sub["kind"]]

        ax.bar(x, vals, width=0.64, color=colors, zorder=3)
        ax.set_yscale("log")
        ymin = max(vals.min() * 0.4, 1e-3)
        ymax = vals.max() * 3.5
        ax.set_ylim(ymin, ymax)

        ax.set_xticks(x)
        ax.set_xticklabels(df_sub["short_id"], rotation=35, ha="right", fontsize=10)
        ax.set_ylabel(ylabel, fontsize=10.5)
        ax.set_title(title, fontsize=11.5, pad=10)
        ax.grid(True, axis="y", alpha=0.35, which="both", zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        handles = [
            Patch(facecolor=sys_col, label="Systematic (Medium)"),
            Patch(facecolor=rnd_col, label="Random 1-sigma (Medium)"),
        ]
        ax.legend(handles=handles, loc="upper right", frameon=True, fontsize=9.5)

    fig.tight_layout(h_pad=2.2)
    fig.savefig(out_path)
    plt.close(fig)


def main() -> None:
    bias_df = pd.read_csv(OUT_DIR / "stage1_bias_sweep.csv")
    rand_df = pd.read_csv(OUT_DIR / "stage1_random_ranking.csv")
    det_df = pd.read_csv(OUT_DIR / "stage1_detector_grid.csv")

    comb = build_combined_table(bias_df, rand_df, det_df)
    out_path = FIG_DIR / "pareto_error_budget_vertical.png"
    plot_pareto_vertical(comb, out_path)
    print(f"Saved vertical pareto chart to {out_path}")


if __name__ == "__main__":
    main()
