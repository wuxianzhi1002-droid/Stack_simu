"""Audit initial values and plot the multistart fit after the solution is sealed."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from fit_gap_v1 import CONFIG, hash_file, load

# Agreement between fits on decimated spectra. These tolerances are used to
# count starts that reached the same local solution, not to score accuracy.
AGREEMENT = np.array([0.001, 0.00001, 0.00001, 0.01, 0.01, 0.01, 0.01])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    directory = parser.parse_args().directory
    score_file = directory / "score.json"
    figure_file = directory / "fit.png"
    if score_file.exists() or figure_file.exists():
        raise FileExistsError("Scoring outputs already exist")
    fit_file = directory / "fit.json"
    fit_hash = hash_file(fit_file)
    if fit_hash != (directory / "fit.sha256").read_text(encoding="utf-8").split()[0]:
        raise ValueError("Fitted parameters have not been sealed")
    record = load(fit_file)
    starts_file = directory / "multistart.json"
    if hash_file(starts_file) != record["multistart_sha256"]:
        raise ValueError("Multistart checksum mismatch")
    trials = load(starts_file)
    if len(trials) != record["start_count"]:
        raise ValueError("Incorrect number of trials")
    selected = record["selected_start"] - 1
    solutions = np.array([trial["solution"] for trial in trials])
    starts = np.array([trial["initial"] for trial in trials])
    succeeded = np.array([trial["status"] > 0 for trial in trials])
    agrees = succeeded & np.all(abs(solutions - solutions[selected]) <= AGREEMENT, axis=1)

    generated = load(CONFIG)["case"]
    reference = np.array([generated["gap_um"], generated["beta_x_deg"],
                          generated["beta_y_deg"], *generated["film_nm"]])
    initial_delta = abs(starts - reference)
    fit = np.array(record["finite_scan_8x"]["parameters"])
    difference = fit - reference
    combined_tilt = lambda angles: float(np.rad2deg(np.arctan(np.linalg.norm(
        np.tan(np.deg2rad(angles))))))
    score = {
        "fit_sha256": fit_hash, "generation_config_sha256": hash_file(CONFIG),
        "parameters": record["parameters"], "nominal_parameters": reference.tolist(),
        "selected_start_parameters": starts[selected].tolist(),
        "selected_start_minus_nominal": (starts[selected] - reference).tolist(),
        "closest_absolute_start_minus_nominal": initial_delta.min(axis=0).tolist(),
        "start_components_equal_to_nominal_at_1e_10_absolute": int((initial_delta <= 1e-10).sum()),
        "branch_agreement_tolerances": AGREEMENT.tolist(),
        "local_fits_reaching_best_solution": (np.flatnonzero(agrees) + 1).tolist(),
        "local_fits_converged": int(succeeded.sum()),
        "fitted": fit.tolist(), "fitted_minus_nominal": difference.tolist(),
        "gap_error_nm": float(difference[0] * 1000),
        "combined_tilt_deg": combined_tilt(fit[1:3]),
        "combined_tilt_error_deg": combined_tilt(fit[1:3]) - combined_tilt(reference[1:3]),
        "rmse": record["finite_scan_8x"]["rmse"],
    }

    with np.load(directory / "gap_estimate.npz", allow_pickle=False) as data:
        gap, strength = data["gap_um"], data["amplitude"]
    with np.load(directory / "fit_arrays.npz", allow_pickle=False) as data:
        wave, observed, prediction = data["wavelength_nm"], data["observed"], data["full_fit"]
    fig, axs = plt.subplots(2, 2, figsize=(12, 7), constrained_layout=True)
    ax = axs[0, 0]
    ax.plot(gap, strength / strength.max(), color="#25618c")
    center = record["spectral_peak_um"]
    half_width = record["gap_start_half_width_um"]
    ax.axvspan(center - half_width, center + half_width, alpha=0.12, color="#d9841f",
               label="Initial gap range")
    ax.axvline(center, linestyle="--", color="#d9841f", label="Peak from five spectra")
    ax.set(title="Air-gap estimate from fringe frequency", xlabel="Air gap (µm)",
           ylabel="Normalized amplitude")
    ax.legend(frameon=False)
    ax = axs[0, 1]
    initial = [trial["initial_rms"] for trial in trials]
    final = np.array([trial["rms"] for trial in trials])
    index = np.arange(1, len(trials) + 1)
    ax.scatter(index, initial, marker="x", color="#7c8792", label="Before fitting")
    ax.scatter(index[~agrees], final[~agrees], s=13, color="#d9841f", label="Other outcomes")
    ax.scatter(index[agrees], final[agrees], s=26, color="#25618c", label="Same fit as selected")
    ax.set(title="Seven-parameter fits from 64 starting points", xlabel="Starting point",
           ylabel="Spectral-ratio RMS", yscale="log")
    ax.legend(frameon=False)
    ax = axs[1, 0]
    near = (wave >= 399) & (wave <= 401)
    for roi in (0, 2):
        ax.plot(wave[near], observed[roi, near], label=f"ROI {roi} simulated")
        ax.plot(wave[near], prediction[roi, near], color="#17232e", linestyle="--",
                label="Joint fit" if roi == 0 else None)
    ax.set(title="Full-band fit near 400 nm", xlabel="Wavelength (nm)", ylabel="Sample / PEC")
    ax.legend(frameon=False)
    ax = axs[1, 1]
    trajectory = [item["rmse"] * 1000 for item in record["finite_scan_8x"]["trajectory"]]
    ax.plot(range(len(trajectory)), trajectory, marker="o", color="#25618c")
    ax.set(title="Finite-scan refinement, 200–600 nm", xlabel="Accepted update count",
           ylabel="Spectral-ratio RMS × 1000", xticks=range(len(trajectory)))
    for ax in axs.flat:
        ax.grid(alpha=0.22)
    fig.savefig(figure_file, dpi=170)
    plt.close(fig)
    score_file.write_text(json.dumps(score, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(score, indent=2))


if __name__ == "__main__":
    main()
