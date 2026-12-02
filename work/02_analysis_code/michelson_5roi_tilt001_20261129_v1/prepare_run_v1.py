"""Freeze a 0.01 degree five-ROI payload; does not connect to or start a GPU."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = Path("work/04_results_and_datasets")
CODE = Path("work/02_analysis_code/michelson_5roi_gpu_20261125_v1")
RUN = RESULTS / "michelson_5roi_tilt001_20261129_v1/preflight_01"
PREVIOUS = RESULTS / "michelson_5roi_gpu_20261125_v1"
UPSTREAM = RESULTS / "oap_corrected_fullband_inverse_20261021_v1"
BUNDLE = UPSTREAM / "bundle"
GEOMETRY = RESULTS / "michelson_5roi_20261124_v1"
GPU_ENTRIES = {
    "run_jones_v3.sh": "gpu_jones_v3.py",
    "run_wave_worker_v3.sh": "gpu_wave_worker_v3.py",
    "run_recovery_gpu_control_v1.sh": "fullband_recovery_gpu_control_v1.py",
    "run_fullband_recovery_v1.sh": "fullband_recovery_gpu_v2.py",
    "run_grid_4x8x_v1.sh": "fullband_recovery_grid_4x8x_v1.py",
    "run_export_raw_spectrum_v1.sh": "export_raw_spectrum_gpu_v1.py",
}
CODE_FILES = set(GPU_ENTRIES.values()) | {
    "gpu_numerics_new_instance_v1.py", "gpu_production_controller_v1.py",
    "gpu_zoom_v1.py", "p0_operator_gpu_v2.py", "fast_relay_operator_gpu_v4.py",
    "cpu_aggregate_node_v1.py", "cpu_batch_aggregate_v1.py",
    "postproduction_dependency_v7.py", "spectrum_core_v2.py",
    "fullband_recovery_cpu_control_v2.py", "compare_recovery_backends_v1.py",
    "plot_recovery_svg_v1.py", "evaluate_quality_v1.py",
    "guard_filon_correction_v1.py",
}
GEOMETRY_FILES = (
    "return_geometry_03/geometry.json", "p0_support_scan_02/report.json",
    "unified_geometry_02/geometry.json", "folded_layout_02/layout.json",
    "folded_plate_mapping_02/mapping.json",
)

def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")

def change_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one anchor: {old[:100]}")
    return text.replace(old, new, 1)

def case_worker(text):
    # Preserve the complex fields and the existing numerical support.
    marker = "  def evaluate(tick):"
    probe = (
        "  angular_mask=relay.qz**2<1-.006**2\n"
        "  def angular_fraction(field):\n"
        "   power=cp.sum(abs(cp.fft.fft2(field,axes=(-2,-1)))**2,axis=0)\n"
        "   return float(cp.sum(power[angular_mask])/cp.maximum(cp.sum(power),1e-300))\n"
        "  angular={'sample':angular_fraction(sample_p0),'pec':angular_fraction(refE)}\n"
    )
    text = change_once(text, marker, probe + marker)
    return change_once(text, "'p0_edge_E2_fraction':edgefrac,",
                       "'p0_edge_E2_fraction':edgefrac,'p0_outside_q006_fraction':angular,")

def prepare():
    old = load(ROOT / PREVIOUS / "freeze_01/manifest.json")
    integrity = load(ROOT / PREVIOUS / "final_integrity_04/manifest.json")["files"]
    old_config = ROOT / BUNDLE / "code/config.json"
    config = load(old_config)
    if [config["case"][k] for k in ("beta_x_deg", "beta_y_deg")] != [0.0008, 0.0006]:
        raise ValueError("Baseline wedge no longer matches the approved direction")
    config["case"].update(beta_x_deg=0.008, beta_y_deg=0.006)
    old_fixed = {row["path"]: row["sha256"] for row in old["cpu_and_configuration"]}
    fields = old["fields"]
    if len(fields) != 93 or len({row["wavelength_nm"] for row in fields}) != 93:
        raise ValueError("Expected 93 distinct frozen wavelengths")
    items = {}
    def add(target, source=None, required_sha=None):
        source = target if source is None else source
        target, source = Path(target), Path(source)
        path = ROOT / source
        digest = sha(path)
        if required_sha is not None and required_sha != digest:
            raise ValueError(f"Baseline SHA-256 mismatch: {source}")
        if target.as_posix() in items:
            raise ValueError(f"Duplicate payload path: {target}")
        items[target.as_posix()] = {"source": source.as_posix(), "sha256": digest,
                                    "bytes": path.stat().st_size}

    for row in fields:
        meta = load(ROOT / row["metadata"]["path"])
        if (meta["sha256"] != row["field"]["sha256"]
            or meta["file"] != Path(row["field"]["path"]).name
            or meta["wavelength_nm"] != row["wavelength_nm"]
            or len({p["id"] for p in meta["source_tables"]["5"]}) != 25):
            raise ValueError(f"Invalid frozen field record at {row['wavelength_nm']}")
        for key in ("field", "metadata"):
            entry = row[key]
            add(entry["path"], required_sha=entry["sha256"])
    for rel in (*[GEOMETRY / s for s in GEOMETRY_FILES],
                UPSTREAM / "data/instrument.npz", UPSTREAM / "data/instrument.json",
                BUNDLE / "code/model.py"):
        add(rel, required_sha=old_fixed[rel.as_posix()])
    for name, digest in old_fixed.items():
        if name.startswith(f"{BUNDLE.as_posix()}/frozen_snapshot/"):
            add(name, required_sha=digest)
    if sha(old_config) != old_fixed[(BUNDLE / "code/config.json").as_posix()]:
        raise ValueError("Baseline configuration SHA-256 mismatch")
    for filename in sorted(CODE_FILES):
        absname = (CODE / filename).as_posix()
        if filename == "guard_filon_correction_v1.py":
            add(CODE / filename)
            continue
        if absname not in integrity:
            raise ValueError(f"Missing production baseline hash: {filename}")
        add(CODE / filename, required_sha=integrity[absname]["sha256"])

    output = ROOT / RUN
    output.mkdir(parents=True, exist_ok=False)
    overrides = output / "overrides"
    overrides.mkdir()
    write_json(overrides / "config.json", config)
    def override(target, filename, text):
        key = Path(target).as_posix()
        items.pop(key, None)
        path = overrides / filename
        path.write_text(text, encoding="utf-8", newline="\n")
        add(target, path.relative_to(ROOT))

    add(BUNDLE / "code/config.json", RUN / "overrides/config.json")
    for wrapper, entry in GPU_ENTRIES.items():
        script = ('#!/usr/bin/env bash\nset -euo pipefail\n'
                  'cd "${PROJECT_ROOT:?}"\n'
                  f'exec "${{FTS_GPU_PYTHON:?}}" -B -u "{CODE.as_posix()}/{entry}" "$@"\n')
        override(CODE / wrapper, wrapper, script)

    original = (ROOT / CODE / "gpu_wave_worker_v3.py").read_text(encoding="utf-8")
    override(CODE / "gpu_wave_worker_v3.py", "gpu_wave_worker_v3.py", case_worker(original))
    filon = (ROOT / CODE / "guard_filon_correction_v1.py").read_text(encoding="utf-8")
    filon = change_once(filon, "R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';F=R/'postproduction_final_01';NODES=R/'collected_production_01/nodes';O=R/'guard_filon_correction_01'",
                        "R=ROOT/'output';F=R/'postproduction_dependency_01';NODES=R/'aggregate_cpu_fullband_01';O=R/'guard_filon_correction_01'")
    override(CODE / "guard_filon_correction_v1.py", "guard_filon_correction_v1.py", filon)
    for name in ("run_payload_v1.sh", "audit_pilot_v1.py"):
        add(name, (HERE / name).relative_to(ROOT))
    sums = output / "payload.sha256"
    sums.write_text("".join(f"{v['sha256']}  {k}\n" for k, v in sorted(items.items())),
                    encoding="utf-8", newline="\n")
    add("payload.sha256", sums.relative_to(ROOT))
    manifest = {"run_id": "michelson_5roi_tilt001_20261129_v1",
                "case": config["case"], "unchanged_case_source_sha256": sha(old_config),
                "support_node_count": len(fields), "source_positions_per_node": 25,
                "polarizations_per_position": 2, "coherent_paths": 13,
                "files": dict(sorted(items.items())), "file_count": len(items),
                "payload_bytes": sum(v["bytes"] for v in items.values())}
    write_json(output / "manifest.json", manifest)
    print(json.dumps({k: v for k, v in manifest.items() if k != "files"}))

def verified_files(manifest):
    for name, entry in manifest["files"].items():
        target = PurePosixPath(name)
        source = (ROOT / entry["source"]).resolve()
        if target.is_absolute() or ".." in target.parts or not source.is_relative_to(ROOT):
            raise ValueError(f"Unsafe payload entry: {name}")
        if source.stat().st_size != entry["bytes"] or sha(source) != entry["sha256"]:
            raise ValueError(f"Payload bytes changed: {name}")
        yield name, source

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("prepare", "verify", "archive"))
    p.add_argument("--archive", type=Path)
    args = p.parse_args()
    if args.mode == "prepare":
        prepare()
        return
    manifest = load(ROOT / RUN / "manifest.json")
    files = list(verified_files(manifest))
    if args.mode == "archive":
        if args.archive is None:
            p.error("archive mode requires --archive PATH")
        with args.archive.open("xb") as f, tarfile.open(fileobj=f, mode="w|") as package:
            for name, source in files:
                package.add(source, arcname=name, recursive=False)
    print(f"Verified {len(files)} payload files ({manifest['payload_bytes']} bytes)")

if __name__ == "__main__":
    main()
