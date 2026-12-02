"""Validate and deduplicate v65's repeated per-setting pilot rows by fiber/node."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
V65 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v65"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def dump(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main():
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserving prior v66 output: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    source = V65 / "image_grid_window_audit.json"
    source_obj = json.loads(source.read_text(encoding="utf-8"))
    if (source_obj.get("task_id"), source_obj.get("report_id"), len(source_obj.get("fields", []))) != (TASK, REPORT, 10):
        raise RuntimeError("v65 identity/count mismatch")
    grouped = {}
    for row in source_obj["fields"]:
        key = (int(row["fiber"]), int(row["selected_node"]))
        grouped.setdefault(key, []).append(row)
    if len(grouped) != 5 or any(len(v) != 2 for v in grouped.values()):
        raise RuntimeError("expected exactly two matching settings rows for each of five selected fiber/node pairs")
    fields = []
    for (fiber, node), rows in sorted(grouped.items()):
        if rows[0] != rows[1]:
            raise RuntimeError(f"duplicate settings records disagree for fiber {fiber}, node {node}")
        fields.append(rows[0])
    values = [x["same_pitch_expanded_window"]["captured_intensity_change_percent"] for x in fields]
    sample_values = [x["same_window_finer_sampling"]["integrated_intensity_change_percent"] for x in fields]
    result = {
        "task_id": TASK, "report_id": REPORT, "version": CODE.name,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "input": {"path": str(source.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(source),
                  "rows": len(source_obj["fields"]), "duplicate_rows_verified_identical": 5,
                  "unique_fiber_node_pairs": len(fields)},
        "fields": fields,
        "summary": {"unique_fields": len(fields), "max_same_window_finer_sampling_integral_delta_percent": max(sample_values),
                    "min_window_expansion_captured_intensity_delta_percent": min(values),
                    "max_window_expansion_captured_intensity_delta_percent": max(values),
                    "all_five_window_power_change_under_task_1pct_limit": all(x < 1.0 for x in values)},
        "qualification_boundary": "Five worst-edge fields only. Local image-grid sampling and window pilot; no full-core window/FWHM qualification.",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): sha(p) for p in (CODE/"deduplicate_image_grid_pilot_audit.py", CODE/"REPRODUCTION.md")},
        "finished_utc": datetime.now(timezone.utc).isoformat(),
    }
    dump(OUT / "image_grid_window_audit_unique.json", result)
    file = OUT / "image_grid_window_audit_unique.json"
    dump(OUT / "delivery_manifest.json", {"task_id": TASK, "report_id": REPORT, "version": CODE.name,
                                            "files": [{"path": str(file.relative_to(ROOT)).replace("\\", "/"),
                                                       "size_bytes": file.stat().st_size, "sha256": sha(file)}],
                                            "missing_files": [], "hash_mismatches": []})
    print(json.dumps({"status": "complete", "unique_fields": len(fields), "duplicate_pairs_verified": 5,
                      "window_expansion_max_pct": max(values), "window_gate": result["summary"]["all_five_window_power_change_under_task_1pct_limit"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
