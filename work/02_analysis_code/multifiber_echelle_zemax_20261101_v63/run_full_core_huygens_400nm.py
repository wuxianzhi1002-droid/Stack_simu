"""Run the frozen v60 full-core Huygens calculation at 256x256 pupil sampling.

The v60 engine and frozen prescription are hash-pinned. This wrapper only
changes the Huygens pupil sample count; it writes a new model/output version.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
ENGINE = ROOT / "work/02_analysis_code/multifiber_echelle_zemax_20261101_v60/run_full_core_huygens_400nm.py"
ENGINE_SHA256 = "0824e9751ca2cc7e3264bea82b018c85a7c7c36463eaf51bc6fb1fb37f40b83d"
ENGINE_REPRO = ROOT / "work/02_analysis_code/multifiber_echelle_zemax_20261101_v60/REPRODUCTION.md"
ENGINE_REPRO_SHA256 = "1b94c6908c8d98a647eac37eed9c5d5443c45bacbcdb3bb5415c95f22ba3452f"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"


def main() -> None:
    actual_engine_sha = hashlib.sha256(ENGINE.read_bytes()).hexdigest()
    actual_repro_sha = hashlib.sha256(ENGINE_REPRO.read_bytes()).hexdigest()
    if (actual_engine_sha, actual_repro_sha) != (ENGINE_SHA256, ENGINE_REPRO_SHA256):
        raise RuntimeError("hash-pinned v60 calculation engine/reproduction file changed")
    spec = importlib.util.spec_from_file_location("v60_huygens_engine", ENGINE)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen v60 engine")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    engine.CODE = CODE
    engine.OUT = ROOT / "work/04_results_and_datasets" / CODE.name
    engine.MODELS = ROOT / "work/01_simulation_models" / CODE.name
    engine.PUPIL_SAMPLE = 256
    engine.TASK = TASK
    engine.REPORT = REPORT
    engine.main()
    out = engine.OUT
    provenance = {"engine_path": str(ENGINE.relative_to(ROOT)).replace("\\", "/"),
                  "engine_sha256": actual_engine_sha,
                  "engine_reproduction_path": str(ENGINE_REPRO.relative_to(ROOT)).replace("\\", "/"),
                  "engine_reproduction_sha256": actual_repro_sha,
                  "single_changed_factor": "PUPIL_SAMPLE=256; frozen v60 value was 128"}
    for name in ("full_core_huygens_400nm.json", "continuation.json"):
        path = out / name
        report = json.loads(path.read_text(encoding="utf-8"))
        report["frozen_engine_provenance"] = provenance
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    manifest_path = out / "delivery_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        path = ROOT / entry["path"]
        entry["size_bytes"] = path.stat().st_size
        entry["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest["frozen_engine_provenance"] = provenance
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
