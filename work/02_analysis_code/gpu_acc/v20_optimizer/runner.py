"""Run blind V20 marginalized inversion over an independent residual pool."""
from __future__ import annotations
import argparse,csv,hashlib,json,time
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import tmm_joint_inversion_v12 as v12
from v10_gpu.backend.v10_source import source_sha256
from v10_gpu.phase5_runner import resident_array_identity
from v16_optimizer.band_runner import append_jsonl,dataset_bundle_hash,finite_stats,load_v15_fit_input,safe
from v18_optimizer.combined_in_spec_runner import START_NM,STOP_NM,POINTS,EXPECTED_PROFILE
from v19_optimizer.wavelength_profile_backend import CupyWavelengthProfileBackend,NumpyWavelengthProfileBackend
from .marginalized_optimizer import MarginalPoolEngine,fit_marginalized

VERSION="v20_independent_pool_marginalized_gpu"
EXPECTED_V10="d0c5076deef971a3cce169220e37072fa8dd61a24f6a21401707f6150474b321"
EXPECTED_POOL_HASH="ea5f35529c2c445fe0ae31905d01b3f9b152669a836699d392150eef2f97f20e"

def scalar(data,key,default=None):return np.asarray(data[key]).item() if key in data else default
def blind_validate(path):
    with np.load(path,allow_pickle=False) as d:
        axis=np.asarray(d["reported_wavelengths_nm"],dtype=np.float64)
        if axis.shape!=(POINTS,) or axis[0]!=START_NM or axis[-1]!=STOP_NM:raise RuntimeError(f"axis mismatch {path.name}")
        if str(scalar(d,"generator_version"))!="main_v15" or str(scalar(d,"noise_case"))!="combined_in_spec" or str(scalar(d,"noise_level"))!="in_spec":raise RuntimeError(f"dataset mismatch {path.name}")
        r=int(scalar(d,"realization_index"));seed=int(scalar(d,"random_seed"))
        if not 0<=r<50 or seed!=57260831+r:raise RuntimeError(f"realization contract mismatch {path.name}")
        config=json.loads(str(scalar(d,"config_json")))
        profile=json.loads(str(scalar(d,"noise_realization_json","{}"))).get("profile",{})
        if profile!=EXPECTED_PROFILE:raise RuntimeError(f"noise profile mismatch {path.name}")
    return {"realization_index":r,"data_seed":seed,"generator_config":config}
def load_pool(path,axis):
    with np.load(path,allow_pickle=False) as d:
        curves=np.asarray(d["nuisance_curves_nm"],dtype=np.float64);weights=np.asarray(d["nuisance_weights"],dtype=np.float64)
        pool_axis=np.asarray(d["reported_wavelengths_nm"],dtype=np.float64);seeds=np.asarray(d["nuisance_seeds"],dtype=np.int64)
        bundle=str(scalar(d,"pool_bundle_sha256"));before=bool(scalar(d,"pool_generated_before_oracle_audit"))
    actual=hashlib.sha256(np.ascontiguousarray(curves).tobytes()).hexdigest()
    if curves.shape!=(32,POINTS) or not np.allclose(pool_axis,axis,rtol=0.0,atol=1.0e-10) or actual!=bundle or bundle!=EXPECTED_POOL_HASH:raise RuntimeError("pool contract/hash mismatch")
    if not before or len(set(map(int,seeds)))!=32 or not np.isclose(weights.sum(),1):raise RuntimeError("pool provenance mismatch")
    return curves,weights,{"path":str(path.resolve()),"bundle_sha256":bundle,"count":len(curves),"seeds":seeds.tolist(),"weights":weights.tolist(),"generated_before_oracle_audit":before}
def aggregate(rows):
    keys=("Air_error_nm","absolute_Air_error_nm","film_MAE_nm","posterior_predictive_RMSE","map_component_RMSE","weighted_component_RMSE","marginal_nll","runtime_s","posterior_effective_sample_size","posterior_max_weight")
    result={k:finite_stats(r[k] for r in rows) for k in keys}
    result.update({"boundary_hit_rate":float(np.mean([bool(r["boundary_hits"]) for r in rows])),"near_boundary_rate":float(np.mean([bool(r["near_boundary"]) for r in rows])),
        "optimizer_success_rate":float(np.mean([bool(r["success"]) for r in rows])),"closure_pass_rate":float(np.mean([bool(r["closure"]["pass"]) for r in rows]))})
    return result
def args():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input-dir",type=Path,required=True);p.add_argument("--pool",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True);p.add_argument("--machine",type=Path);p.add_argument("--count",type=int,default=2);p.add_argument("--require-production-count",action="store_true")
    return p.parse_args()
def main():
    a=args()
    if source_sha256()!=EXPECTED_V10:raise RuntimeError("formal V10 source changed")
    if a.require_production_count and a.count!=50:raise ValueError("production count must be 50")
    paths=sorted(a.input_dir.resolve().glob("static_spectrum_combined_in_spec_r*.npz"))
    if len(paths)!=50:raise RuntimeError(f"expected 50 V18 files, got {len(paths)}")
    selected=paths[:a.count];metas={p:blind_validate(p) for p in selected};bundle,source_rows=dataset_bundle_hash(paths)
    config=v12.FitConfig(input_dir=str(a.input_dir.resolve()),wavelength_min_nm=200,wavelength_max_nm=600,global_forward_model="full_ils",
        global_popsize=8,global_maxiter=40,multistarts=8,max_nfev=600,local_gtol=1e-5,workers=1,random_seed=20260907,loss="soft_l1",
        boundary_margin_fraction=0.02,boundary_penalty_weight=0.05,spectrum_equivalence_rtol=1e-3)
    first=load_v15_fit_input(selected[0],config);axis=np.asarray(first["wavelengths_um"])*1000
    curves,weights,pool_audit=load_pool(a.pool.resolve(),axis)
    gpu=CupyWavelengthProfileBackend(first["wavelengths_um"],first["generator_config"],first["metadata"]["internal_wavelength_margin_nm"])
    cpu=NumpyWavelengthProfileBackend(first["wavelengths_um"],first["generator_config"],first["metadata"]["internal_wavelength_margin_nm"])
    engine=MarginalPoolEngine(gpu,curves,weights);resident_before=resident_array_identity(gpu);pool_before=engine.pool_identity()
    out=a.output_dir.resolve();out.mkdir(parents=True,exist_ok=False);progress=out/"v20_marginalized_progress.jsonl";rows=[];started=time.perf_counter()
    for index,path in enumerate(selected,1):
        case_started=time.perf_counter();measurement=load_v15_fit_input(path,config);meta=metas[path]
        seed=config.random_seed+meta["realization_index"]*1009;case_config=v12.FitConfig(**{**asdict(config),"random_seed":seed})
        fit=fit_marginalized(measurement,case_config,seed,engine,cpu)
        # Evaluation truth is loaded only after all optimization and candidate ranking for this realization.
        truth,_=v12.load_evaluation_truth(path);errors=v12.scientific_errors(fit["full_parameters"],truth);s=fit["selected"]
        row={"index":index,"filename":path.name,"realization_index":meta["realization_index"],"data_seed":meta["data_seed"],"optimizer_seed":seed,
            "Air_error_nm":errors["Air_error_nm"],"absolute_Air_error_nm":errors["absolute_Air_error_nm"],"film_MAE_nm":errors["film_MAE_nm"],
            "posterior_predictive_RMSE":fit["posterior_predictive_RMSE"],"map_component_RMSE":fit["map_component_RMSE"],"weighted_component_RMSE":fit["weighted_component_RMSE"],
            "marginal_nll":fit["marginal_nll"],"posterior_effective_sample_size":fit["posterior_effective_sample_size"],"posterior_max_weight":fit["posterior_max_weight"],
            "map_pool_index":fit["map_pool_index"],"boundary_hits":fit["boundary"]["boundary_hits"],"near_boundary":fit["boundary"]["near_boundary"],
            "success":s["success"],"status":s["status"],"quality_class":s["quality_class"],"closure":fit["closure"],"runtime_s":fit["runtime_s"],
            "global_runtime_s":fit["global_runtime_s"],"local_runtime_s":fit["local_runtime_s"],"free_parameters":fit["free_parameters"],"selected":s,"ranking":fit["ranking"],
            "population_size":fit["population_size"],"de_nit":fit["de_nit"],"de_nfev":fit["de_nfev"],"case_wall_s":time.perf_counter()-case_started}
        rows.append(row);append_jsonl(progress,row);print(f"[{index}/{len(selected)}] r={meta['realization_index']} Air={row['absolute_Air_error_nm']:.5g} film={row['film_MAE_nm']:.5g} ESS={row['posterior_effective_sample_size']:.3f} closure=PASS",flush=True)
    elapsed=time.perf_counter()-started;resident_after=resident_array_identity(gpu);pool_after=engine.pool_identity();agg=aggregate(rows)
    summary={"processed":len(rows),"optimizer_success":sum(bool(r["success"]) for r in rows),"closure_passed":sum(bool(r["closure"]["pass"]) for r in rows),
        "runtime_s":elapsed,"throughput_cases_per_min":len(rows)/elapsed*60,"global_runtime_s":sum(r["global_runtime_s"] for r in rows),"local_runtime_s":sum(r["local_runtime_s"] for r in rows),
        "resident_reused":resident_before==resident_after,"pool_resident_reused":pool_before==pool_after,"peak_gpu_memory_gib":gpu.memory_stats().get("memory_pool_total_bytes",0)/1024**3}
    passed=len(rows)==a.count and summary["optimizer_success"]==len(rows) and summary["closure_passed"]==len(rows) and summary["resident_reused"] and summary["pool_resident_reused"]
    report={"version":VERSION,"overall":"PASS" if passed else "FAIL","created_utc":datetime.now(timezone.utc).isoformat(),"configuration":{**asdict(config),
        "mode":"marginalized_nuisance","conditional_log_likelihood":"negative unchanged V18 soft_l1 robust spectral objective","pool_distribution":"external empirical V18-mechanism samples",
        "pool_count":32,"weights":"external uniform 1/32","pair_chunk_limit":256,"generator_modified":False,"oracle_curve_access_during_fit":False,
        "truth_loaded_after_fit_and_ranking":True,"local_solver":"L-BFGS-B scalar marginal NLL with GPU B=11 center-difference gradient"},
        "summary":summary,"aggregate":agg,"pool_audit":pool_audit,"engine_profile":engine.profile(),"source_bundle_sha256":bundle,"source_files":source_rows,
        "formal_v10_sha256":source_sha256(),"machine":json.loads(a.machine.read_text(encoding="utf-8")) if a.machine and a.machine.is_file() else None,"cases":rows,
        "scope_guard":"Independent fixed pool only; no realization oracle residual loaded before fit/ranking; unchanged V18 generator and strict wavelength-coordinate forward response."}
    (out/"v20_marginalized_results.json").write_text(json.dumps(safe(report),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    fields=["realization_index","filename","Air_error_nm","absolute_Air_error_nm","film_MAE_nm","posterior_predictive_RMSE","map_component_RMSE","weighted_component_RMSE","marginal_nll","posterior_effective_sample_size","posterior_max_weight","map_pool_index","boundary_hits","near_boundary","success","status","quality_class","runtime_s","global_runtime_s","local_runtime_s","closure_rmse","closure_max_abs","closure_pass"]
    with (out/"v20_marginalized_table.csv").open("w",encoding="utf-8-sig",newline="") as h:
        w=csv.DictWriter(h,fieldnames=fields);w.writeheader()
        for r in rows:w.writerow({**{k:r.get(k) for k in fields},"boundary_hits":";".join(r["boundary_hits"]),"near_boundary":";".join(r["near_boundary"]),"closure_rmse":r["closure"]["rmse"],"closure_max_abs":r["closure"]["max_abs"],"closure_pass":r["closure"]["pass"]})
    print(json.dumps({"overall":report["overall"],**summary},indent=2));
    if not passed:raise SystemExit(2)
if __name__=="__main__":main()
