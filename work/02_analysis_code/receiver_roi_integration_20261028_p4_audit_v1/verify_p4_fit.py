"""Audit a collected P4 fit against its frozen P3 spectrum and receipt files."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

TASK = "TASK_RECEIVER_ROI_INTEGRATION_20261027_01"
VERSION = "receiver_roi_integration_20261028_p4_v5"
SEEDS = {2026102601, 2026102602}
CASES = {"A_D47", "B0", "A_Yp"}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def audit(package: Path, result: Path, p3_run: Path):
    case_id = result.parent.name
    seed_text = result.name.removeprefix("seed_")
    seed = int(seed_text)
    if case_id not in CASES or seed not in SEEDS:
        raise ValueError("unregistered P4 case/seed")
    summary_path = result / "summary.json"
    continuation_path = result / "continuation.json"
    qualification_path = result / "qualification.json"
    global_path = result / "global.json"
    candidates_path = result / "local_candidates.json"
    selection_path = result / "candidate_selection.json"
    joint_path = result / "joint_spectra.npz"
    required = [summary_path, continuation_path, qualification_path, global_path,
                candidates_path, selection_path, joint_path]
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"missing P4 outputs: {missing}")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    continuation = json.loads(continuation_path.read_text(encoding="utf-8"))
    qualification = json.loads(qualification_path.read_text(encoding="utf-8"))
    global_result = json.loads(global_path.read_text(encoding="utf-8"))
    local = json.loads(candidates_path.read_text(encoding="utf-8"))
    selection = json.loads(selection_path.read_text(encoding="utf-8"))
    for item in (summary, continuation, global_result):
        if item.get("task_id") != TASK or item.get("version") != VERSION:
            raise RuntimeError("P4 task/version identity mismatch")
    if qualification.get("task_id") != TASK or qualification.get("p4_version") != VERSION:
        raise RuntimeError("P4 qualification identity mismatch")
    if (summary.get("stage") != "P4_M0_complete" or summary.get("case_id") != case_id or
            summary.get("seed") != seed or continuation.get("status") != "complete" or
            continuation.get("case_id") != case_id or continuation.get("seed") != seed):
        raise RuntimeError("P4 terminal status/case/seed mismatch")
    if continuation.get("summary_sha256") != sha(summary_path):
        raise RuntimeError("P4 summary SHA mismatch")
    if continuation.get("joint_spectra_sha256") != sha(joint_path):
        raise RuntimeError("P4 joint spectra SHA mismatch")
    if qualification.get("passed") is not True or qualification.get("task_id") != TASK:
        raise RuntimeError("P4 CPU/GPU callback qualification not passed")
    if not summary.get("finite_arrays") or summary.get("observation_shape") != [5, 20001]:
        raise RuntimeError("P4 array finiteness or shape check failed")
    if int(summary.get("local_candidate_count", -1)) != 12 or len(local.get("completed", [])) != 12:
        raise RuntimeError("P4 did not retain all 12 local-fit results")
    if len(selection.get("selected", [])) != 12:
        raise RuntimeError("P4 candidate selection count mismatch")
    if int(summary.get("DE_generations", -1)) > 60:
        raise RuntimeError("P4 exceeded the frozen DE generation limit")
    if summary.get("input_hashes", {}).get("p4_package_manifest_sha256") != sha(package / "package_manifest.json"):
        raise RuntimeError("P4 package manifest binding mismatch")

    case_paths = json.loads((package / "p4_cases.json").read_text(encoding="utf-8"))["cases"][case_id]["local"]
    p3_obs = p3_run / case_paths["observation"]
    if sha(p3_obs) != summary["input_hashes"]["observation_sha256"]:
        raise RuntimeError("P4 selected P3 spectrum SHA mismatch")
    with np.load(p3_obs, allow_pickle=False) as source, np.load(joint_path, allow_pickle=False) as joint:
        required_keys = {"wavelength_nm", "observed", "predicted", "residual"}
        if not required_keys.issubset(joint.files):
            raise RuntimeError("P4 joint spectra keys missing")
        axis = joint["wavelength_nm"]
        observed = joint["observed"]
        predicted = joint["predicted"]
        residual = joint["residual"]
        expected_axis = np.linspace(200, 600, 20001, dtype=np.float64)
        if axis.dtype != np.float64 or not np.array_equal(axis, expected_axis):
            raise RuntimeError("P4 axis invalid")
        if not observed.shape == predicted.shape == residual.shape:
            raise RuntimeError("P4 joint arrays shape mismatch")
        if observed.shape != (5, 20001) or not all(np.isfinite(a).all() for a in (observed, predicted, residual)):
            raise RuntimeError("P4 joint arrays invalid/non-finite")
        if not np.array_equal(observed, source["spectra"]):
            raise RuntimeError("P4 joint observation differs from frozen P3 spectrum")
        residual_closure = float(np.max(np.abs(residual - (predicted - observed))))
        if residual_closure != 0.0:
            raise RuntimeError(f"P4 residual closure failed: {residual_closure}")

    best = summary["best"]
    fit_parameters = np.asarray(best["parameters"], dtype=np.float64)
    lower = np.array([95, -.05, -.05, 20, 1, 30, 30], dtype=np.float64)
    upper = np.array([105, .05, .05, 40, 20, 50, 50], dtype=np.float64)
    if fit_parameters.shape != (7,) or not np.isfinite(fit_parameters).all():
        raise RuntimeError("P4 fitted parameter vector invalid")
    boundary_tolerance = np.array([1e-5, 1e-8, 1e-8, 1e-4, 1e-4, 1e-4, 1e-4])
    boundary_hits = ((fit_parameters - lower) <= boundary_tolerance) | ((upper - fit_parameters) <= boundary_tolerance)
    report = {
        "task_id": TASK, "p4_version": VERSION, "case_id": case_id, "seed": seed,
        "status": "integrity_passed",
        "summary_sha256": sha(summary_path), "continuation_sha256": sha(continuation_path),
        "joint_spectra_sha256": sha(joint_path), "P3_observation_sha256": sha(p3_obs),
        "observed_shape": list(observed.shape), "axis_points": int(axis.size),
        "residual_exact_closure_max_abs": residual_closure,
        "qualification_passed": qualification["passed"],
        "local_fits_retained": len(local["completed"]),
        "DE_generations": int(summary["DE_generations"]),
        "DE_converged": bool(summary["DE_converged"]),
        "best_local_success": bool(best["success"]), "best_local_status": int(best["status"]),
        "best_local_message": best["message"], "best_MSE": float(best["RMSE"] ** 2),
        "best_RMSE": float(best["RMSE"]), "best_max_abs_residual": float(best["max_abs_residual"]),
        "fit_parameters": fit_parameters.tolist(),
        "boundary_hit_flags": boundary_hits.tolist(),
        "interpretation": "Integrity/finite-search result only; scoring and scientific interpretation are separate."}
    audit_path = result / "integrity_audit.json"
    audit_path.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--result", required=True, type=Path)
    parser.add_argument("--p3-run", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.package.resolve(), args.result.resolve(), args.p3_run.resolve()),
                     indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
