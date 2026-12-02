"""V18 GPU inversion for 50 formal combined-in-spec StackRT realizations."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import numpy as np
import tmm_joint_inversion_v12 as v12
from v10_gpu.backend.v10_source import load_v10_module, source_sha256
from v10_gpu.phase5_runner import resident_array_identity
from v12_optimizer.fixed_angle_gpu import run_gpu_global, run_gpu_local
from v16_optimizer.band_runner import append_jsonl, compact_selected, dataset_bundle_hash, finite_stats, load_v15_fit_input, safe
from v16_optimizer.eq99x_spectrometer import Eq99xCupyStrictSpectrometerBackend, Eq99xNumpyStrictSpectrometerBackend
from v16_optimizer.information import signal_jacobian_normalized_solver, whitened_information_metrics
from v18_optimizer.noise_covariance import estimate_diagonal_sigma

VERSION="v18_combined_in_spec_gpu_50"
EXPECTED_V10="d0c5076deef971a3cce169220e37072fa8dd61a24f6a21401707f6150474b321"
START_NM,STOP_NM,POINTS=200.0,600.0,20001
ANGLE_SIGMA_DEG=0.01
EXPECTED_PROFILE={
    "n_real_sigma_rel":0.0005,"k_sigma_rel":0.01,"angle_max_deg":0.01,
    "source_center_drift_max_nm":0.02,"source_power_curve_peak_rel":0.003,
    "axis_offset_max_nm":0.003,"axis_scale_max_ppm":10.0,"thermal_drift_max_nm":0.003,
    "calibration_residual_max_nm":0.018,"detector_noise_multiplier":1.5,
}


def scalar(data,key,default=None):
    return np.asarray(data[key]).item() if key in data else default


def sha256(path:Path)->str:
    digest=hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda:handle.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()


def metadata(path:Path)->dict[str,Any]:
    with np.load(path,allow_pickle=False) as data:
        audit=json.loads(str(scalar(data,"noise_realization_json","{}")))
        return {
            "realization_index":int(scalar(data,"realization_index")),"data_seed":int(scalar(data,"random_seed")),
            "true_angle_deg":float(scalar(data,"true_reflector_angle_deg")),"measured_angle_deg":float(scalar(data,"measured_reflector_angle_deg")),
            "angle_measurement_error_deg":float(scalar(data,"angle_measurement_error_deg")),"angle_measurement_sigma_deg":float(scalar(data,"angle_measurement_sigma_deg")),
            "profile":audit.get("profile",{}),"amplitude_fraction_range":audit.get("amplitude_fraction_range"),
            "axis_error_max_abs_nm":float(scalar(data,"spectrometer_axis_error_max_abs_nm")),
            "calibration_residual_peak_nm":float(audit.get("calibration_residual_peak_nm",math.nan)),
            "detector_noise_multiplier":float(audit.get("detector_noise_multiplier",math.nan)),
        }


def validate_input(path:Path,expected_true_angle_deg:float|None=None)->dict[str,Any]:
    meta=metadata(path)
    with np.load(path,allow_pickle=False) as data:
        axis=np.asarray(data["reported_wavelengths_nm"],dtype=np.float64)
        if axis.shape!=(POINTS,) or axis[0]!=START_NM or axis[-1]!=STOP_NM or np.any(np.diff(axis)<=0):
            raise RuntimeError(f"bad 200-600 nm axis: {path.name}")
        if str(scalar(data,"generator_version"))!="main_v15" or str(scalar(data,"optical_backend"))!="api":
            raise RuntimeError(f"bad StackRT provenance: {path.name}")
        if str(scalar(data,"noise_case"))!="combined_in_spec" or str(scalar(data,"noise_level"))!="in_spec":
            raise RuntimeError(f"not combined_in_spec: {path.name}")
        if str(scalar(data,"v18_version"))!="v18_combined_in_spec_stackrt_50" or str(scalar(data,"v18_dataset_role"))!="combined_in_spec":
            raise RuntimeError(f"bad V18 contract: {path.name}")
        config=json.loads(str(scalar(data,"config_json")))
        if config.get("SOURCE_MODEL")!="eq99x_digitized_peak_normalized" or not config.get("EQ99X_SOURCE_CSV_SHA256"):
            raise RuntimeError(f"bad EQ-99X config: {path.name}")
    r=meta["realization_index"]
    if not 0<=r<50 or meta["data_seed"]!=57260831+r:
        raise RuntimeError(f"bad paired seed: {path.name}")
    if expected_true_angle_deg is None:
        angle_ok=0.1<=meta["true_angle_deg"]<=0.2
    else:
        angle_ok=np.isclose(meta["true_angle_deg"],expected_true_angle_deg,rtol=0.0,atol=1e-12)
    if not angle_ok:
        raise RuntimeError(f"bad true angle: {path.name}")
    if not np.isclose(meta["angle_measurement_sigma_deg"],ANGLE_SIGMA_DEG,rtol=0,atol=1e-15):
        raise RuntimeError(f"bad angle sigma: {path.name}")
    if meta["amplitude_fraction_range"]!=[0.8,1.0]:
        raise RuntimeError(f"bad in_spec amplitude range: {path.name}")
    if set(meta["profile"])!=set(EXPECTED_PROFILE):
        raise RuntimeError(f"bad profile keys: {path.name}")
    for key,value in EXPECTED_PROFILE.items():
        if not np.isclose(float(meta["profile"][key]),value,rtol=0,atol=1e-18):
            raise RuntimeError(f"bad profile {key}: {path.name}")
    return meta


def validate_calibration(root:Path)->dict:
    manifest_path=root/"multiframe_manifest.json"
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("overall")!="PASS" or manifest.get("noise_case")!="detector_in_spec" or manifest.get("group_count")!=10 or manifest.get("frames_per_group")!=16:
        raise RuntimeError("bad V18 detector calibration manifest")
    paths=sorted(root.glob("multiframe_g*.npz"))
    if len(paths)!=10: raise RuntimeError(f"expected 10 calibration groups, got {len(paths)}")
    for path in paths:
        with np.load(path,allow_pickle=False) as data:
            axis=np.asarray(data["reported_wavelengths_nm"],dtype=np.float64)
            if axis.shape!=(POINTS,) or axis[0]!=START_NM or axis[-1]!=STOP_NM or int(scalar(data,"multiframe_count"))!=16:
                raise RuntimeError(f"bad calibration group: {path.name}")
            if str(scalar(data,"noise_case"))!="detector_in_spec":
                raise RuntimeError(f"bad calibration noise case: {path.name}")
    return {"manifest":manifest,"manifest_sha256":sha256(manifest_path),"files":[{"filename":p.name,"sha256":sha256(p),"bytes":p.stat().st_size} for p in paths]}


def aggregate(rows):
    metrics=("Air_error_nm","absolute_Air_error_nm","film_MAE_nm","exact_RMSE","sigma_min_Jw","condition_number_Jw","log10_det_JwT_Jw","axis_error_max_abs_nm","calibration_residual_peak_nm")
    result={key:finite_stats(row[key] for row in rows) for key in metrics}
    air=np.asarray([row["Air_error_nm"] for row in rows],dtype=np.float64)
    result.update({
        "Air_bias_nm":float(np.mean(air)),"Air_RMSE_nm":float(np.sqrt(np.mean(air*air))),
        "boundary_hit_rate":float(np.mean([bool(row["boundary_hits"]) for row in rows])),
        "terminated_rate":float(np.mean([bool(row["success"]) and int(row["status"])>0 for row in rows])),
    })
    return result


def parse_args():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir",type=Path,required=True);parser.add_argument("--noise-calibration-dir",type=Path,required=True)
    parser.add_argument("--output-dir",type=Path,required=True);parser.add_argument("--machine",type=Path)
    parser.add_argument("--count",type=int,default=50);parser.add_argument("--require-production-count",action="store_true")
    parser.add_argument("--global-maxiter",type=int,default=40);parser.add_argument("--max-nfev",type=int,default=600)
    parser.add_argument("--expected-true-angle-deg",type=float,default=None)
    parser.add_argument("--angle-source",choices=("measured","oracle_true"),default="measured")
    return parser.parse_args()


def main():
    args=parse_args()
    if source_sha256()!=EXPECTED_V10: raise RuntimeError("formal V10 source changed")
    if args.require_production_count and args.count!=50: raise ValueError("V18 production count must be 50")
    root=args.input_dir.resolve(); all_paths=sorted(root.glob("static_spectrum_combined_in_spec_r*.npz"),key=lambda p:p.name)
    if len(all_paths)!=50: raise RuntimeError(f"expected complete 50-file V18 dataset, got {len(all_paths)}")
    paths=all_paths[:args.count]
    if len(paths)!=args.count: raise RuntimeError(f"requested {args.count}, got {len(paths)}")
    if args.expected_true_angle_deg is not None and (not np.isfinite(args.expected_true_angle_deg) or not 0.0<=args.expected_true_angle_deg<90.0):
        raise ValueError("expected true angle must lie in [0, 90) deg")
    metas={path:validate_input(path,args.expected_true_angle_deg) for path in paths}
    if args.count==50 and {m["realization_index"] for m in metas.values()}!=set(range(50)):
        raise RuntimeError("V18 realization matrix incomplete")
    source_bundle,source_rows=dataset_bundle_hash(paths)
    calibration_audit=validate_calibration(args.noise_calibration_dir.resolve())
    covariance=estimate_diagonal_sigma(args.noise_calibration_dir.resolve())
    cov_axis=np.asarray(covariance["wavelengths_nm"],dtype=np.float64)
    mask=(cov_axis>=START_NM)&(cov_axis<=STOP_NM);sigma=np.asarray(covariance["sigma"],dtype=np.float64)[mask]
    config=v12.FitConfig(
        input_dir=str(root),wavelength_min_nm=START_NM,wavelength_max_nm=STOP_NM,
        global_forward_model="full_ils",global_popsize=8,global_maxiter=args.global_maxiter,
        multistarts=8,max_nfev=args.max_nfev,local_gtol=1e-5,workers=1,random_seed=20260907,
        loss="soft_l1",boundary_margin_fraction=0.02,boundary_penalty_weight=0.05,spectrum_equivalence_rtol=1e-3,
    )
    first=load_v15_fit_input(paths[0],config);selected_nm=np.asarray(first["wavelengths_um"])*1000.0
    if sigma.shape!=selected_nm.shape or not np.allclose(cov_axis[mask],selected_nm,rtol=0,atol=1e-10):
        raise RuntimeError("in_spec covariance axis mismatch")
    gpu=Eq99xCupyStrictSpectrometerBackend(first["wavelengths_um"],first["generator_config"],first["metadata"]["internal_wavelength_margin_nm"])
    cpu=Eq99xNumpyStrictSpectrometerBackend(first["wavelengths_um"],first["generator_config"],first["metadata"]["internal_wavelength_margin_nm"])
    resident_before=resident_array_identity(gpu);v10=load_v10_module();population_size=config.global_popsize*len(v12.FREE_PARAMS)
    output=args.output_dir.resolve();output.mkdir(parents=True,exist_ok=False);progress=output/"v18_combined_in_spec_progress.jsonl"
    rows=[];started=time.perf_counter()
    for index,path in enumerate(paths,1):
        case_started=time.perf_counter();meta=metas[path];measurement=load_v15_fit_input(path,config)
        raw_measured_angle_deg=float(measurement["fixed_angle_deg"])
        if args.angle_source=="oracle_true":
            measurement={**measurement,"fixed_angle_deg":float(meta["true_angle_deg"])}
        fit_angle_deg=float(measurement["fixed_angle_deg"])
        if not np.array_equal(measurement["wavelengths_um"],first["wavelengths_um"]): raise RuntimeError(f"wavelength contract changed: {path.name}")
        seed=int(config.random_seed+meta["realization_index"]*1009);case_config=v12.FitConfig(**{**asdict(config),"random_seed":seed})
        population=v12.latin_hypercube_population(seed,population_size)
        _,de_result,candidates,global_profile=run_gpu_global(v10,measurement,case_config,population,gpu)
        differential=global_profile["differential_evolution"]
        if differential["min_batch_size"]!=population_size or differential["max_batch_size"]!=population_size or differential["candidate_evaluations"]!=int(de_result.nfev)*population_size:
            raise RuntimeError(f"global batch contract failed: {path.name}")
        local=run_gpu_local(v10,measurement,case_config,candidates,gpu,cpu);local.pop("prediction")
        selected=compact_selected(local["selected"])
        signal_jacobian,jac_audit=signal_jacobian_normalized_solver(gpu,local["free_parameters"],measurement["fixed_angle_deg"])
        information=whitened_information_metrics(signal_jacobian,sigma)
        truth,_=v12.load_evaluation_truth(path);errors=v12.scientific_errors(local["full_parameters"],truth);boundary=selected["boundary"]
        row={
            "index":index,"filename":path.name,"noise_case":"combined_in_spec","noise_level":"in_spec","realization_index":meta["realization_index"],
            "data_seed":meta["data_seed"],"optimizer_seed":seed,"true_angle_deg":meta["true_angle_deg"],"measured_angle_deg":raw_measured_angle_deg,"fit_angle_deg":fit_angle_deg,"angle_source":args.angle_source,
            "angle_measurement_error_deg":meta["angle_measurement_error_deg"],"angle_measurement_sigma_deg":meta["angle_measurement_sigma_deg"],
            "Air_error_nm":errors["Air_error_nm"],"absolute_Air_error_nm":errors["absolute_Air_error_nm"],"film_MAE_nm":errors["film_MAE_nm"],
            "exact_RMSE":local["exact_rmse"],"axis_error_max_abs_nm":meta["axis_error_max_abs_nm"],"calibration_residual_peak_nm":meta["calibration_residual_peak_nm"],
            "detector_noise_multiplier":meta["detector_noise_multiplier"],"boundary_hits":";".join(boundary["boundary_hits"]),"near_boundary":";".join(boundary["near_boundary"]),
            "success":selected["success"],"status":selected["status"],"quality_class":selected["quality_class"],
            "sigma_min_Jw":information["raw_information"]["smallest_singular_value"],"condition_number_Jw":information["raw_information"]["condition_number"],
            "log10_det_JwT_Jw":information["raw_information"]["fisher_log10_determinant"],"free_parameters":local["free_parameters"],"selected":selected,
            "global_runtime_s":global_profile["totals"]["total_global_runtime_s"],"local_runtime_s":local["runtime_s"],"case_runtime_s":time.perf_counter()-case_started,
            "closure_rmse":local["closure"]["rmse"],"closure_max_abs":local["closure"]["max_abs"],"closure_pass":local["closure"]["pass"],
            "global_profile":global_profile,"local_cache":local["cache"],"information":information,"jacobian_audit":jac_audit,
        }
        rows.append(row);append_jsonl(progress,row)
        print(f"[{index}/{args.count}] r={meta['realization_index']} Air={row['absolute_Air_error_nm']:.6g}nm film={row['film_MAE_nm']:.6g}nm",flush=True)
    elapsed=time.perf_counter()-started;resident_after=resident_array_identity(gpu)
    summary={
        "processed":len(rows),"terminated":sum(bool(r["success"]) and int(r["status"])>0 for r in rows),"closure_passed":sum(bool(r["closure_pass"]) for r in rows),
        "resident_reused":resident_before==resident_after,"runtime_s":elapsed,"global_runtime_s":float(sum(r["global_runtime_s"] for r in rows)),
        "local_runtime_s":float(sum(r["local_runtime_s"] for r in rows)),"throughput_cases_per_min":len(rows)/elapsed*60.0,
        "population_size":population_size,"fresh_population_case_count":len(rows),"peak_gpu_memory_gib":int(gpu.memory_stats().get("memory_pool_total_bytes",0))/1024**3,
    }
    passed=len(rows)==args.count and summary["terminated"]==args.count and summary["closure_passed"]==args.count and summary["resident_reused"]
    report={
        "version":VERSION,"overall":"PASS" if passed else "FAIL","created_utc":datetime.now(timezone.utc).isoformat(),
        "configuration":{**asdict(config),"effective_band_nm":[START_NM,STOP_NM],"output_sampling_nm":0.02,"source_model":"digitized EQ-99X","noise_case":"combined_in_spec","noise_level":"in_spec","profile":EXPECTED_PROFILE,"amplitude_fraction_range":[0.8,1.0],"angle_mode":"fixed independent measurement" if args.angle_source=="measured" else "oracle true angle diagnostic","angle_source":args.angle_source,"true_angle_range_deg":[0.1,0.2] if args.expected_true_angle_deg is None else [args.expected_true_angle_deg,args.expected_true_angle_deg],"expected_true_angle_deg":args.expected_true_angle_deg,"angle_sigma_deg":ANGLE_SIGMA_DEG,"vectorized":True,"updating":"deferred","angle_MAP":False},
        "summary":summary,"aggregates":aggregate(rows),"source_bundle_sha256":source_bundle,"source_files":source_rows,
        "noise_covariance_audit":covariance["audit"],"calibration_bundle_audit":calibration_audit,
        "machine":json.loads(args.machine.read_text(encoding="utf-8")) if args.machine and args.machine.is_file() else None,
        "cases":rows,"scope_guard":f"V18 single-angle 200-600 nm combined_in_spec; 50 paired realizations; angle_source={args.angle_source}; oracle truth is used only when explicitly requested for angle diagnostic; five fitted thickness parameters; strict GPU full ILS; in_spec detector covariance; no wavelength nuisance.",
    }
    (output/"v18_combined_in_spec_results.json").write_text(json.dumps(safe(report),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    fields=["index","filename","noise_case","noise_level","realization_index","data_seed","optimizer_seed","true_angle_deg","measured_angle_deg","fit_angle_deg","angle_source","angle_measurement_error_deg","angle_measurement_sigma_deg","Air_error_nm","absolute_Air_error_nm","film_MAE_nm","exact_RMSE","axis_error_max_abs_nm","calibration_residual_peak_nm","detector_noise_multiplier","boundary_hits","near_boundary","success","status","quality_class","sigma_min_Jw","condition_number_Jw","log10_det_JwT_Jw","global_runtime_s","local_runtime_s","case_runtime_s","closure_rmse","closure_max_abs","closure_pass"]
    with (output/"v18_combined_in_spec_table.csv").open("w",encoding="utf-8-sig",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=fields);writer.writeheader();writer.writerows({key:r.get(key) for key in fields} for r in rows)
    agg=report["aggregates"]
    lines=["# V18 combined in-spec 50-realization GPU inversion","",f"- Overall: **{report['overall']}**",f"- Cases / terminated / closure: {len(rows)} / {summary['terminated']} / {summary['closure_passed']}",f"- Runtime: {elapsed:.3f} s",f"- Air absolute error mean / median / P95 / max: {agg['absolute_Air_error_nm']['mean']:.6g} / {agg['absolute_Air_error_nm']['median']:.6g} / {agg['absolute_Air_error_nm']['p95']:.6g} / {agg['absolute_Air_error_nm']['max']:.6g} nm",f"- Air bias / RMSE: {agg['Air_bias_nm']:.6g} / {agg['Air_RMSE_nm']:.6g} nm",f"- Film MAE mean / median / P95: {agg['film_MAE_nm']['mean']:.6g} / {agg['film_MAE_nm']['median']:.6g} / {agg['film_MAE_nm']['p95']:.6g} nm",f"- Boundary-hit rate: {agg['boundary_hit_rate']:.6g}",""]
    (output/"v18_combined_in_spec_summary.md").write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps({"overall":report["overall"],"processed":len(rows),"runtime_s":elapsed},indent=2))
    if not passed: raise SystemExit(2)

if __name__=="__main__":main()
