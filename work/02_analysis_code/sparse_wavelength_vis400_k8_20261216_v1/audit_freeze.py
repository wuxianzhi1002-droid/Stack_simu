"""Capture the exact frozen file set and compare published SHA-256 records."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CODE = ROOT / "work/02_analysis_code"
RESULTS = ROOT / "work/04_results_and_datasets"
OUT = RESULTS / Path(__file__).parent.name
VERSIONS = (
    "sparse_wavelength_phase_shift_20261211_v1",
    "sparse_wavelength_phase_shift_20261211_v2",
    "sparse_wavelength_phase_shift_20261211_v3",
    "sparse_wavelength_phase_shift_20261214_v4",
    "sparse_wavelength_twoarm_optiland_20261215_v5",
)
STAGE = "external_fts_stage2_mc_20261208_v2"
RAD = "external_fts_high_throughput_optiland_20261208_v3"
NOISE = "external_fts_noise_budget_20261203_v1"
HEX = re.compile(r"[a-f0-9]{64}")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def as_repo(path):
    return path.relative_to(ROOT).as_posix()


def sha_map(data):
    return {
        k: v for k, v in data.items() if isinstance(v, str) and HEX.fullmatch(v)
        and ("/" in k or "\\" in k or "." in k)
    }


def gather():
    upstream = (
        NOISE, "external_fts_high_throughput_optiland_20261204_v1",
        "external_fts_stage2_mc_20261204_v1", "external_fts_high_throughput_optiland_20261208_v2",
        "michelson_5roi_tilt001_20261129_v1", "oap_corrected_fullband_inverse_20261021_v1",
        "michelson_rf_wedge_compare_20261201_v1", "michelson_5roi_20261124_v1",
        "michelson_5roi_gpu_20261125_v1",
    )
    roots = [base / name for base in (CODE, RESULTS) for name in (*VERSIONS, STAGE, RAD, *upstream)]
    files = {p for directory in roots for p in directory.rglob("*") if p.is_file()}
    reports = ROOT / "wiki/04_Experiments"
    files.update(reports.glob("Sparse_Wavelength*.md"))
    files = {p for p in files if "_Vis400_600_K8_" not in p.name}
    stage_notes = ROOT / "wiki/01_Projects/External_FTS_FullChain_Noise_Plan_20261203"
    files.update(p for p in stage_notes.glob("*_v2.md") if p.is_file())
    historical = []
    for name in VERSIONS:
        out = RESULTS / name
        snap = read(out / "frozen_input_hashes.json")
        historical.append((out / "frozen_input_hashes.json", sha_map(snap.get("before", snap)), ROOT))
        manifest = read(out / "manifest_sha256.json")
        for mapping in (manifest, manifest.get("code_files_sha256", {}), manifest.get("output_files_sha256", {})):
            historical.append((out / "manifest_sha256.json", sha_map(mapping), ROOT))
    stage_out = RESULTS / STAGE
    stage_path = stage_out / "stage2_manifest.json"
    stage = read(stage_path)
    for key, base in [
        ("checkpoints_sha256", stage_out), ("source_chain_sha256", ROOT),
        ("reference_sha256", ROOT), ("code_sha256", CODE / STAGE), ("output_sha256", stage_out),
    ]:
        historical.append((stage_path, sha_map(stage[key]), base))
    seal_path = stage_out / "pre_score_sealed_hashes.json"
    historical.append((seal_path, sha_map(read(seal_path)), stage_out))
    v4_out = RESULTS / VERSIONS[3]
    truth_seal = v4_out / "blind_truth_sealed_hashes.json"
    v4_seal = read(truth_seal)
    historical.append((truth_seal, {
        "blind_truth_table.json": v4_seal["blind_truth_table_sha256"],
        "blind_observations.npz": v4_seal["blind_observations_npz_sha256"],
    }, v4_out))
    rad_manifest = RESULTS / RAD / "v3_verification_manifest.json"
    rad_data = read(rad_manifest)
    historical.append((rad_manifest, sha_map(rad_data["v3_files"]), ROOT))
    historical.append((rad_manifest, sha_map(rad_data["frozen_inputs"]), ROOT))
    opt_manifest = RESULTS / "external_fts_high_throughput_optiland_20261208_v2/design_verification_manifest.json"
    opt_data = read(opt_manifest)
    for key in ("files", "frozen_inputs"):
        historical.append((opt_manifest, sha_map(opt_data[key]), ROOT))

    mutable = {"wiki/log.md", "wiki/sources.md", "wiki/05_CodeNotes/Analysis_Code_Function_Index.md"}
    by_manifest = {}
    for source, records, base in historical:
        normalized = {}
        for key, value in records.items():
            key = key.replace("\\", "/")
            if re.match(r"^[a-zA-Z]:/", key):
                part = key.split("/STACK_simu/", 1)
                if len(part) == 2:
                    path = ROOT / part[1]
                else:
                    raise ValueError(key)
            else:
                path = base / key
            normalized[as_repo(path)] = value
            if as_repo(path) not in mutable:
                files.add(path)
        by_manifest.setdefault(as_repo(source), {}).update(normalized)

    return roots, sorted(files), by_manifest, len(rad_data["frozen_inputs"]), mutable


def stage2_chain(file_hashes):
    parent = RESULTS / RAD / "v3_verification_manifest.json"
    radiometry = read(parent)
    published = read(RESULTS / STAGE / "stage2_manifest.json")
    stage_addendum = (
        CODE / "external_fts_high_throughput_optiland_20261208_v2"
        / "__pycache__/optiland_primitives.cpython-312.pyc"
    )
    base = set(radiometry["frozen_inputs"]) | set(radiometry["v3_files"]) | {as_repo(parent)}
    keys = base | {as_repo(stage_addendum)}
    stage_raw = {k: file_hashes[k] for k in keys if k in file_hashes}
    stage_sig = hashlib.sha256(json.dumps(stage_raw, sort_keys=True).encode("utf-8")).hexdigest()
    return {
        "file_count": len(stage_raw),
        "expected_count": published["frozen_file_count"],
        "sha256": stage_sig,
        "expected_sha256": published["frozen_inventory_sha256"],
        "matches": stage_sig == published["frozen_inventory_sha256"],
        "additional_path_sealed_by_stage2": as_repo(stage_addendum),
    }


def inventory():
    roots, files, manifests, ancestor_count, mutable = gather()
    actual = {}
    for path in files:
        if path.is_file():
            actual[as_repo(path)] = digest(path)
    comparisons = {}
    for source, expected in manifests.items():
        mutable_actual = {k: digest(ROOT / k) for k in expected.keys() & mutable}
        differences = {
            key: {"sealed": value, "actual": actual.get(key)}
            for key, value in expected.items() if key not in mutable and actual.get(key) != value
        }
        comparisons[source] = {
            "checked": len(expected) - len(mutable_actual), "differences": differences,
            "shared_wiki_indexes": {k: {"sealed": expected[k], "actual": v} for k, v in mutable_actual.items()},
        }
    return {
        "directory_roots": [as_repo(p) for p in roots],
        "file_count": len(actual),
        "files": actual,
        "manifest_checks": comparisons,
        "radiometry_transitive_entries": ancestor_count,
        "stage2_inventory_signature": stage2_chain(actual),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["before", "after"])
    parser.add_argument("--refresh-before", action="store_true")
    args = parser.parse_args()
    target = OUT / "frozen_input_hashes.json"
    current = inventory()
    if args.phase == "before":
        if target.exists() and not args.refresh_before:
            raise FileExistsError(target)
        data = {"before": current}
    else:
        data = read(target)
        data["after"] = current
        data["before"]["stage2_inventory_signature"] = stage2_chain(data["before"]["files"])
        a, b = data["before"]["files"], current["files"]
        data["changes"] = {
            "added": sorted(b.keys() - a.keys()),
            "removed": sorted(a.keys() - b.keys()),
            "modified": sorted(k for k in a.keys() & b.keys() if a[k] != b[k]),
        }
    write(target, data)
    print(f"{args.phase}: {current['file_count']} files")
    for source, check in current["manifest_checks"].items():
        print(f"{source}: {check['checked']}, discrepancies={len(check['differences'])}")
        for key, differ in list(check["differences"].items())[:8]:
            print(f"  {key}: {differ}")
    if args.phase == "after":
        print(data["changes"])
        if any(data["changes"].values()):
            raise SystemExit(1)


if __name__ == "__main__":
    main()

