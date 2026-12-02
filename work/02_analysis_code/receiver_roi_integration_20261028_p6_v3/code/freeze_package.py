"""Create a deterministic SHA-256 manifest for the immutable P4 cloud package."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASK = "TASK_RECEIVER_ROI_INTEGRATION_20261027_01"
VERSION = "receiver_roi_integration_20261028_p6_v3"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


files = {}
for path in sorted(ROOT.rglob("*")):
    if not path.is_file() or path.name == "package_manifest.json" or "__pycache__" in path.parts:
        continue
    files[path.relative_to(ROOT).as_posix()] = sha(path)
manifest = {"task_id": TASK, "version": VERSION, "files": files}
target = ROOT / "package_manifest.json"
target.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({"manifest": target.as_posix(), "manifest_sha256": sha(target),
                  "file_count": len(files), "files": files}, indent=2))
