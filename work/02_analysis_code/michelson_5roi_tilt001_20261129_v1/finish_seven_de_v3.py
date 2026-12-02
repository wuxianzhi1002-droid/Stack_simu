"""Verify the sealed differential-evolution fit, score it, and plot its results."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from fit_gap_v1 import CONFIG, hash_file, load
from finish_seven_v1 import tilt

AGREEMENT = np.array([0.001, 0.00001, 0.00001, 0.01, 0.01, 0.01, 0.01])


def plot(path, global_fit, local, selected, wave, observed, fitted):
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 7.2), constrained_layout=True)
    ax = axes[0, 0]
    history = global_fit["history"]
    ax.plot([row["generation"] for row in history],
            np.sqrt([row["mse"] for row in history]), color="#25618c")
    ax.set(title="Differential evolution", xlabel="Generation",
           ylabel="Best coarse spectral-ratio RMS")

    ax = axes[0, 1]
    ids = [row["candidate"] for row in local]
    ax.scatter(ids, [row["start_rms"] for row in local], marker="x", color="#717982",
               label="Before least squares")
    for source, label, color in (("de", "From differential evolution", "#25618c"),
                                 ("profile", "From cavity scan", "#b75923")):
        rows = [row for row in local if row["source"] == source]
        ax.scatter([row["candidate"] for row in rows], [row["rmse"] for row in rows],
                   color=color, marker="o", label=label)
    best = next(row for row in local if row["candidate"] == selected)
    ax.scatter([selected], [best["rmse"]], s=110, facecolors="none", edgecolors="#20252a",
               label="Selected for full-band fit")
    ax.set(title="Bounded least squares", xlabel="Candidate", xticks=ids,
           ylabel="Coarse spectral-ratio RMS", yscale="log")
    ax.legend(frameon=False, fontsize=8)

    ax = axes[1, 0]
    near = (wave >= 399) & (wave <= 401)
    for roi in (0, 2):
        ax.plot(wave[near], observed[roi, near], label=f"ROI {roi} simulated")
        ax.plot(wave[near], fitted[roi, near], color="#20252a", linestyle="--",
                label="Seven-parameter fit" if roi == 0 else None)
    ax.set(title="Full-band fit near 400 nm", xlabel="Wavelength (nm)", ylabel="Sample / PEC")
    ax.legend(frameon=False, fontsize=8)

    ax = axes[1, 1]
    bins = np.linspace(wave.min(), wave.max(), 241)
    index = np.clip(np.searchsorted(bins, wave, side="right") - 1, 0, len(bins) - 2)
    count = np.bincount(index, minlength=len(bins) - 1)
    centers = (bins[:-1] + bins[1:]) / 2
    for roi, residual in enumerate(fitted - observed):
        sum_squared = np.bincount(index, weights=residual**2, minlength=len(count))
        ax.semilogy(centers[count > 0], np.sqrt(sum_squared[count > 0] / count[count > 0]),
                    label=f"ROI {roi}")
    ax.set(title="Full-band fit residuals", xlabel="Wavelength (nm)",
           ylabel="Spectral-ratio RMS per bin")
    ax.legend(frameon=False, ncol=2, fontsize=8)
    for ax in axes.flat:
        ax.grid(alpha=0.22)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    out = parser.parse_args().directory
    if any((out / name).exists() for name in ("score.json", "fit.png")):
        raise FileExistsError("Scoring outputs already exist")
    fit_path = out / "fit.json"
    fit_hash = hash_file(fit_path)
    if fit_hash != (out / "fit.sha256").read_text(encoding="utf-8").split()[0]:
        raise ValueError("Sealed fit checksum mismatch")
    report = load(fit_path)
    for name, checksum in report["stage_artifact_sha256"].items():
        if hash_file(out / name) != checksum:
            raise ValueError(f"Artifact checksum mismatch: {name}")

    local = load(out / "local_candidates.json")
    global_fit = load(out / "global.json")
    best = next(row for row in local if row["candidate"] == report["selected_local_candidate"])
    reached = [row["candidate"] for row in local if row["success"] and
               np.all(abs(np.array(row["parameters"]) - best["parameters"]) <= AGREEMENT)]
    generated = load(CONFIG)["case"]
    truth = np.array([generated["gap_um"], generated["beta_x_deg"], generated["beta_y_deg"],
                      *generated["film_nm"]])
    with np.load(out / "initialization.npz", allow_pickle=False) as arrays:
        population = arrays["population"]
    starts = np.array([row["start"] for row in local])
    score = {
        "sealed_fit_sha256": fit_hash, "generation_config_sha256": hash_file(CONFIG),
        "column_names": report["parameters"], "generated": truth.tolist(),
        "initial_population_equal_components_at_1e_10_abs": int(np.sum(abs(population - truth) <= 1e-10)),
        "local_starts_equal_components_at_1e_10_abs": int(np.sum(abs(starts - truth) <= 1e-10)),
        "local_candidate_count": len(local), "local_success_count": sum(row["success"] for row in local),
        "local_candidates_reaching_selected_solution": reached,
        "agreement_tolerances": AGREEMENT.tolist(), "selected_local_candidate": best["candidate"],
        "selected_start": best["start"], "selected_local_source": best["source"],
        "best_local_rms_by_source": {source: min(row["rmse"] for row in local if row["source"] == source)
                                     for source in {row["source"] for row in local}},
        "global_initial_rms": float(np.sqrt(global_fit["history"][0]["mse"])),
        "global_final_rms": float(np.sqrt(global_fit["mse"])),
        "global_generations": global_fit["generations"], "global_success": global_fit["success"],
        "bands": {},
    }
    for label, record in report["finite_scan_8x"].items():
        params = np.array(record["parameters"])
        delta = params - truth
        score["bands"][label] = {
            "fitted": params.tolist(), "fitted_minus_generated": delta.tolist(),
            "gap_error_nm": float(1000 * delta[0]), "combined_tilt_deg": tilt(params[1:3]),
            "combined_tilt_error_deg": tilt(params[1:3]) - tilt(truth[1:3]), "rmse": record["rmse"],
        }

    with np.load(out / "fit_arrays.npz", allow_pickle=False) as arrays:
        plot(out / "fit.png", global_fit, local, best["candidate"], arrays["wavelength_nm"],
             arrays["observed"], arrays["full_fit"])
    (out / "score.json").write_text(json.dumps(score, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(score, indent=2))


if __name__ == "__main__":
    main()
