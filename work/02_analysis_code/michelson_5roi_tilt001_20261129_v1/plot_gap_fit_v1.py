"""Plot the local fit, channel residuals, and the coarse cavity search."""
import argparse
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fit_directory", type=Path)
    args = p.parse_args()
    directory = args.fit_directory
    output = directory / "gap_fit.png"
    if output.exists():
        raise FileExistsError(output)
    result = json.loads((directory / "fit.json").read_text(encoding="utf-8"))
    with np.load(directory / "fit_arrays.npz", allow_pickle=False) as z:
        nm = z["wavelength_nm"]
        obs, fit = z["observed_8x"], z["full_fit_8x"]
        grid, error = z["period_scan_gap_um"], z["period_scan_rmse"]
    params = result["finite_scan_fits"]["8"]["fits"]
    fig, axs = plt.subplots(2, 2, figsize=(12.4, 7.2), constrained_layout=True)
    colors = plt.get_cmap("tab10")
    ax = axs[0, 0]
    ax.plot(grid, error, color="#28456f")
    ax.scatter([grid[np.argmin(error)]], [error.min()], color="#a94b19", zorder=3)
    ax.set(title="Coarse point-frequency search", xlabel="Central gap (μm)", ylabel="Ratio RMS")
    local = (nm >= 399) & (nm <= 401)
    ax = axs[0, 1]
    for c in (0, 2):
        ax.plot(nm[local], obs[c, local], color=colors(c), label=f"ROI {c} simulated")
        ax.plot(nm[local], fit[c, local], color="#313846", ls="--", lw=0.85,
                label="Finite-scan fit" if c == 0 else None)
    ax.set(title="Full-band fit near 400 nm", xlabel="Wavelength (nm)", ylabel="Sample / PEC")
    ax.legend(frameon=False)

    ax = axs[1, 0]
    bins = np.linspace(nm.min(), nm.max(), 241)
    ids = np.minimum(np.searchsorted(bins, nm, side="right")-1, len(bins)-2)
    count = np.bincount(ids, minlength=len(bins)-1)
    for channel, row in enumerate(fit-obs):
        rms = np.sqrt(np.bincount(ids, weights=row**2, minlength=len(count))/count)
        ax.semilogy((bins[:-1]+bins[1:])/2, rms, color=colors(channel), label=f"ROI {channel}")
    ax.set(title="Residual by wavelength", xlabel="Wavelength (nm)", ylabel="RMS per plotting bin")
    ax.legend(frameon=False, ncol=2)

    ax = axs[1, 1]
    center = params["full"]["gap_um"]
    tracks = [
        ("200–600 nm", params["full"], colors(0)),
        ("220–598 nm", params["trim"], colors(2)),
    ]
    for label, item, color in tracks:
        offsets = 1000*(np.array([x["gap_um"] for x in item["trajectory"]])-center)
        ax.plot(np.arange(len(offsets)), offsets, marker="o", color=color, label=label)
    ax.set(title="Finite-scan refinement", xlabel="Iteration",
           ylabel="Gap relative to full-band solution (nm)")
    ax.legend(frameon=False)
    for ax in axs.flat:
        ax.grid(alpha=0.24)
    fig.savefig(output, dpi=180)
    plt.close(fig)

if __name__ == "__main__":
    main()
