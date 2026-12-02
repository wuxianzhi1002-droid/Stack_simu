"""Render five paired spectra and interferograms, using the same recovery in both runs."""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from prepare_run_v1 import ROOT, PREVIOUS

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def plot_extrema(ax, x, y, label, color, bins=1200):
    lo, hi = np.min(x), np.max(x)
    index = np.minimum(((x - lo) / (hi - lo) * bins).astype(int), bins - 1)
    low, high = np.full(bins, np.inf), np.full(bins, -np.inf)
    np.minimum.at(low, index, y)
    np.maximum.at(high, index, y)
    centers = lo + (np.arange(bins) + 0.5) / bins * (hi - lo)
    ok = np.isfinite(low) & np.isfinite(high)
    ax.vlines(centers[ok], low[ok], high[ok], color=color, linewidth=0.48,
              alpha=0.68, label=label)

def make_figure(path, x, series, xlabel, ylabel, inset, bounds, valid=None, echo=None):
    windows = [inset] + ([] if echo is None else [echo])
    columns = 1 + len(windows)
    fig, axes = plt.subplots(5, columns, figsize=(6.5 * columns, 10), constrained_layout=True)
    colors = ("#526176", "#c04b12")
    titles = ("Previous sample, 0.001°", "New sample, 0.01°")
    for channel, row in enumerate(axes):
        full = row[0]
        mask = valid[channel] if valid is not None else np.ones(len(x), dtype=bool)
        for values, color, name in zip(series, colors, titles):
            plot_extrema(full, x[mask], values[channel, mask], name, color)
            for detail, window in zip(row[1:], windows):
                local = mask & (x >= window[0]) & (x <= window[1])
                detail.plot(x[local], values[channel, local], color=color, lw=1.2, label=name)
        full.set_xlim(*bounds)
        for detail, window in zip(row[1:], windows):
            detail.set_xlim(*window)
            detail.locator_params(axis="x", nbins=5)
        full.set_ylabel(f"ROI {channel}\n{ylabel}")
        for ax in row:
            ax.grid(alpha=0.25)
    axes[0, 0].set_title("Full interval · per-bin extrema")
    axes[0, 1].set_title(f"Detail · {inset[0]} to {inset[1]}")
    axes[0, 1].legend(fontsize=9)
    if echo is not None:
        axes[0, 2].set_title("Near the cavity round-trip delay")
    for ax in axes[-1]:
        ax.set_xlabel(xlabel)
    fig.savefig(path, dpi=190)
    plt.close(fig)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collection", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    corrected = Path("guard_filon_correction_01")
    old = ROOT / PREVIOUS / corrected / "data.npz"
    new = args.collection / "output" / corrected / "data.npz"
    for path in (old, new):
        receipt = json.loads(path.with_name("report.json").read_text(encoding="utf-8"))
        if sha(path) != receipt["data_sha256"]:
            raise ValueError(f"Invalid source hash: {path}")
    with np.load(old) as base, np.load(new) as run:
        old_ratio, new_ratio = base["ratio_8x"], run["ratio_8x"]
        if not np.array_equal(base["opd_m"], run["opd_m"]):
            raise ValueError("The two OPD grids differ")
        opd = run["opd_m"]
        nu = np.fft.rfftfreq(len(opd) - 1, d=80e-9)
        nm = np.divide(1e9, nu, out=np.zeros_like(nu), where=nu != 0)
        mask = base["mask_8x"] & run["mask_8x"]
        sample0, sample1 = base["sample_ac_8x"], run["sample_ac_8x"]
        reference0, reference1 = base["reference_ac_8x"], run["reference_ac_8x"]
        denom = np.max(abs(reference0), axis=1)[:, None]
        ref_new = np.max(abs(reference1), axis=1)[:, None]
        if not np.all(denom > 0):
            raise ValueError("Zero previous reference signal")
        rows = []
        for roi in range(5):
            i = mask[roi]
            change = new_ratio[roi, i] - old_ratio[roi, i]
            if not np.isfinite(change).all() or not len(change):
                raise ValueError(f"Invalid on-mask spectrum ROI {roi}")
            where = np.argmax(abs(change))
            ac_change = abs(sample1[roi] - sample0[roi]) / np.max(abs(sample0[roi]))
            peak_shift = int(np.argmax(ac_change))
            rows.append({
                "max_ac_change_over_old_sample_peak": float(ac_change[peak_shift]),
                "max_ac_change_opd_mm": float(opd[peak_shift] * 1e3),
                "roi": roi, "common_frequency_bins": int(i.sum()),
                "ratio_change_rms": float(np.sqrt(np.mean(change**2))),
                "ratio_change_max_abs": float(abs(change)[where]),
                "max_change_wavelength_nm": float(nm[i][where]),
                "sample_ac_peak_new_over_old": float(np.max(abs(sample1[roi])) /
                                                     np.max(abs(sample0[roi]))),
                "reference_ac_peak_new_over_old": float(ref_new[roi,0] / denom[roi,0]),
                "reference_ac_delta_over_old_peak": float(np.max(abs(reference1[roi]-reference0[roi])) /
                                                            denom[roi,0]),
            })
    args.output.mkdir(parents=True, exist_ok=False)
    # Native wavenumber order is descending wavelength; reverse for monotonic plot axes.
    make_figure(args.output / "five_roi_spectra.png", nm[1:][::-1],
                (old_ratio[:, 1:][:, ::-1], new_ratio[:, 1:][:, ::-1]),
                "Wavelength (nm)", "Sample / PEC", (399, 401), (200, 600), mask[:,1:][:,::-1])
    make_figure(args.output / "five_roi_interferograms.png", opd * 1e3,
                (sample0 / denom, sample1 / denom), "OPD (mm)",
                "AC / old PEC peak", (-0.004, 0.004), (-8, 8), echo=(-0.204, -0.196))
    payload = {"rows": rows, "source_sha256": {old.as_posix(): sha(old), new.as_posix(): sha(new)},
               "scope": "Same nominal source, layout, OPD, PEC and Filon frequency grid; no absolute power or hardware accuracy."}
    (args.output / "comparison.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload))

if __name__ == "__main__":
    main()
