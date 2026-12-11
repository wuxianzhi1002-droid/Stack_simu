"""Before/after frozen input inventory and independent v3 digest verification."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
DATA = ROOT / "work/04_results_and_datasets"
OUT = DATA / CODE.name
V2 = OUT.with_name(CODE.name[:-1] + "2")
MANIFEST = OUT / "v3_verification_manifest.json"
WORKPOINT = OUT / "radiometric_stage2_workpoint_v3.json"
FROZEN = (
    "external_fts_noise_budget_20261203_v1",
    "external_fts_high_throughput_optiland_20261204_v1",
    "external_fts_stage2_mc_20261204_v1",
    "external_fts_high_throughput_optiland_20261208_v2",
    "michelson_5roi_tilt001_20261129_v1",
    "oap_corrected_fullband_inverse_20261021_v1",
    "michelson_rf_wedge_compare_20261201_v1",
    "michelson_5roi_20261124_v1",
    "michelson_5roi_gpu_20261125_v1",
)
EQ99X = ROOT / "wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def inventory(paths):
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(set(paths))}


def frozen_inventory():
    published = read(V2 / "design_verification_manifest.json")
    for path, expected in published["files"].items():
        if digest(ROOT / path) != expected:
            raise ValueError(f"Published v2 fingerprint mismatch: {path}")
    paths = [ROOT / path for path in published["frozen_inputs"]]
    paths.extend([EQ99X, V2 / "design_verification_manifest.json"])
    for directory in (DATA, CODE.parent):
        for name in FROZEN:
            paths.extend(p for p in (directory / name).rglob("*") if p.is_file())
    return inventory(paths)


def check_equal(expected, actual, label):
    changed = [key for key in sorted(expected.keys() | actual.keys())
               if expected.get(key) != actual.get(key)]
    if changed:
        raise ValueError(f"{label}: {len(changed)} differing files: {changed[:20]}")


def output_inventory():
    return inventory(p for directory in (CODE, OUT) for p in directory.rglob("*")
                     if p.is_file() and p != MANIFEST and "__pycache__" not in p.parts)


def verify_spectral_contract(contract):
    path = OUT / contract["filename"]
    if digest(path) != contract["sha256"]:
        raise ValueError("Spectral contract SHA-256 mismatch")
    with np.load(path, allow_pickle=False) as data:
        assert set(data.files) == set(contract["fields"])
        for name, field in contract["fields"].items():
            value = data[name]
            assert value.shape == tuple(field["shape"]), name
            assert str(value.dtype) == field["dtype"], name
        wave = data["wavelength_nm"]
        assert np.all(np.diff(wave) > 0)
        assert (wave[0], wave[-1]) == (200.0, 600.0)
        frequency = data["stage1_valid_wavenumber_m_inv"]
        assert len(frequency) == 53334 and np.all(np.diff(frequency) > 0)
        np.testing.assert_array_equal(wave[data["stage1_valid_wavelength_index"]], 1e9 / frequency)
        dc = data["port_dc_uW_per_nm"]
        np.testing.assert_array_equal(data["port_arm_dc_uW_per_nm"].sum(axis=-2), dc)
        envelope = data["port_modulation_2sqrt_uW_per_nm"]
        assert np.all(np.abs(data["port_interference_cross_uW_per_nm"]) <= envelope + 1e-14)
        assert np.all(envelope <= dc + 1e-14)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["snapshot", "seal", "verify"])
    parser.add_argument("before", type=Path, nargs="?")
    args = parser.parse_args()
    if args.mode != "verify" and args.before is None:
        parser.error("snapshot and seal require the same external snapshot path")
    current = frozen_inventory()
    if args.mode == "snapshot":
        write(args.before, current)
        print(f"Snapshotted {len(current)} files")
        return
    if args.mode == "seal":
        check_equal(read(args.before), current, "Frozen before/after")
        published = read(V2 / "design_verification_manifest.json")
        manifest = {
            "schema_version": 3,
            "hash_algorithm": "SHA-256",
            "self_excluded": MANIFEST.relative_to(ROOT).as_posix(),
            "frozen_before_after_match": True,
            "frozen_file_count": len(current),
            "published_v2_files_verified": len(published["files"]),
            "frozen_inputs": current,
            "v3_files": output_inventory(),
            "self_checks": read(WORKPOINT)["self_checks"],
        }
        write(MANIFEST, manifest)
    manifest = read(MANIFEST)
    check_equal(manifest["frozen_inputs"], current, "Frozen verification")
    check_equal(manifest["v3_files"], output_inventory(), "V3 verification")
    verify_spectral_contract(read(WORKPOINT)["spectral_transfer"])
    print(f"Verified {len(current)} frozen files, {manifest['published_v2_files_verified']} "
          f"published v2 files, and {len(manifest['v3_files'])} v3 files")


if __name__ == "__main__":
    main()
