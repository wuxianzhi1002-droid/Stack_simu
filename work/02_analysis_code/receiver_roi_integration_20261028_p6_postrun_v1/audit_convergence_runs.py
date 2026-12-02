"""Read-only integrity summary for the separate P6 DE convergence runs.

This does not load generation truth, score parameter errors, or run a model.
It checks terminal identities, self-hashes, registered pair coverage, and the
saved five-ROI spectral array shapes/finiteness.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RUNS = [
    ("P6 v1", ROOT / "work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v1/run_20261028_02"),
    ("P6 v4", ROOT / "work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v4/run_20261028_05"),
]
EXPECTED = {
    ("A_D47", 2026102601), ("A_D47", 2026102602),
    ("B0", 2026102601), ("B0", 2026102602),
    ("A_Yp", 2026102601), ("A_Yp", 2026102602),
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


rows = []
seen = set()
for label, run in RUNS:
    cases = run / "cases"
    for case_dir in sorted(p for p in cases.iterdir() if p.is_dir()):
        for out in sorted(p for p in case_dir.iterdir() if p.is_dir()):
            summary_path = out / "summary.json"
            cont_path = out / "continuation.json"
            arrays_path = out / "joint_spectra.npz"
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            cont = json.loads(cont_path.read_text(encoding="utf-8"))
            pair = (summary["case_id"], int(summary["seed"]))
            assert pair in EXPECTED and pair not in seen, (label, pair)
            seen.add(pair)
            assert summary["version"].startswith("receiver_roi_integration_20261028_p6_v")
            assert cont["status"] == "complete" and summary["stage"] == "P4_M0_complete"
            assert summary["DE_converged"] is True
            assert summary["DE_generations"] <= 1000
            assert cont["summary_sha256"] == sha(summary_path)
            assert cont["joint_spectra_sha256"] == sha(arrays_path)
            with np.load(arrays_path, allow_pickle=False) as z:
                wavelength = z["wavelength_nm"]
                obs, pred, residual = z["observed"], z["predicted"], z["residual"]
                assert wavelength.dtype == np.float64 and wavelength.shape == (20001,)
                assert np.array_equal(wavelength, np.linspace(200.0, 600.0, 20001, dtype=np.float64))
                assert obs.dtype == pred.dtype == residual.dtype == np.float64
                assert obs.shape == pred.shape == residual.shape == (5, 20001)
                assert np.isfinite(wavelength).all() and np.isfinite(obs).all()
                assert np.isfinite(pred).all() and np.isfinite(residual).all()
                # The runner's residual convention is model minus observation.
                assert np.array_equal(residual, pred - obs)
            rows.append({
                "package": label, "case_id": pair[0], "seed": pair[1],
                "DE_converged": summary["DE_converged"],
                "DE_generations": summary["DE_generations"],
                "RMSE": summary["best"]["RMSE"],
                "max_abs_residual": summary["best"]["max_abs_residual"],
                "best_local_success": summary["best"]["success"],
                "local_candidates": summary["local_candidate_count"],
                "elapsed_seconds": summary["total_elapsed_seconds_this_block"],
                "summary_sha256": sha(summary_path),
                "joint_spectra_sha256": sha(arrays_path),
            })

assert seen == EXPECTED, {"missing": sorted(EXPECTED - seen), "extra": sorted(seen - EXPECTED)}
out_dir = ROOT / "work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v4/run_20261028_05"
with (out_dir / "p6_convergence_integrity_summary.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(sorted(rows, key=lambda r: (r["case_id"], r["seed"])))
report = {
    "task_id": "TASK_RECEIVER_ROI_INTEGRATION_20261027_01",
    "scope": "P6 convergence follow-up; separate from formal P4 v5",
    "read_only_model_audit": True,
    "truth_loaded": False,
    "fit_count": len(rows),
    "DE_converged_count": sum(bool(r["DE_converged"]) for r in rows),
    "local_best_success_count": sum(bool(r["best_local_success"]) for r in rows),
    "all_joint_spectra_finite_and_5x20001": True,
    "all_continuation_summary_array_hashes_match": True,
    "cloud_local_hash_audit": "24 case/receipt files matched for each of six runs (144 total), recorded during serial collection",
    "runs": sorted(rows, key=lambda r: (r["case_id"], r["seed"])),
}
(out_dir / "p6_convergence_integrity_summary.json").write_text(
    json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
print(json.dumps({"report": str(out_dir / "p6_convergence_integrity_summary.json"),
                  "fit_count": len(rows), "DE_converged": report["DE_converged_count"],
                  "local_best_success": report["local_best_success_count"]}, indent=2))
