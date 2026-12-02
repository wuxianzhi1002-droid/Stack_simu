"""Read-only post-analysis for the collected OAP input uncertainty runs.

Reads only the v1 collected inverse outputs and the corresponding local frozen
configuration. Writes a compact JSON audit into the designated new result folder.
It does not call the optical forward model or alter any collected artifact.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[3]
RESULT = ROOT / "work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/collection_01"
CONFIG = ROOT / "work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v1/code/config.json"
OUT = ROOT / "work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/analysis_01"


def main() -> None:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    case = cfg["case"]
    names = ["gap_um", "beta_x_deg", "beta_y_deg", "hsq_nm", "pss_nm", "soc_nm", "tio2_nm"]
    truth = [case["gap_um"], case["beta_x_deg"], case["beta_y_deg"], *case["film_nm"]]
    result = {"truth_parameters": dict(zip(names, truth)), "cases": {}}
    fig, axes = plt.subplots(2, 2, figsize=(14, 8), sharex=True)
    for case_name in ("F0_GH5", "FQ_GH7"):
        case_out = {"seeds": {}}
        for seed in (2026102501, 2026102502):
            folder = RESULT / "inverse" / case_name / f"seed_{seed}"
            summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
            manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            fit = summary["best"]["parameters"]
            metrics = []
            with np.load(folder / "joint_spectra.npz") as data:
                residual = np.asarray(data["residual"], dtype=np.float64)
                wavelength = np.asarray(data["wavelength_nm"], dtype=np.float64)
                observed = np.asarray(data["observed"], dtype=np.float64)
                predicted = np.asarray(data["predicted"], dtype=np.float64)
                for i, row in enumerate(residual):
                    metrics.append({
                        "roi_index": i + 1,
                        "rmse": float(np.sqrt(np.mean(row * row))),
                        "max_abs": float(np.max(np.abs(row))),
                    })
            ax = axes[0 if seed == 2026102501 else 1, 0 if case_name == "F0_GH5" else 1]
            for i, row in enumerate(residual):
                ax.plot(wavelength, row, linewidth=0.6, label=f"ROI {i + 1}")
            ax.set_title(f"{case_name} / seed {seed}")
            ax.set_ylabel("Reflectance residual")
            ax.grid(alpha=0.2)
            if seed == 2026102501:
                ax.set_ylim(-0.001, 0.001)
            ax.legend(ncol=5, fontsize=7, loc="upper right")
            case_out["seeds"][str(seed)] = {
                "observation_sha256": manifest.get("observation_sha256"),
                "global_generations": json.loads((folder / "global.json").read_text(encoding="utf-8")).get("generations"),
                "global_optimizer_success": json.loads((folder / "global.json").read_text(encoding="utf-8")).get("success"),
                "best_parameters": dict(zip(names, map(float, fit))),
                "parameter_delta_from_generator": dict(zip(names, map(float, np.asarray(fit) - np.asarray(truth)))),
                "parameter_relative_error_percent": dict(zip(names, map(float, 100 * (np.asarray(fit) - np.asarray(truth)) / np.where(np.asarray(truth) != 0, np.asarray(truth), np.nan)))),
                "best_rmse": float(summary["best"]["RMSE"]),
                "best_max_abs": float(summary["best"]["max_abs"]),
                "residual_by_roi": metrics,
                "spectrum_shape": list(residual.shape),
                "all_spectral_arrays_finite": bool(np.isfinite(residual).all() and np.isfinite(observed).all() and np.isfinite(predicted).all() and np.isfinite(wavelength).all()),
                "wavelength_nm": [float(wavelength[0]), float(wavelength[-1])],
                "local_candidate_count": len(json.loads((folder / "local_candidates.json").read_text(encoding="utf-8"))),
                "elapsed_seconds": float(summary["total_seconds"]),
                "qualification": json.loads((folder / "qualification.json").read_text(encoding="utf-8"))["passed"],
            }
        result["cases"][case_name] = case_out
    for seed in (2026102501, 2026102502):
        a = np.asarray(list(result["cases"]["F0_GH5"]["seeds"][str(seed)]["best_parameters"].values()), dtype=float)
        b = np.asarray(list(result["cases"]["FQ_GH7"]["seeds"][str(seed)]["best_parameters"].values()), dtype=float)
        result.setdefault("same_seed_FQ_minus_F0", {})[str(seed)] = dict(zip(names, map(float, b - a)))
    axes[1, 0].set_xlabel("Wavelength (nm)")
    axes[1, 1].set_xlabel("Wavelength (nm)")
    fig.suptitle("M0 residual spectra by ROI (row-wise scale; seed 1 uses ±0.001)")
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inverse_audit.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    fig.savefig(OUT / "inverse_residuals.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
