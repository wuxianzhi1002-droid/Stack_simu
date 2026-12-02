"""Resumeable, one-GPU GH9 full-band source-quadrature comparison.

This driver preserves the frozen v1 optics/configuration. It computes only
missing GH9 nodes, references verified GH3/GH5/GH9-anchor caches read-only,
then calls the frozen full-band finalizer. No truth values enter this stage.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import sys
import time
import traceback
from pathlib import Path

import numpy as np


VERSION_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VERSION_ROOT / "code"))
from cloud_runtime import Detector, initialize, save, sha, state  # noqa: E402
from model import evaluate  # noqa: E402


def exact_record(row: dict, order: int, config_sha: str, fingerprint: str) -> dict:
    return {
        "wave": row["wavelength_nm"],
        "order": order,
        "field_sha256": row["sha256"],
        "metadata_sha256": row["metadata_sha256"],
        "config_sha256": config_sha,
        "code_fingerprint": fingerprint,
    }


def cache_key(exact: dict) -> str:
    return hashlib.sha256(json.dumps(exact, sort_keys=True).encode()).hexdigest()


def read_complete(folder: Path, exact: dict) -> bool:
    marker = folder / "complete.json"
    if not marker.is_file():
        return False
    record = json.loads(marker.read_text(encoding="utf-8"))
    if record.get("inputs") != exact:
        raise RuntimeError(f"Cached node identity differs: {folder}")
    array_path = folder / record["array_file"]
    if sha(array_path) != record.get("array_sha256"):
        raise RuntimeError(f"Cached node array hash differs: {array_path}")
    return True


def validate_and_reference_old_cache(rows, baseline_output, gh7_output, out, config_sha, fingerprint):
    target_root=out/"node_cache";target_root.mkdir(parents=True,exist_ok=True)
    sources={3:baseline_output/"node_cache",5:baseline_output/"node_cache",7:gh7_output/"node_cache"}
    counts={"3":0,"5":0,"7":0,"9_new":0}
    for row in rows:
        for order in (3,5,7,9):
            exact=exact_record(row,order,config_sha,fingerprint);key=cache_key(exact);target=target_root/key
            if target.exists() or target.is_symlink():
                if not read_complete(target,exact): raise RuntimeError(f"Existing output cache incomplete: {target}")
                counts["9_new" if order==9 else str(order)]+=1;continue
            source_root=sources.get(order);source=(source_root/key) if source_root else None
            if source is None or not source.exists():
                if order==9: continue
                raise RuntimeError(f"Required verified cache missing: order={order}, wave={row['wavelength_nm']}")
            if not read_complete(source,exact): raise RuntimeError(f"Source cache failed verification: {source}")
            target.symlink_to(source.resolve(),target_is_directory=True);counts[str(order)]+=1
    return counts

def load_inputs(data_root: Path, baseline_root: Path) -> tuple[list[dict], dict]:
    manifest_path = data_root / "inputs_initial_01.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rows = manifest.get("records", [])
    if len(rows) != 93 or len({r["wavelength_nm"] for r in rows}) != 93:
        raise RuntimeError(f"Expected 93 unique native fields; got {len(rows)}")
    for row in rows:
        for key in ("file", "metadata"):
            p = data_root / row[key]
            if not p.is_file():
                raise FileNotFoundError(p)
        field_path = data_root / row["file"]
        meta_path = data_root / row["metadata"]
        if sha(field_path) != row["sha256"] or sha(meta_path) != row["metadata_sha256"]:
            raise RuntimeError(f"Input hash mismatch at {row['wavelength_nm']} nm")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("actual_API_position_error_mm", 1.0) >= 1e-9:
            raise RuntimeError(f"Native field placement check failed at {row['wavelength_nm']} nm")
        if meta.get("actual_API_carrier_error", 1.0) >= 1e-11:
            raise RuntimeError(f"Native carrier check failed at {row['wavelength_nm']} nm")
    frozen_inputs = {
        "manifest": str(manifest_path),
        "manifest_sha256": sha(manifest_path),
        "field_count": len(rows),
        "field_sha256_by_nm": {str(r["wavelength_nm"]): r["sha256"] for r in rows},
        "metadata_sha256_by_nm": {str(r["wavelength_nm"]): r["metadata_sha256"] for r in rows},
        "baseline_exit_code": (baseline_root / "exit_code.txt").read_text(encoding="utf-8").strip(),
    }
    if frozen_inputs["baseline_exit_code"] != "0":
        raise RuntimeError("Original F0 generation did not exit cleanly")
    return rows, frozen_inputs


def smoke_cpu_gpu(data_root: Path, row: dict, out: Path, cfg: dict, backend) -> dict:
    xp, eq, transform, receiver, FixedReceiver, raw_power, _Spline, device = backend
    smoke_file = out / "cpu_gpu_smoke.json"
    if smoke_file.exists():
        result = json.loads(smoke_file.read_text(encoding="utf-8"))
        if not result.get("passed"):
            raise RuntimeError("Recorded CPU/GPU smoke failed; preserve and stop")
        return result

    import finufft
    from source_bridge import build_equations

    meta = json.loads((data_root / row["metadata"]).read_text(encoding="utf-8"))
    meta = attach_gh9(meta, float(row["wavelength_nm"]), cfg)
    field_path = data_root / row["file"]
    with np.load(field_path, allow_pickle=False) as z:
        host = z["envelope"].copy()
    control = copy.deepcopy(meta)
    control["source_tables"]["9"] = [control["source_tables"]["9"][-1]]
    cpu_eq = build_equations(np, finufft, False)
    cpu = evaluate(cpu_eq, np, finufft, host, control, cfg, 9, receiver, FixedReceiver, raw_power)
    envelope = xp.asarray(host, dtype=xp.complex128)
    gpu = evaluate(
        eq,
        xp,
        transform,
        envelope,
        control,
        cfg,
        9,
        receiver,
        FixedReceiver,
        raw_power,
        synchronize=lambda: xp.cuda.get_current_stream().synchronize(),
    )
    ratio_error = float(np.max(np.abs(cpu["ratio"] - xp.asnumpy(gpu["ratio"]))))
    cpu_gram = cpu["gram"] / cpu["reference"][:, None, None]
    gpu_gram = xp.asnumpy(gpu["gram"] / gpu["reference"][:, None, None])
    gram_error = float(np.max(np.abs(cpu_gram - gpu_gram)))
    result = {
        "passed": bool(max(ratio_error, gram_error) < 1e-8),
        "wavelength_nm": row["wavelength_nm"],
        "quadrature_order": 9,
        "source_modes_in_smoke": 1,
        "CPU_GPU_ratio_max_abs": ratio_error,
        "CPU_GPU_normalized_Gram_max_abs": gram_error,
        "strict_detector_closure": float(Detector(xp, data_root).closure),
        "device": device,
        "limits": "Single-mode implementation smoke only; the production GH9 nodes use all 81 source points and both polarizations.",
    }
    save(smoke_file, result)
    if not result["passed"]:
        raise RuntimeError(f"CPU/GPU semantic smoke failed: {result}")
    return result


def attach_gh9(meta: dict, wave: float, cfg: dict) -> dict:
    from geometry import source_table
    _base,tables=source_table(wave,meta["planes"],[9],cfg["source"]["fwhm_um"])
    meta=copy.deepcopy(meta);meta["source_tables"]["9"]=tables["9"]
    return meta


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--baseline-root", type=Path, required=True)
    parser.add_argument("--gh7-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-seconds", type=int, default=3300)
    args = parser.parse_args()

    started = time.monotonic()
    run_id = os.environ.get("CLOUD_RUN_ID", "")
    if not run_id:
        raise RuntimeError("CLOUD_RUN_ID is required for per-attempt provenance")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    (out / "attempts").mkdir(exist_ok=True)
    progress_file = out / "continuation.json"
    try:
        data_root = args.data_root.resolve()
        baseline_root = args.baseline_root.resolve()
        gh7_root = args.gh7_root.resolve()
        baseline_output = baseline_root / "output"
        code_dir = VERSION_ROOT / "code"
        config_path = code_dir / "config.json"
        original_config_path = baseline_root / "code" / "config.json"
        fingerprint_file = VERSION_ROOT / "frozen_forward_manifest" / "code.sha256"
        original_fingerprint_file = baseline_root / "frozen_forward_manifest" / "code.sha256"
        if sha(config_path) != sha(original_config_path):
            raise RuntimeError("F0 and FQ configuration identity differs")
        if sha(fingerprint_file) != sha(original_fingerprint_file):
            raise RuntimeError("F0 and FQ frozen-forward fingerprint differs")
        cfg = json.loads(config_path.read_text(encoding="utf-8"))
        plan = json.loads((code_dir / "initial_plan.json").read_text(encoding="utf-8"))
        if cfg["spatial"]["grid"] != 512 or cfg["spatial"]["window_mm"] != 1.6:
            raise RuntimeError("This stage is the quadrature-only FQ contrast; window/grid must remain F0")

        rows, frozen_inputs = load_inputs(data_root, baseline_root)
        config_sha = sha(config_path)
        fingerprint = sha(fingerprint_file)
        reused = validate_and_reference_old_cache(rows, baseline_output, gh7_root / "output", out, config_sha, fingerprint)
        backend = initialize()
        xp = backend[0]
        detector = Detector(xp, data_root)
        smoke_row = next(r for r in rows if r["wavelength_nm"] == 400.0)
        smoke = smoke_cpu_gpu(data_root, smoke_row, out, cfg, backend)

        all_done = []
        missing = []
        cache_root = out / "node_cache"
        for row in rows:
            exact = exact_record(row, 9, config_sha, fingerprint)
            folder = cache_root / cache_key(exact)
            if read_complete(folder, exact):
                all_done.append(float(row["wavelength_nm"]))
            else:
                missing.append(row)

        state(out / "attempts" / f"{run_id}.json", {
            "run_id": run_id,
            "started_local": dt.datetime.now().astimezone().isoformat(),
            "host": os.uname().nodename,
            "configuration_sha256": config_sha,
            "frozen_forward_manifest_sha256": fingerprint,
            "input_audit": frozen_inputs,
            "reused_verified_cache_counts": reused,
            "cpu_gpu_smoke": smoke,
            "resumed_completed_GH9_wavelengths_nm": all_done,
            "pending_GH9_nodes_at_start": len(missing),
        })
        state(progress_file, {
            "state": "running",
            "run_id": run_id,
            "stage": "FQ_GH9_native_nodes",
            "completed_nodes": len(all_done),
            "expected_nodes": len(rows),
            "last_wavelength_nm": all_done[-1] if all_done else None,
            "pending_nodes": len(missing),
            "reused_verified_cache_counts": reused,
            "updated_local": dt.datetime.now().astimezone().isoformat(),
        })

        for row in missing:
            if time.monotonic() - started >= args.max_seconds - 45:
                state(progress_file, {
                    "state": "needs_continuation",
                    "run_id": run_id,
                    "completed_nodes": len(all_done),
                    "expected_nodes": len(rows),
                    "last_wavelength_nm": all_done[-1] if all_done else None,
                    "pending_nodes": len(missing) - len(all_done),
                    "completed_wavelengths_nm": all_done,
                    "updated_local": dt.datetime.now().astimezone().isoformat(),
                })
                return 75
            wave = float(row["wavelength_nm"])
            meta_path = data_root / row["metadata"]
            field_path = data_root / row["file"]
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            meta = attach_gh9(meta, wave, cfg)
            with np.load(field_path, allow_pickle=False) as z:
                host = z["envelope"].copy()
            envelope = xp.asarray(host, dtype=xp.complex128)
            begin = time.monotonic()
            result = evaluate(
                backend[1], xp, backend[2], envelope, meta, cfg, 9,
                backend[3], backend[4], backend[5],
                synchronize=lambda: xp.cuda.get_current_stream().synchronize(),
            )
            elapsed = time.monotonic() - begin
            exact = exact_record(row, 9, config_sha, fingerprint)
            key = cache_key(exact)
            target = cache_root / key
            if target.exists() or target.is_symlink():
                raise RuntimeError(f"Unexpected pre-existing GH9 target after miss check: {target}")
            temporary = cache_root / f"{key}.partial.{run_id}"
            temporary.mkdir(exist_ok=False)
            array_path = temporary / f"node_{run_id}.npz"
            np.savez_compressed(array_path, **{
                k: xp.asnumpy(v) if hasattr(v, "get") else v for k, v in result.items()
            })
            save(temporary / "complete.json", {
                "inputs": exact,
                "array_file": array_path.name,
                "array_sha256": sha(array_path),
                "seconds": elapsed,
                "raw_Gram_rephase_closure": float(result["closure"]),
                "job_id": run_id,
            })
            temporary.rename(target)
            all_done.append(wave)
            del result, envelope, host
            xp.get_default_memory_pool().free_all_blocks()
            state(progress_file, {
                "state": "running",
                "run_id": run_id,
                "stage": "FQ_GH9_native_nodes",
                "completed_nodes": len(all_done),
                "expected_nodes": len(rows),
                "last_wavelength_nm": wave,
                "pending_nodes": len(rows) - len(all_done),
                "completed_wavelengths_nm": all_done,
                "last_node_seconds": elapsed,
                "elapsed_seconds": time.monotonic() - started,
                "updated_local": dt.datetime.now().astimezone().isoformat(),
            })

        if len(all_done) != len(rows):
            raise RuntimeError(f"GH9 cache incomplete: {len(all_done)}/{len(rows)}")
        state(progress_file, {
            "state": "finalizing_fullband",
            "run_id": run_id,
            "completed_nodes": len(all_done),
            "expected_nodes": len(rows),
            "updated_local": dt.datetime.now().astimezone().isoformat(),
        })
        input_manifest = data_root / "inputs_initial_01.json"
        sys.path.insert(0, str(code_dir))
        from cloud_finalize_gh9 import main as finalize
        finalize(data_root, input_manifest, out)

        report_path = out / f"fullband_job_{run_id}" / "fullband_report.json"
        report = json.loads(report_path.read_text(encoding="utf-8"))
        gh7_path = out / f"fullband_job_{run_id}" / "fullband_GH9.npz"
        if not gh7_path.is_file():
            raise RuntimeError("Frozen finalizer did not emit fullband_GH9.npz")
        with np.load(gh7_path, allow_pickle=False) as z:
            axis = z["wavelength_nm"].copy()
            spectra = z["roi_spectra"].copy()
        if spectra.shape != (5, 20001) or not np.isfinite(spectra).all():
            raise RuntimeError("GH9 full-band output shape/finite gate failed")
        observation = out / "observations_GH9.npz"
        np.savez_compressed(observation, wavelength_nm=axis, spectra=spectra)
        final = {
            "state": "FQ_GH9_complete",
            "run_id": run_id,
            "fullband_report": str(report_path),
            "fullband_GH9": str(gh7_path),
            "observations_GH9_sha256": sha(observation),
            "completed_nodes": len(all_done),
            "expected_nodes": len(rows),
            "fullband_shape": list(spectra.shape),
            "spectral_checks": report.get("spectral_checks"),
            "quadrature": report.get("quadrature"),
            "finite_source_convergence_pass": report.get("finite_source_convergence_pass"),
            "updated_local": dt.datetime.now().astimezone().isoformat(),
            "elapsed_seconds": time.monotonic() - started,
        }
        save(out / f"FQ_GH9_complete_{run_id}.json", final)
        state(progress_file, {"state": "complete", **final})
        print(json.dumps(final, ensure_ascii=False), flush=True)
        return 0
    except Exception as exc:
        failure = {
            "state": "failed",
            "run_id": run_id,
            "exception_type": type(exc).__name__,
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "elapsed_seconds": time.monotonic() - started,
            "updated_local": dt.datetime.now().astimezone().isoformat(),
        }
        failure_path = out / "attempts" / f"{run_id}.failure.json"
        if not failure_path.exists():
            save(failure_path, failure)
        state(progress_file, failure)
        print(json.dumps(failure, ensure_ascii=False), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
