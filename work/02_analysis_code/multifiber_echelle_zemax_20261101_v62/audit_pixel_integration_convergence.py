"""Corrected v62 wrapper for the v61 saved-data convergence audit.

v61 failed before reading data because its ROOT path was one level too shallow.
This new version leaves v61 and v60 unchanged and injects corrected paths before
calling the same deterministic post-processing functions.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
V61_CODE = ROOT / "work/02_analysis_code/multifiber_echelle_zemax_20261101_v61/audit_pixel_integration_convergence.py"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"


def main() -> None:
    if not V61_CODE.is_file():
        raise FileNotFoundError(V61_CODE)
    spec = importlib.util.spec_from_file_location("v61_saved_pixel_audit", V61_CODE)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load the preserved v61 audit functions")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = ROOT
    module.CODE = CODE
    module.OUT = ROOT / "work/04_results_and_datasets" / CODE.name
    module.V60 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60"
    module.TASK = TASK
    module.REPORT = REPORT
    source_manifest = {
        "wrapper": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "preserved_v61_functions": hashlib.sha256(V61_CODE.read_bytes()).hexdigest(),
    }
    module.sha(Path(__file__))
    original_main = module.main

    def wrapped_main():
        original_main()
        out_report = module.OUT / "pixel_integration_convergence.json"
        payload = json.loads(out_report.read_text(encoding="utf-8"))
        payload["v62_wrapper_sha256"] = source_manifest["wrapper"]
        payload["preserved_v61_functions_sha256"] = source_manifest["preserved_v61_functions"]
        out_report.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        cont = module.OUT / "delivery_manifest.json"
        manifest = json.loads(cont.read_text(encoding="utf-8"))
        files = {x["path"]: x for x in manifest["files"]}
        files[str(out_report.relative_to(ROOT)).replace("\\", "/")] = {
            "path": str(out_report.relative_to(ROOT)).replace("\\", "/"),
            "size_bytes": out_report.stat().st_size,
            "sha256": hashlib.sha256(out_report.read_bytes()).hexdigest(),
        }
        manifest["files"] = sorted(files.values(), key=lambda x: x["path"])
        manifest["wrapper_sha256"] = source_manifest["wrapper"]
        manifest["preserved_v61_functions_sha256"] = source_manifest["preserved_v61_functions"]
        cont.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    module.main = wrapped_main
    module.main()


if __name__ == "__main__":
    main()
