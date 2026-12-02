"""Create a provenance-corrected copy of the sealed P1 derived metrics.

This is a metadata-only correction. It does not run OpticStudio, recalculate
rays, or alter any numerical value from the sealed v53 report.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/p1_derived_metrics.json"
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261102_p1_v54"
TARGET = OUT / "p1_derived_metrics.json"
RECEIPT = OUT / "metadata_correction_receipt.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if not SOURCE.is_file():
        raise FileNotFoundError(SOURCE)
    if OUT.exists():
        raise FileExistsError(f"Preserve existing output; choose a new version: {OUT}")

    original = json.loads(SOURCE.read_text(encoding="utf-8"))
    if original.get("task_id") != "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01":
        raise ValueError("Unexpected task identity")
    if original.get("phase") != "P1" or original.get("version") != "v47":
        raise ValueError("Unexpected source phase/version; refusing correction")

    corrected = dict(original)
    corrected["version"] = "v54"
    corrected["derived_from_version"] = "v53"
    corrected["correction_note"] = (
        "Metadata label correction only: v53 sealed report was stored under the v53 directory, "
        "but its internal version label incorrectly said v47. All numerical fields are copied unchanged."
    )

    OUT.mkdir(parents=False)
    TARGET.write_text(json.dumps(corrected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Verify the correction changed only provenance fields and preserved all numerical content.
    numeric_source = {k: v for k, v in original.items() if k not in {"version"}}
    numeric_target = {
        k: v for k, v in corrected.items()
        if k not in {"version", "derived_from_version", "correction_note"}
    }
    if numeric_source != numeric_target:
        raise AssertionError("Non-metadata content changed")

    receipt = {
        "task_id": original["task_id"],
        "phase": "P1",
        "operation": "metadata-only copy correction",
        "source_path": SOURCE.relative_to(ROOT).as_posix(),
        "source_sha256": sha256(SOURCE),
        "source_internal_version": original["version"],
        "corrected_path": TARGET.relative_to(ROOT).as_posix(),
        "corrected_sha256": sha256(TARGET),
        "corrected_internal_version": corrected["version"],
        "derived_from_version": corrected["derived_from_version"],
        "numerical_content_identical": numeric_source == numeric_target,
        "optics_recomputed": False,
        "opticstudio_started": False,
    }
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
