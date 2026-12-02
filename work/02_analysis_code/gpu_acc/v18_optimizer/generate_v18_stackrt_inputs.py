"""Generate formal V18 combined-in-spec and detector-in-spec StackRT inputs."""
from __future__ import annotations
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

VERSION = "v18_combined_in_spec_stackrt_50"
START_NM, STOP_NM, SAMPLING_NM, POINTS = 200.0, 600.0, 0.02, 20001
REALIZATIONS = 50
CALIBRATION_GROUPS = 10
ANGLE_SIGMA_DEG = 0.01
SEED_BASE = 20260831
PAIRED_COMBINED_TYPICAL_INDEX = 37
DETECTOR_IN_SPEC_INDEX = 34


def sha256(path: Path) -> str:
    digest=hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()


def load_main_v15():
    source=Path(__file__).resolve().parents[3]/"01_simulation_models"/"01_Lumerical_Workflow"/"main_v15.py"
    spec=importlib.util.spec_from_file_location("_v18_main_v15",source)
    if spec is None or spec.loader is None:
        raise ImportError(source)
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    return module,source


def augment(path: Path, role: str, paired_seed: int, profile: dict) -> None:
    with np.load(path,allow_pickle=False) as data:
        payload={name:np.asarray(data[name]) for name in data.files}
        config=json.loads(str(data["config_json"]))
    payload.update({
        "v18_version":np.asarray(VERSION),
        "v18_dataset_role":np.asarray(role),
        "v18_profile_json":np.asarray(json.dumps(profile,sort_keys=True)),
        "paired_reference_noise_case":np.asarray("combined_typical" if role=="combined_in_spec" else "none"),
        "paired_reference_seed":np.asarray(paired_seed,dtype=np.int64),
        "eq99x_source_csv_sha256":np.asarray(config["EQ99X_SOURCE_CSV_SHA256"]),
    })
    temporary=path.with_name(path.stem+".v18tmp.npz")
    np.savez_compressed(temporary,**payload)
    os.replace(temporary,path)


def row(path: Path) -> dict:
    with np.load(path,allow_pickle=False) as data:
        audit=json.loads(str(data["noise_realization_json"]))
        axis=np.asarray(data["reported_wavelengths_nm"],dtype=np.float64)
        result={
            "filename":path.name,
            "sha256":sha256(path),
            "bytes":path.stat().st_size,
            "noise_case":str(data["noise_case"]),
            "noise_level":str(data["noise_level"]),
            "realization_index":int(data["realization_index"]),
            "random_seed":int(data["random_seed"]),
            "true_angle_deg":float(data["true_reflector_angle_deg"]),
            "measured_angle_deg":float(data["measured_reflector_angle_deg"]),
            "angle_measurement_sigma_deg":float(data["angle_measurement_sigma_deg"]),
            "axis_points":len(axis),
            "axis_start_nm":float(axis[0]),
            "axis_stop_nm":float(axis[-1]),
            "axis_error_max_abs_nm":float(data["spectrometer_axis_error_max_abs_nm"]),
            "calibration_residual_peak_nm":float(audit["calibration_residual_peak_nm"]),
            "v18_dataset_role":str(data["v18_dataset_role"]),
        }
    return result


def parse_args():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root",type=Path,required=True)
    parser.add_argument("--true-angle-deg",type=float,default=None)
    parser.add_argument("--combined-only",action="store_true")
    return parser.parse_args()


def main():
    args=parse_args()
    main_v15,source_path=load_main_v15()
    main_v15.configure_v15()
    main_v15.apply_wavelength_cli_overrides(argparse.Namespace(
        wavelength_start_nm=START_NM,wavelength_stop_nm=STOP_NM,output_sampling_nm=SAMPLING_NM
    ))
    main_v15.configure_v15()
    if args.true_angle_deg is not None:
        fixed_angle=float(args.true_angle_deg)
        if not np.isfinite(fixed_angle) or not 0.0 <= fixed_angle < 90.0:
            raise ValueError("true angle must be finite and lie in [0, 90) deg")
        angle_config=main_v15.V15_CONFIG["ANGLE_MEASUREMENT"]
        angle_config["NONCLEAN_SETPOINT_MIN_DEG"]=fixed_angle
        angle_config["NONCLEAN_SETPOINT_MAX_DEG"]=fixed_angle
        main_v15.configure_v15()
        expected_angle_range=(fixed_angle,fixed_angle)
    else:
        expected_angle_range=(0.1,0.2)
    kernel=main_v15._kernel
    expected_profile=dict(kernel.NOISE_LEVELS["in_spec"])
    if kernel.all_case_names().index("combined_in_spec") != 38:
        raise RuntimeError("combined_in_spec canonical index changed")
    if kernel.all_case_names().index("detector_in_spec") != DETECTOR_IN_SPEC_INDEX:
        raise RuntimeError("detector_in_spec canonical index changed")
    output=args.output_root.resolve()
    output.mkdir(parents=True,exist_ok=False)
    combined_dir=output/"combined_in_spec"
    detector_dir=output/"detector_in_spec_sources"
    combined_dir.mkdir(); detector_dir.mkdir()
    original_sigma=float(main_v15.V15_CONFIG["ANGLE_MEASUREMENT"]["STANDARD_UNCERTAINTY_DEG"])
    rows=[]; failures=[]
    try:
        main_v15.V15_CONFIG["ANGLE_MEASUREMENT"]["STANDARD_UNCERTAINTY_DEG"]=ANGLE_SIGMA_DEG
        main_v15.configure_v15()
        with kernel.OpticalSolver("api",output/"_stackrt_batch_bridge") as solver:
            combined_generator=main_v15.V15DatasetGenerator("api",combined_dir)
            for realization in range(REALIZATIONS):
                seed=SEED_BASE+PAIRED_COMBINED_TYPICAL_INDEX*1_000_000+realization
                try:
                    data,metadata=combined_generator.generate_one(solver,"combined_in_spec",realization,seed)
                    path=combined_generator.save_one(data)
                    augment(path,"combined_in_spec",seed,expected_profile)
                    rows.append(row(path))
                    print(f"[combined {realization+1}/{REALIZATIONS}] {path.name}",flush=True)
                except Exception as exc:
                    failures.append({"role":"combined_in_spec","realization":realization,"seed":seed,"error":f"{type(exc).__name__}: {exc}"})
                    raise
            if not args.combined_only:
                detector_generator=main_v15.V15DatasetGenerator("api",detector_dir)
                for group in range(CALIBRATION_GROUPS):
                    seed=SEED_BASE+DETECTOR_IN_SPEC_INDEX*1_000_000+group
                    try:
                        data,metadata=detector_generator.generate_one(solver,"detector_in_spec",group,seed)
                        path=detector_generator.save_one(data)
                        augment(path,"detector_in_spec_source",seed,expected_profile)
                        rows.append(row(path))
                        print(f"[detector {group+1}/{CALIBRATION_GROUPS}] {path.name}",flush=True)
                    except Exception as exc:
                        failures.append({"role":"detector_in_spec","realization":group,"seed":seed,"error":f"{type(exc).__name__}: {exc}"})
                        raise
    finally:
        main_v15.V15_CONFIG["ANGLE_MEASUREMENT"]["STANDARD_UNCERTAINTY_DEG"]=original_sigma
        main_v15.configure_v15()
    counts=Counter(item["v18_dataset_role"] for item in rows)
    expected_counts=Counter({"combined_in_spec":REALIZATIONS})
    if not args.combined_only:
        expected_counts["detector_in_spec_source"]=CALIBRATION_GROUPS
    if counts != expected_counts or failures:
        raise RuntimeError({"counts":counts,"expected_counts":expected_counts,"failures":failures})
    for item in rows:
        if item["noise_level"]!="in_spec" or item["axis_points"]!=POINTS or item["axis_start_nm"]!=START_NM or item["axis_stop_nm"]!=STOP_NM:
            raise RuntimeError(f"contract failure: {item}")
        if not (expected_angle_range[0]-1e-12<=item["true_angle_deg"]<=expected_angle_range[1]+1e-12) or not np.isclose(item["angle_measurement_sigma_deg"],ANGLE_SIGMA_DEG,rtol=0,atol=1e-15):
            raise RuntimeError(f"angle contract failure: {item}")
    with (output/"dataset_index.csv").open("w",encoding="utf-8-sig",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    manifest={
        "version":VERSION,"created_utc":datetime.now(timezone.utc).isoformat(),"overall":"PASS",
        "dataset_count":len(rows),"combined_realizations":REALIZATIONS,"calibration_source_groups":0 if args.combined_only else CALIBRATION_GROUPS,
        "noise_case":"combined_in_spec","noise_level":"in_spec","profile":expected_profile,
        "level_amplitude_fraction_range":list(kernel.LEVEL_AMPLITUDE_FRACTION_RANGE["in_spec"]),
        "wavelength_nm":[START_NM,STOP_NM],"sampling_nm":SAMPLING_NM,"points":POINTS,
        "source_model":"digitized EQ-99X source_shape_peak_normalized",
        "angle_mode":"fixed_independent_measurement","angle_sigma_deg":ANGLE_SIGMA_DEG,"true_angle_range_deg":list(expected_angle_range),"requested_true_angle_deg":args.true_angle_deg,
        "optical_backend":"Lumerical lumapi.FDTD.stackrt",
        "seed_policy":"combined_in_spec reuses V17 combined_typical seeds 57260831-57260880 for paired comparison; detector_in_spec uses canonical seeds 54260831-54260840",
        "main_v15":str(source_path),"main_v15_sha256":sha256(source_path),"kernel_main_v10_sha256":sha256(source_path.with_name("main_v10.py")),
        "failures":failures,
    }
    (output/"simulation_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"overall":"PASS","output":str(output),"counts":counts},default=dict,indent=2))

if __name__=="__main__":
    main()
