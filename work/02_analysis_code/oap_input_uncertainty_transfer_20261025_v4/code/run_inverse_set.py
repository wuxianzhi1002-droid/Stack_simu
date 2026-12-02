"""Run fresh M0 searches for F0 and GH7, sequentially and resumably."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_json(path: Path, value: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    tmp.replace(path)


def completed_manifest(out: Path, obs_sha: str, seed: int) -> bool:
    summary = out / "summary.json"
    manifest = out / "manifest.json"
    if not summary.is_file() or not manifest.is_file():
        return False
    m = json.loads(manifest.read_text(encoding="utf-8"))
    s = json.loads(summary.read_text(encoding="utf-8"))
    if m.get("observation_sha256") != obs_sha or m.get("seed") != seed:
        raise RuntimeError(f"Existing inverse output identity differs: {out}")
    return s.get("stage") == "completed"


def output_candidates(root: Path, case: str, seed: int) -> list[Path]:
    parent = root / "output" / "inverse" / case
    return sorted(parent.glob(f"seed_{seed}*")) if parent.exists() else []


def next_output(root: Path, case: str, seed: int) -> Path:
    parent = root / "output" / "inverse" / case
    parent.mkdir(parents=True, exist_ok=True)
    base = parent / f"seed_{seed}"
    if not base.exists():
        return base
    attempt = 2
    while (parent / f"seed_{seed}_attempt{attempt:02d}").exists():
        attempt += 1
    return parent / f"seed_{seed}_attempt{attempt:02d}"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--gh7-observations", type=Path, required=True)
    p.add_argument("--max-seconds", type=int, default=3300)
    a = p.parse_args()
    start = time.monotonic()
    run_id = os.environ.get("CLOUD_RUN_ID", "")
    if not run_id:
        raise RuntimeError("CLOUD_RUN_ID required")
    root = ROOT.resolve()
    data = root / "data"
    known = data / "known.json"
    f0 = data / "observations.npz"
    gh7 = a.gh7_observations.resolve()
    if not (known.is_file() and f0.is_file() and gh7.is_file()):
        raise FileNotFoundError("Missing fixed calibration or F0/GH7 observation")
    instrument = json.loads(known.read_text(encoding="utf-8"))
    forbidden = {"gap_um", "beta_x_deg", "beta_y_deg", "hsq_nm", "pss_nm", "soc_nm", "tio2_nm", "case", "truth", "film_nm"}
    if forbidden.intersection(instrument):
        raise RuntimeError("Unknown parameters present in inverse instrument input")
    with np.load(f0, allow_pickle=False) as a0, np.load(gh7, allow_pickle=False) as a7:
        if a0["spectra"].shape != (5, 20001) or a7["spectra"].shape != (5, 20001):
            raise RuntimeError("Both observations must have shape (5, 20001)")
        if not np.array_equal(a0["wavelength_nm"], a7["wavelength_nm"]):
            raise RuntimeError("F0/GH7 wavelength axes differ")
        if not np.isfinite(a0["spectra"]).all() or not np.isfinite(a7["spectra"]).all():
            raise RuntimeError("Nonfinite observation")
    jobs = []
    for case, obs in (("F0_GH5", f0), ("FQ_GH7", gh7)):
        for seed in (2026102501, 2026102502):
            jobs.append({"case": case, "observation": obs, "observation_sha256": sha(obs), "seed": seed})
    ledger_path = root / "output" / "inverse_continuation.json"
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    done = []
    try:
        for job in jobs:
            candidates = output_candidates(root, job["case"], job["seed"])
            complete = [p for p in candidates if completed_manifest(p, job["observation_sha256"], job["seed"])]
            if complete:
                out = complete[-1]
                done.append({"case": job["case"], "seed": job["seed"], "observation_sha256": job["observation_sha256"], "output": str(out), "reused": True})
                continue
            out = next_output(root, job["case"], job["seed"])
            command = [
                sys.executable, "-u", str(root / "code" / "run_inverse_fresh_m0.py"),
                "--observations", str(job["observation"]), "--instrument", str(known),
                "--output", str(out), "--generations", "40", "--local-nfev", "100", "--seed", str(job["seed"]),
            ]
            remaining = int(a.max_seconds - (time.monotonic() - start))
            if remaining < 15:
                atomic_json(ledger_path, {"state": "needs_continuation", "run_id": run_id, "done": done, "next": {k: v for k, v in job.items() if k != "observation"}})
                return 75
            stdout = out.parent / f"{out.name}.stdout"
            stderr = out.parent / f"{out.name}.stderr"
            atomic_json(ledger_path, {"state": "running", "run_id": run_id, "done": done, "current": {k: v for k, v in job.items() if k != "observation"}, "output": str(out), "argv": command})
            with stdout.open("xb") as so, stderr.open("xb") as se:
                result = subprocess.run(command, stdout=so, stderr=se, timeout=remaining, check=False)
            if result.returncode != 0:
                raise RuntimeError(f"Inverse returned {result.returncode}; see {stderr}")
            if not completed_manifest(out, job["observation_sha256"], job["seed"]):
                raise RuntimeError(f"Inverse did not seal a completed summary: {out}")
            done.append({"case": job["case"], "seed": job["seed"], "observation_sha256": job["observation_sha256"], "output": str(out), "reused": False})
            atomic_json(ledger_path, {"state": "running", "run_id": run_id, "done": done, "last_completed": str(out)})
        result = {"state": "complete", "run_id": run_id, "done": done, "optimizer": {"generations": 40, "local_nfev": 100, "seeds": [2026102501, 2026102502]}, "elapsed_seconds": time.monotonic() - start}
        atomic_json(ledger_path, result)
        print(json.dumps(result, ensure_ascii=False), flush=True)
        return 0
    except Exception as exc:
        failure = {"state": "failed", "run_id": run_id, "done": done, "exception_type": type(exc).__name__, "error": str(exc), "traceback": traceback.format_exc(), "elapsed_seconds": time.monotonic() - start}
        atomic_json(ledger_path, failure)
        print(json.dumps(failure, ensure_ascii=False), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
