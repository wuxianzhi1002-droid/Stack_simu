"""Post-fit truth scoring and legacy-baseline comparison for P4 v5.

Run only after all six P4 fits have complete continuations and passed the
local integrity audit. This script never changes or reruns a fit.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
P4 = ROOT / "work/04_results_and_datasets/receiver_roi_integration_20261028_p4_v5"
P3 = ROOT / "work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01"
TRUTH_CONFIG = ROOT / "work/02_analysis_code/receiver_roi_integration_20261028_accel_v4/receiver_config.json"
ORDER = ["L_um", "beta_x_deg", "beta_y_deg", "hsq_nm", "pss_nm", "soc_nm", "tio2_nm"]
UNITS = ["um", "deg", "deg", "nm", "nm", "nm", "nm"]
ROIS = ["center", "x_minus", "x_plus", "y_minus", "y_plus"]
CASES = ["A_D47", "B0", "A_Yp"]
SEEDS = [2026102601, 2026102602]
LEGACY = ROOT / "work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    truth_cfg = load_json(TRUTH_CONFIG)
    sample = truth_cfg["sample"]
    truth = np.asarray([
        sample["L_um"], sample["beta_x_deg"], sample["beta_y_deg"],
        *sample["film_nm"],
    ], dtype=np.float64)
    if truth.shape != (7,) or len(sample["film_nm"]) != 4:
        raise RuntimeError("generation truth configuration has unexpected shape")

    fit_rows = []
    for case in CASES:
        for seed in SEEDS:
            fit_dir = P4 / "cases" / case / f"seed_{seed}"
            audit = load_json(fit_dir / "integrity_audit.json")
            summary_path = fit_dir / "summary.json"
            continuation = load_json(fit_dir / "continuation.json")
            local = load_json(fit_dir / "local_candidates.json")
            if audit.get("status") != "integrity_passed":
                raise RuntimeError(f"integrity audit not passed: {case} {seed}")
            summary = load_json(summary_path)
            if (summary.get("task_id") != "TASK_RECEIVER_ROI_INTEGRATION_20261027_01"
                    or summary.get("version") != "receiver_roi_integration_20261028_p4_v5"
                    or summary.get("case_id") != case or summary.get("seed") != seed
                    or continuation.get("status") != "complete"
                    or continuation.get("completed_local_fits") != 12):
                raise RuntimeError(f"fit identity/completion mismatch: {case} {seed}")
            if audit.get("summary_sha256") != sha(summary_path):
                raise RuntimeError(f"summary hash differs from sealed audit: {case} {seed}")
            fitted = np.asarray(summary["best"]["parameters"], dtype=np.float64)
            if fitted.shape != truth.shape or not np.isfinite(fitted).all():
                raise RuntimeError(f"invalid fitted parameter vector: {case} {seed}")
            err = fitted - truth
            rel = np.divide(err, truth, out=np.full_like(err, np.nan), where=truth != 0) * 100.0
            completed = local["completed"]
            with np.load(fit_dir / "joint_spectra.npz", allow_pickle=False) as z:
                axis = z["wavelength_nm"]
                observed = z["observed"]
                predicted = z["predicted"]
                residual = z["residual"]
            if (axis.shape != (20001,) or observed.shape != (5, 20001)
                    or predicted.shape != observed.shape or residual.shape != observed.shape
                    or not np.array_equal(predicted - observed, residual)
                    or not np.isfinite(residual).all()):
                raise RuntimeError(f"joint spectrum array/closure failure: {case} {seed}")
            per_roi = []
            for i, roi in enumerate(ROIS):
                rr = residual[i]
                per_roi.append({
                    "roi": roi,
                    "RMSE": float(np.sqrt(np.mean(rr * rr))),
                    "MAE": float(np.mean(np.abs(rr))),
                    "max_abs_residual": float(np.max(np.abs(rr))),
                })
            fit_rows.append({
                "case_id": case,
                "seed": seed,
                "fit_parameters": fitted.tolist(),
                "truth_parameters": truth.tolist(),
                "parameter_errors": err.tolist(),
                "parameter_relative_error_percent": rel.tolist(),
                "best_RMSE": float(summary["best"]["RMSE"]),
                "best_max_abs_residual": float(summary["best"]["max_abs_residual"]),
                "per_roi_residuals": per_roi,
                "DE_converged": bool(summary["DE_converged"]),
                "DE_generations": int(summary["DE_generations"]),
                "DE_stop_reason": summary["DE_stop_reason"],
                "local_fit_count": len(completed),
                "local_success_count": sum(bool(x["success"]) for x in completed),
                "local_nonsuccess_count": sum(not bool(x["success"]) for x in completed),
                "best_local_success": bool(summary["best"]["success"]),
                "boundary_hit_flags": audit["boundary_hit_flags"],
                "fit_summary_sha256": sha(summary_path),
                "fit_integrity_audit_sha256": sha(fit_dir / "integrity_audit.json"),
                "joint_spectra_sha256": sha(fit_dir / "joint_spectra.npz"),
                "p3_observation_sha256": summary["input_hashes"]["observation_sha256"],
                "integrity_status": audit["status"],
            })

    # The old M0 fit is a comparison point for the original ideal-receiver
    # observation, not a start and not the same observation as each P3 case.
    legacy_run = load_json(LEGACY / "run_manifest.json")
    if legacy_run.get("task_id") != "TASK_OAP_TILT_DE60_20261026_01":
        raise RuntimeError("legacy baseline task identity mismatch")
    baseline_by_seed = {}
    for seed in SEEDS:
        p = LEGACY / "output" / "inverse" / f"seed_{seed}" / "summary.json"
        s = load_json(p)
        if s.get("stage") != "completed" or s.get("seed") != seed:
            raise RuntimeError(f"legacy baseline incomplete: {seed}")
        baseline_by_seed[seed] = {
            "parameters": s["best"]["parameters"],
            "RMSE": s["best"]["RMSE"],
            "DE_converged": s["DE_success"],
            "DE_generations": s["DE_generations"],
            "summary_sha256": sha(p),
        }

    for row in fit_rows:
        baseline = np.asarray(baseline_by_seed[row["seed"]]["parameters"], dtype=np.float64)
        row["legacy_baseline"] = baseline_by_seed[row["seed"]]
        row["new_minus_legacy_parameters"] = (np.asarray(row["fit_parameters"]) - baseline).tolist()

    by_case_seed = {(r["case_id"], r["seed"]): r for r in fit_rows}
    seed_diffs = {}
    for case in CASES:
        p1 = np.asarray(by_case_seed[(case, SEEDS[0])]["fit_parameters"])
        p2 = np.asarray(by_case_seed[(case, SEEDS[1])]["fit_parameters"])
        seed_diffs[case] = (p2 - p1).tolist()

    out = P4 / "postfit_score.json"
    payload = {
        "task_id": "TASK_RECEIVER_ROI_INTEGRATION_20261027_01",
        "p4_version": "receiver_roi_integration_20261028_p4_v5",
        "status": "scored_after_all_six_fit_integrity_audits_passed",
        "parameter_order": ORDER,
        "parameter_units": UNITS,
        "truth": truth.tolist(),
        "truth_source": str(TRUTH_CONFIG.relative_to(ROOT)).replace("\\", "/"),
        "truth_source_sha256": sha(TRUTH_CONFIG),
        "parameters_definition_source": "work/02_analysis_code/receiver_roi_integration_20261028_p4_v5/code/inverse_backend_v2.py",
        "parameters_definition_source_sha256": sha(ROOT / "work/02_analysis_code/receiver_roi_integration_20261028_p4_v5/code/inverse_backend_v2.py"),
        "legacy_baseline_source": str((LEGACY / "run_manifest.json").relative_to(ROOT)).replace("\\", "/"),
        "legacy_baseline_scope": "Original ideal-receiver observation; comparison is descriptive and is not a matched-observation delta.",
        "legacy_baseline_sha256": sha(LEGACY / "run_manifest.json"),
        "legacy_baseline_by_seed": baseline_by_seed,
        "per_fit": fit_rows,
        "seed2_minus_seed1_parameters_by_case": seed_diffs,
        "limits": [
            "Noiseless conditional M0 simulation; parameter truth scoring is not experimental accuracy.",
            "All six DE searches reached generation limit 60 without meeting SciPy convergence.",
            "Each best local least_squares candidate succeeded, but finite DE search is not a global uniqueness certificate.",
            "Legacy delta compares against the distinct original ideal-receiver observation, not a same-spectrum paired baseline.",
            "M_R was not implemented: available P2 record contains only three-anchor selection summaries, not full-band independent spatial calibration arrays.",
        ],
    }
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    with (P4 / "postfit_score.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["case_id", "seed", *ORDER,
            *[f"error_{name}" for name in ORDER], "best_RMSE", "best_max_abs_residual",
            "DE_converged", "DE_generations", "local_success_count", "local_nonsuccess_count"])
        writer.writeheader()
        for row in fit_rows:
            record = {"case_id": row["case_id"], "seed": row["seed"],
                      "best_RMSE": row["best_RMSE"],
                      "best_max_abs_residual": row["best_max_abs_residual"],
                      "DE_converged": row["DE_converged"],
                      "DE_generations": row["DE_generations"],
                      "local_success_count": row["local_success_count"],
                      "local_nonsuccess_count": row["local_nonsuccess_count"]}
            record.update(dict(zip(ORDER, row["fit_parameters"])))
            record.update({f"error_{k}": v for k, v in zip(ORDER, row["parameter_errors"])})
            writer.writerow(record)
    print(json.dumps({"status": payload["status"], "output_json": str(out),
                      "output_csv": str(P4 / "postfit_score.csv"),
                      "fit_count": len(fit_rows),
                      "all_local_best_success": all(r["best_local_success"] for r in fit_rows),
                      "all_DE_converged": all(r["DE_converged"] for r in fit_rows)},
                     indent=2))


if __name__ == "__main__":
    main()
