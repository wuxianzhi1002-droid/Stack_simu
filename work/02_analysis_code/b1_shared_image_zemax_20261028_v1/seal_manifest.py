"""Seal the B1 P0 local code and result files with SHA256 hashes."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = ROOT / "work/02_analysis_code/b1_shared_image_zemax_20261028_v1"
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1"
MANIFEST = OUT / "delivery_manifest.json"
SOURCES = [
    "AGENTS.md",
    "wiki/01_Projects/TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01.md",
    "wiki/01_Projects/B1_Shared_Image_Zemax_TASK_STATE.md",
    "wiki/04_Experiments/Receiver_ROI_Design_20261027.md",
    "wiki/组会汇报/notes_1028.md",
]
WIKI_DELIVERY = [
    "wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md",
    "wiki/01_Projects/B1_Shared_Image_Zemax_TASK_STATE.md",
    "wiki/05_CodeNotes/Analysis_Code_Function_Index.md",
    "wiki/sources.md",
    "wiki/log.md",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def entry(path: Path, relative: str) -> dict[str, object]:
    return {"path": relative, "exists": path.is_file(),
            "size_bytes": path.stat().st_size if path.is_file() else None,
            "sha256": sha256(path) if path.is_file() else None}


def main() -> None:
    code_files = sorted(p for p in CODE.iterdir() if p.is_file())
    out_files = sorted(p for p in OUT.iterdir() if p.is_file() and p != MANIFEST)
    sources = [entry(ROOT / rel, rel) for rel in SOURCES]
    wiki_files = [entry(ROOT / rel, rel) for rel in WIKI_DELIVERY]
    missing = [x["path"] for x in sources if not x["exists"]]
    manifest = {
        "task_id": "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01",
        "phase": "P0",
        "sealed_utc": datetime.now(timezone.utc).isoformat(),
        "status": "p0_delivered_waiting_research_review",
        "scope_statement": "local nominal geometry/source and local OpticStudio installation/API-condition audit only; no optical simulation",
        "source_files": sources,
        "missing_source_files": missing,
        "wiki_delivery_files": wiki_files,
        "code_files": [entry(p, p.relative_to(ROOT).as_posix()) for p in code_files],
        "result_files": [entry(p, p.relative_to(ROOT).as_posix()) for p in out_files],
        "manifest_self_hash": "excluded",
        "no_cloud_gpu_trace_psf_pop_spectrum_or_inverse": True,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(MANIFEST), "source_count": len(sources),
                      "code_count": len(code_files), "result_count": len(out_files),
                      "missing_sources": missing, "manifest_sha256": sha256(MANIFEST)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
