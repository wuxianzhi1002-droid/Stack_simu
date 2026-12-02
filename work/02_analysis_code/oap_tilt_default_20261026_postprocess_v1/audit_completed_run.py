#!/usr/bin/env python3
"""Read-only audit of the completed OAP default-tilt run; writes only audit summaries."""
from __future__ import annotations
import argparse, csv, hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np

TASK = "TASK_OAP_TILT_DEFAULT_20261026_01"
SEEDS = (2026102601, 2026102602)
REMOTE_ROOT = "/mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2/runs/run_20261026_01"
SSH_CONFIG = r"C:\Users\wuxianzhi\paratera_config"
SSH_ALIAS = "GPU-cloud4090"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def file_map(root: Path, subdirs=("output", "block_01")) -> dict[str, str]:
    result = {}
    for sub in subdirs:
        folder = root / sub
        if not folder.is_dir():
            raise FileNotFoundError(folder)
        for path in folder.rglob("*"):
            if path.is_file():
                result[path.relative_to(root).as_posix()] = sha256(path)
    return result


def get_remote_hashes(connect_timeout: int) -> dict[str, str]:
    remote_cmd = (
        f"cd {REMOTE_ROOT} && find output block_01 -type f -print0 "
        "| sort -z | xargs -0 sha256sum"
    )
    proc = subprocess.run(
        ["ssh", "-F", SSH_CONFIG, "-o", f"ConnectTimeout={connect_timeout}", SSH_ALIAS, remote_cmd],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=connect_timeout + 20,
    )
    if proc.returncode:
        raise RuntimeError(f"remote SHA query failed ({proc.returncode}): {proc.stderr[-1000:]}")
    hashes = {}
    for line in proc.stdout.splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            hashes[name.lstrip("*")] = digest
    return hashes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-remote", action="store_true", help="read-only SHA comparison against the original cloud run")
    parser.add_argument("--connect-timeout", type=int, default=15)
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[3]
    code_v2 = repo / "work/02_analysis_code/oap_tilt_default_20261026_v2"
    run = repo / "work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01"
    collected = run / "cloud_run_20261026_01"
    out = collected / "output"
    block = collected / "block_01"
    report_dir = None
    for audit_index in range(1, 1000):
        candidate_dir = run / f"analysis_{audit_index:02d}"
        try:
            candidate_dir.mkdir(parents=True, exist_ok=False)
            report_dir = candidate_dir
            break
        except FileExistsError:
            continue
    if report_dir is None:
        raise RuntimeError("no unused analysis_NN output directory")

    continuation = load_json(out / "continuation.json")
    engineering = load_json(out / "engineering_status.json")
    fullband_report = load_json(out / "fullband_job_run_20261026_01/fullband_report.json")
    qualification = load_json(out / "qualification.json")
    task_manifest = load_json(out / "task_input_manifest.json")
    config = load_json(code_v2 / "code/config.json")
    truth = np.array([
        config["case"]["gap_um"], config["case"]["beta_x_deg"], config["case"]["beta_y_deg"],
        *config["case"]["film_nm"],
    ], dtype=np.float64)

    package_manifest = load_json(code_v2 / "package_manifest.json")
    package_sha_check = (block / "package_sha_check.txt").read_text(encoding="utf-8", errors="replace")
    package_check_lines = [x for x in package_sha_check.splitlines() if x.strip()]
    local_hashes = file_map(collected)
    remote_hashes = get_remote_hashes(args.connect_timeout) if args.verify_remote else None
    hash_comparison = None
    if remote_hashes is not None:
        missing = sorted(set(remote_hashes) - set(local_hashes))
        extra = sorted(set(local_hashes) - set(remote_hashes))
        mismatch = sorted(k for k in set(remote_hashes) & set(local_hashes) if remote_hashes[k] != local_hashes[k])
        hash_comparison = {
            "remote_file_count": len(remote_hashes), "local_file_count": len(local_hashes),
            "missing_local": missing, "extra_local": extra, "mismatch": mismatch,
            "all_sha256_match": not missing and not extra and not mismatch and bool(remote_hashes),
        }

    exit_code = int((block / "launcher.exit_code").read_text(encoding="utf-8").strip())
    with np.load(out / "fullband_job_run_20261026_01/fullband_GH5.npz", allow_pickle=False) as z:
        wavelengths = z["wavelength_nm"].copy()
        roi_spectra = z["roi_spectra"].copy()
        all_fullband_finite = all(bool(np.isfinite(z[k]).all()) for k in z.files if np.issubdtype(z[k].dtype, np.number))
    with np.load(out / "observations_GH5.npz", allow_pickle=False) as z:
        obs_wavelengths = z["wavelength_nm"].copy()
        observed = z["spectra"].copy()
    spectrum_identity = {
        "same_wavelength_array": bool(np.array_equal(wavelengths, obs_wavelengths)),
        "observation_exactly_matches_generated_roi_spectra": bool(np.array_equal(roi_spectra, observed)),
        "shape": list(roi_spectra.shape), "wavelength_min_nm": float(wavelengths.min()),
        "wavelength_max_nm": float(wavelengths.max()), "finite_all_numeric_fullband_arrays": all_fullband_finite,
    }

    seed_results = []
    roi_rows = []
    for seed in SEEDS:
        seed_dir = out / f"inverse/seed_{seed}"
        summary = load_json(seed_dir / "summary.json")
        with np.load(seed_dir / "joint_spectra.npz", allow_pickle=False) as z:
            wl = z["wavelength_nm"]
            obs = z["observed"]
            pred = z["predicted"]
            residual = z["residual"]
            finite = all(bool(np.isfinite(z[k]).all()) for k in z.files if np.issubdtype(z[k].dtype, np.number))
            closure = float(np.max(np.abs((pred - obs) - residual)))
            for i in range(residual.shape[0]):
                roi_rows.append({
                    "seed": seed, "roi_index": i,
                    "rmse": float(np.sqrt(np.mean(residual[i] ** 2))),
                    "max_abs_residual": float(np.max(np.abs(residual[i]))),
                })
            recomputed_rmse = float(np.sqrt(np.mean(residual ** 2)))
            max_abs = float(np.max(np.abs(residual)))
        best = summary["best"]
        recovered = np.asarray(best["parameters"], dtype=np.float64)
        seed_results.append({
            "seed": seed, "stage": summary.get("stage"), "variant": summary.get("variant"),
            "DE_success": summary.get("DE_success"), "DE_message": summary.get("DE_message"),
            "DE_generations": summary.get("DE_generations"),
            "best_local_success": best.get("success"), "local_message": best.get("message"),
            "candidate_count": summary.get("local_candidate_count"),
            "best_parameters": recovered.tolist(), "truth_parameters": truth.tolist(),
            "signed_parameter_error": (recovered - truth).tolist(),
            "RMSE_summary": float(best["RMSE"]), "RMSE_recomputed": recomputed_rmse,
            "max_abs_residual_summary": float(best["max_abs_residual"]),
            "max_abs_residual_recomputed": max_abs, "residual_sign": "predicted - observed",
            "residual_closure_max_abs": closure, "arrays_finite": finite,
            "total_seconds": float(summary["total_seconds"]),
            "DE_seconds": float(summary["DE_seconds"]),
            "profile_seconds": float(summary["profile_seconds"]),
            "local_fit_seconds": float(summary["local_fit_seconds"]),
            "forward_candidates_total": summary.get("forward_candidates_total"),
        })
    seed_delta = (np.asarray(seed_results[0]["best_parameters"]) - np.asarray(seed_results[1]["best_parameters"])).tolist()

    roi_csv = report_dir / "roi_residual_metrics.csv"
    with roi_csv.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["seed", "roi_index", "rmse", "max_abs_residual"])
        writer.writeheader(); writer.writerows(roi_rows)

    summary = {
        "task_id": TASK, "audit_kind": "read-only postprocessing of completed outputs; no optical model or optimizer run",
        "code_version": "oap_tilt_default_20261026_v2", "audit_code_version": "oap_tilt_default_20261026_postprocess_v1",
        "local_result_root": str(run.relative_to(repo)).replace('\\', '/'),
        "remote_run_root": REMOTE_ROOT, "remote_command_used": "bash launch_remote.sh run_20261026_01 01",
        "launcher_started": (block / "launcher.started").read_text(encoding="utf-8").strip(),
        "launcher_finished": (block / "launcher.finished").read_text(encoding="utf-8").strip(),
        "launcher_exit_code": exit_code, "continuation": continuation,
        "package_manifest_sha256": sha256(code_v2 / "package_manifest.json"),
        "package_sha_file_sha256": sha256(code_v2 / "package.sha256"),
        "forward_code_fingerprint": sha256(code_v2 / "frozen_forward_manifest/code.sha256"),
        "package_sha_check_lines": len(package_check_lines),
        "package_sha_check_all_ok": bool(package_check_lines) and all(line.rstrip().endswith("OK") for line in package_check_lines),
        "package_manifest_file_count": len(package_manifest.get("files", [])),
        "collected_file_count": len(local_hashes),
        "collected_file_bytes": sum(p.stat().st_size for p in collected.rglob("*") if p.is_file()),
        "remote_transfer_hash_comparison": hash_comparison,
        "task_input_manifest": task_manifest,
        "fullband": {
            **spectrum_identity,
            "fullband_sha256_expected": task_manifest.get("fullband_sha256"),
            "fullband_sha256_local": sha256(out / "fullband_job_run_20261026_01/fullband_GH5.npz"),
            "fullband_report": fullband_report,
        },
        "engineering_status": engineering,
        "400nm_implementation_qualification": qualification,
        "seeds": seed_results, "seed_parameter_delta_signed": seed_delta,
        "roi_metrics_csv": str(roi_csv.relative_to(repo)).replace('\\', '/'),
        "validity_boundary": "Synthetic noiseless engineering case and finite M0 search only; failed fullband holdout gate, failed original-field sampling/window gates, finite-source convergence not run, actual apparatus not qualified, DE not converged globally.",
    }
    summary_path = report_dir / "verification_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    core_checks = [
        exit_code == 0, continuation.get("status") == "completed", spectrum_identity["same_wavelength_array"],
        spectrum_identity["observation_exactly_matches_generated_roi_spectra"], spectrum_identity["finite_all_numeric_fullband_arrays"],
        all(s["arrays_finite"] and s["residual_closure_max_abs"] == 0.0 for s in seed_results),
        all(abs(s["RMSE_summary"] - s["RMSE_recomputed"]) < 1e-12 for s in seed_results),
    ]
    print(json.dumps({"core_integrity_pass": all(core_checks), "summary_path": str(summary_path), "remote_transfer_hash_comparison": hash_comparison, "fullband_gate_pass": fullband_report["spectral_checks"]["5"]["spectral_pass"], "seed_DE_success": [s["DE_success"] for s in seed_results]}, ensure_ascii=False, indent=2))
    return 0 if all(core_checks) and (hash_comparison is None or hash_comparison["all_sha256_match"]) else 2

if __name__ == "__main__":
    raise SystemExit(main())
