from pathlib import Path
import sys
import json
from hashlib import file_digest
from time import perf_counter

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
DATA = ROOT / "work/04_results_and_datasets"
OUT = DATA / CODE.name
V2_CODE = CODE.with_name("external_fts_stage2_mc_20261208_v2")
sys.path[:0] = [str(V2_CODE), str(CODE.with_name("external_fts_high_throughput_optiland_20261208_v3"))]

EXPECTED = {
    "external_fts_high_throughput_optiland_20261208_v3/spectral_transfer_v3.npz":
        "6c45b86e4904c374c9b25f76c91e6346bb2e3a0f4d62c9c9b47f206200f41e8e",
    "external_fts_stage2_mc_20261208_v2/instrument_frequency_calibration.npz":
        "59280878876a55d12f1086e304968a05b0d006513dce9612aba7562453893560",
}

def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)

def snapshot():
    from verify_v3 import FROZEN, EQ99X, V2
    published = read(V2 / "design_verification_manifest.json")
    paths = {ROOT / path for path in published["frozen_inputs"]} | {EQ99X}
    names = (*FROZEN, V2_CODE.name, *[name.split("/")[0] for name in EXPECTED])
    for parent in (CODE.parent, DATA):
        for name in names:
            paths.update(p for p in (parent / name).rglob("*") if p.is_file())
    hashes = {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}
    for path, fingerprint in EXPECTED.items():
        if hashes[(DATA / path).relative_to(ROOT).as_posix()] != fingerprint:
            raise ValueError(f"Input hash mismatch: {path}")
    return hashes

def main(mode):
    started = perf_counter()
    hashes = snapshot()
    current = OUT / f"frozen_{mode}.json"
    if current.exists() and mode == "before":
        raise FileExistsError(current)
    write(current, hashes)
    print(mode, len(hashes), perf_counter() - started, flush=True)
    if mode == "after":
        before = read(OUT / "frozen_before.json")
        differences = {k: {"before": before.get(k), "after": hashes.get(k)}
                       for k in sorted(before.keys() | hashes.keys()) if before.get(k) != hashes.get(k)}
        artifacts = {p.relative_to(ROOT).as_posix(): digest(p) for parent in (CODE, OUT)
                     for p in sorted(parent.rglob("*")) if p.is_file() and p.name != "phase1_manifest.json"}
        write(OUT / "phase1_manifest.json", {
            "frozen_files_before": len(before), "frozen_files_after": len(hashes),
            "difference": differences, "critical_inputs": EXPECTED, "artifacts": artifacts,
        })
        print("differences", differences, flush=True)

if __name__ == "__main__":
    main(sys.argv[1])

