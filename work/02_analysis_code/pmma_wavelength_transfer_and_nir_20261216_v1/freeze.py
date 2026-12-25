"""Read-only input inventory and final SHA-256 seal."""
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODE = HERE.parent
DATA = ROOT / "work/04_results_and_datasets"
OUT = DATA / HERE.name
VIS = "sparse_wavelength_vis400_k8_20261216_v1"
REPORT = ROOT / "wiki/04_Experiments/PMMA_Wavelength_Transfer_And_NIR_Feasibility_20261216_v1.md"
MATERIAL = ROOT / "wiki/02_Literature/Materials/Material_References.md"

def relative(path):
    return path.relative_to(ROOT).as_posix()

def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)

def read(path):
    return json.loads(path.read_bytes())

def inventory():
    sys.path.append(str(CODE / VIS))
    import audit_freeze as upstream
    state = upstream.inventory()
    roots = [CODE / VIS, DATA / VIS]
    for root in roots:
        for path in sorted(root.rglob("*")):
            if path.is_file():
                state["files"][relative(path)] = digest(path)
    state["directory_roots"] += list(map(relative, roots))
    state["file_count"] = len(state["files"])
    published = DATA / VIS / "manifest_sha256.json"
    manifest = read(published)
    matches = {}
    for name, mapping in manifest.items():
        if isinstance(mapping, dict):
            matches.update(upstream.sha_map(mapping))
        elif isinstance(mapping, str):
            matches.update(upstream.sha_map({name: mapping}))
    state["vis400_manifest_comparison"] = {
        "checked": len(matches),
        "differences": {k: {"sealed": v, "actual": state["files"].get(k)}
                        for k, v in matches.items() if state["files"].get(k) != v},
    }
    return state

if __name__ == "__main__":
    target = OUT / "frozen_input_hashes.json"
    action = sys.argv[1]
    if action == "before":
        if target.exists():
            raise FileExistsError(target)
        state = inventory()
        save(target, {"before": state, "editable_material_reference_sha256_before": digest(MATERIAL)})
        print("Frozen files before:", state["file_count"])
    elif action == "after":
        state = inventory()
        record = read(target)
        record["after"] = state
        a, b = record["before"]["files"], state["files"]
        record["changes"] = {"added": sorted(b.keys()-a.keys()), "removed": sorted(a.keys()-b.keys()),
                             "modified": sorted(k for k in a.keys() & b.keys() if a[k] != b[k])}
        save(target, record)
        print("Frozen files after:", state["file_count"], record["changes"])
        if any(record["changes"].values()):
            raise SystemExit(1)
    elif action == "seal":
        record = read(target)
        if any(record["changes"].values()):
            raise RuntimeError("Frozen inventory changed")
        files = {*HERE.rglob("*"), *OUT.rglob("*"), REPORT, MATERIAL}
        manifest = OUT / "manifest_sha256.json"
        files = {p for p in files if p.is_file() and p != manifest}
        if any("__pycache__" in p.parts for p in files):
            raise RuntimeError("Unexpected pycache in delivery")
        hashes = {relative(p): digest(p) for p in sorted(files)}
        save(manifest, {"algorithm": "SHA-256", "files": hashes})
        print("Sealed files:", len(hashes))
    elif action == "verify":
        hashes = read(OUT / "manifest_sha256.json")["files"]
        mismatches = [key for key, value in hashes.items() if digest(ROOT / key) != value]
        if mismatches:
            raise RuntimeError(mismatches)
        print("Verified SHA-256:", len(hashes))
    else:
        raise ValueError(action)

