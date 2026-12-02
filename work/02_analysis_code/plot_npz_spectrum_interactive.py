"""Interactively plot measured spectra stored in STACK_simu NPZ files.

Examples
--------
python plot_npz_spectrum_interactive.py path/to/file.npz
python plot_npz_spectrum_interactive.py first.npz second.npz
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "npz",
        type=Path,
        nargs="+",
        help="One or more spectrum NPZ files to display.",
    )
    parser.add_argument(
        "--spectrum-key",
        default="spectrum_measured",
        help="NPZ spectrum field (default: spectrum_measured).",
    )
    parser.add_argument(
        "--wavelength-key",
        default="reported_wavelengths_nm",
        help="NPZ wavelength field (default: reported_wavelengths_nm).",
    )
    return parser.parse_args()


def scalar(data: np.lib.npyio.NpzFile, key: str, default: float) -> float:
    return float(np.asarray(data[key]).item()) if key in data.files else default


def main() -> None:
    args = parse_args()
    fig, ax = plt.subplots(figsize=(12, 6))

    for path in args.npz:
        resolved = path.expanduser().resolve()
        with np.load(resolved, allow_pickle=False) as data:
            if args.wavelength_key not in data.files:
                raise KeyError(f"{resolved.name}: missing {args.wavelength_key!r}")
            if args.spectrum_key not in data.files:
                raise KeyError(f"{resolved.name}: missing {args.spectrum_key!r}")
            wavelength_nm = np.asarray(data[args.wavelength_key], dtype=np.float64)
            spectrum = np.asarray(data[args.spectrum_key], dtype=np.float64)
            if wavelength_nm.ndim != 1 or spectrum.shape != wavelength_nm.shape:
                raise ValueError(f"{resolved.name}: wavelength/spectrum shape mismatch")
            true_angle = scalar(data, "true_reflector_angle_deg", float("nan"))
            realization = int(scalar(data, "realization_index", -1))

        label = f"{true_angle:g} deg, r{realization:04d}"
        ax.plot(wavelength_nm, spectrum, linewidth=0.8, label=label)

    ax.set_xlabel("Reported wavelength (nm)")
    ax.set_ylabel("Measured normalized reflectance")
    ax.set_title("Interactive NPZ spectrum viewer")
    ax.grid(True, alpha=0.25)
    ax.set_ylim(bottom=0.0)
    if len(args.npz) > 1:
        ax.legend()
    fig.tight_layout()

    print("Use the toolbar to zoom/pan; move the cursor over the plot to read coordinates.")
    plt.show()


if __name__ == "__main__":
    main()
