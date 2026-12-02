"""Exercise the actual P0 entry point's identity gate without launching Zemax."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
RESULTS = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v4"
ENTRY = CODE / "run_native_grating_p0.py"
GOOD = CODE / "config_p0.json"
BAD_ID = "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    cases = []
    good = subprocess.run([sys.executable, str(ENTRY), "--config", str(GOOD), "--identity-check-only"],
                          capture_output=True, text=True)
    cases.append({"case": "approved_echelle_identity", "returncode": good.returncode,
                  "stdout": good.stdout.strip(), "stderr": good.stderr.strip(), "pass": good.returncode == 0})

    bad = json.loads(GOOD.read_text(encoding="utf-8"))
    bad["task_id"] = BAD_ID
    bad_path = RESULTS / "identity_test_wrong_b1_config.json"
    bad_path.write_text(json.dumps(bad, indent=2) + "\n", encoding="utf-8")
    before = {p.name for p in RESULTS.glob("p0_native_grating*")}
    rejected = subprocess.run([sys.executable, str(ENTRY), "--config", str(bad_path), "--identity-check-only"],
                              capture_output=True, text=True)
    after = {p.name for p in RESULTS.glob("p0_native_grating*")}
    reject_ok = rejected.returncode == 2 and "task_id mismatch" in rejected.stderr and before == after
    cases.append({"case": "legacy_b1_rejected_before_science_write_or_zemax_launch",
                  "returncode": rejected.returncode, "stdout": rejected.stdout.strip(),
                  "stderr": rejected.stderr.strip(), "science_outputs_before": sorted(before),
                  "science_outputs_after": sorted(after), "pass": reject_ok})

    report = {"task_id": "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01",
              "report_id": "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01", "phase": "P0",
              "test": "identity gate only; no OpticStudio connection or ray trace",
              "started_utc": datetime.now(timezone.utc).isoformat(), "cases": cases,
              "all_pass": all(c["pass"] for c in cases), "entry_sha256": sha(ENTRY),
              "config_sha256": sha(GOOD)}
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    out = RESULTS / "p0_task_identity_guard_test.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
