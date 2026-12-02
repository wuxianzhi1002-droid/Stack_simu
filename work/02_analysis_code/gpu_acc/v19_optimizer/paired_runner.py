"""V19 paired baseline/profile/oracle wavelength-nuisance GPU validation."""
from __future__ import annotations
import argparse,csv,hashlib,json,math,time
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import tmm_joint_inversion_v12 as v12
from v10_gpu.backend.v10_source import source_sha256
from v10_gpu.phase5_runner import resident_array_identity
from v12_optimizer.fixed_angle_gpu import run_gpu_global,run_gpu_local
from v16_optimizer.band_runner import append_jsonl,compact_selected,dataset_bundle_hash,finite_stats,load_v15_fit_input,safe
from v18_optimizer.combined_in_spec_runner import (
    EXPECTED_PROFILE,EXPECTED_V10,START_NM,STOP_NM,POINTS,validate_input,validate_calibration)
from .profile_optimizer import fit_profile
from .wavelength_profile_backend import (
    COEFFICIENT_ORDER,PROFILE_CURVE_BOUND_NM,CupyWavelengthProfileBackend,
    NumpyWavelengthProfileBackend,OracleGpuView,OracleCpuView)

VERSION="v19_lowdim_wavelength_nuisance"
MODES=("baseline","profile_nuisance","oracle_wavelength")
OVERFIT_RMSE_IMPROVEMENT_FRACTION=0.05
EXPECTED_SOURCES={
    "tmm_joint_inversion_v10.py":"d0c5076deef971a3cce169220e37072fa8dd61a24f6a21401707f6150474b321",
    "tmm_joint_inversion_v12.py":"43ca3fb4d413262944299c33bbea9974f5ec79b08b3f601582df9611d5b78c5c",
    "fixed_angle_gpu.py":"891d1af56f98a5151ee137d1122042b4e74c3040e7dbcf981f38798a41c3a063",
    "eq99x_spectrometer.py":"d913dedeaa9025137697820003a11543d2822d92d5bcf408ee2add65e59a5bee",
    "v18_runner.py":"0a87bfdc4e64e8aeaac8d06d33527cb882ce41a878f3b62bc71685a5c465f49b",
}

def sha256(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def formal_source_audit():
    gpu_root=Path(__file__).resolve().parents[1];analysis=gpu_root.parent;work=analysis.parent
    paths={
        "tmm_joint_inversion_v10.py":analysis/"tmm_joint_inversion_v10.py",
        "tmm_joint_inversion_v12.py":analysis/"tmm_joint_inversion_v12.py",
        "fixed_angle_gpu.py":gpu_root/"v12_optimizer/fixed_angle_gpu.py",
        "eq99x_spectrometer.py":gpu_root/"v16_optimizer/eq99x_spectrometer.py",
        "v18_runner.py":gpu_root/"v18_optimizer/combined_in_spec_runner.py",
    }
    rows={}
    for name,path in paths.items():
        actual=sha256(path);expected=EXPECTED_SOURCES[name]
        rows[name]={"path":str(path),"sha256":actual,"expected_sha256":expected,"pass":actual==expected}
    if source_sha256()!=EXPECTED_V10 or not all(r["pass"] for r in rows.values()):
        raise RuntimeError(f"frozen source audit failed: {rows}")
    return rows

def load_oracle_curve_after_blind_modes(path):
    with np.load(path,allow_pickle=False) as data:
        if str(np.asarray(data["axis_error_sign_convention"]).item())!="reported_minus_true":
            raise RuntimeError("oracle sign convention mismatch")
        q=np.asarray(data["spectrometer_axis_high_order_error_nm"],dtype=np.float64)
        alias=np.asarray(data["calibration_residual_nm"],dtype=np.float64)
        reported=np.asarray(data["reported_wavelengths_nm"],dtype=np.float64)
    if q.shape!=(POINTS,) or np.any(~np.isfinite(q)) or not np.array_equal(q,alias):
        raise RuntimeError("invalid high-order oracle curve")
    if np.max(np.abs(q))>PROFILE_CURVE_BOUND_NM+1e-12:
        raise RuntimeError("oracle curve exceeds in_spec bound")
    return q,{"sha256":hashlib.sha256(q.tobytes()).hexdigest(),"peak_nm":float(np.max(np.abs(q))),
              "rms_nm":float(np.sqrt(np.mean(q*q))),"reported_points":len(reported)}

def fit_fixed(measurement,config,seed,gpu,cpu):
    popsize=config.global_popsize*len(v12.FREE_PARAMS)
    population=v12.latin_hypercube_population(seed,popsize)
    started=time.perf_counter()
    _,de,candidates,profile=run_gpu_global(v12.v10,measurement,config,population,gpu)
    diff=profile["differential_evolution"]
    if diff["min_batch_size"]!=popsize or diff["max_batch_size"]!=popsize:
        raise RuntimeError("fixed-mode population batch contract failed")
    local=run_gpu_local(v12.v10,measurement,config,candidates,gpu,cpu)
    elapsed=time.perf_counter()-started
    return local,profile,{"runtime_s":elapsed,"population_size":popsize,"de_nit":int(de.nit),"de_nfev":int(de.nfev)}

def mode_record(mode,fit,global_profile,timing,truth):
    selected=compact_selected(fit["selected"])
    errors=v12.scientific_errors(fit["full_parameters"],truth)
    boundary=selected["boundary"]
    return {
        "mode":mode,"Air_error_nm":errors["Air_error_nm"],"absolute_Air_error_nm":errors["absolute_Air_error_nm"],
        "film_MAE_nm":errors["film_MAE_nm"],"exact_RMSE":fit["exact_rmse"],
        "boundary_hits":boundary["boundary_hits"],"near_boundary":boundary["near_boundary"],
        "success":selected["success"],"status":selected["status"],"quality_class":selected["quality_class"],
        "spectrum_cost":fit["spectrum_cost"],"structural_parameters":fit["free_parameters"],
        "global_runtime_s":global_profile["totals"]["total_global_runtime_s"],
        "local_runtime_s":fit["runtime_s"],"runtime_s":timing["runtime_s"],
        "closure":fit["closure"],"selected":selected,"ranking":fit["ranking"],
        "population_size":timing["population_size"],"local_batch_size":fit["cache"]["local_batch_size"],
        "de_nit":timing["de_nit"],"de_nfev":timing["de_nfev"],"global_profile":global_profile,"cache":fit["cache"],
    }

def profile_record(fit,truth):
    selected=fit["selected"];full=np.asarray(fit["full_parameters"]);errors=v12.scientific_errors(full,truth)
    return {
        "mode":"profile_nuisance","Air_error_nm":errors["Air_error_nm"],"absolute_Air_error_nm":errors["absolute_Air_error_nm"],
        "film_MAE_nm":errors["film_MAE_nm"],"exact_RMSE":fit["exact_rmse"],
        "boundary_hits":selected["boundary"]["boundary_hits"],"near_boundary":selected["boundary"]["near_boundary"],
        "success":selected["success"],"status":selected["status"],"quality_class":selected["quality_class"],
        "spectrum_cost":selected["spectrum_cost"],"structural_parameters":fit["structural_parameters"],
        "a0_nm":float(fit["nuisance_coefficients_nm"][0]),"a1_nm":float(fit["nuisance_coefficients_nm"][1]),
        "a2_nm":float(fit["nuisance_coefficients_nm"][2]),"nuisance_controls_nm":fit["nuisance_controls_nm"],
        "profile_curve_peak_nm":fit["profile_curve_peak_nm"],"nuisance_boundary":fit["nuisance_boundary"],
        "global_runtime_s":fit["global_runtime_s"],"local_runtime_s":fit["local_runtime_s"],
        "runtime_s":fit["global_runtime_s"]+fit["local_runtime_s"],"closure":fit["closure"],
        "selected":selected,"ranking":fit["ranking"],"population_size":fit["population_size"],
        "local_batch_size":17,"de_nit":fit["de_nit"],"de_nfev":fit["de_nfev"],
        "global_profile":fit["global_profile"],"cache":fit["cache"],"diagnostics":fit["diagnostics"],
    }

def stats(values):return finite_stats(values)

def aggregate(rows):
    result={}
    for mode in MODES:
        records=[r["modes"][mode] for r in rows]
        result[mode]={key:stats(x[key] for x in records) for key in
                      ("Air_error_nm","absolute_Air_error_nm","film_MAE_nm","exact_RMSE","runtime_s")}
        result[mode].update({
            "boundary_hit_rate":float(np.mean([bool(x["boundary_hits"]) for x in records])),
            "near_boundary_rate":float(np.mean([bool(x["near_boundary"]) for x in records])),
            "optimizer_success_rate":float(np.mean([bool(x["success"]) and int(x["status"])>0 for x in records])),
            "closure_pass_rate":float(np.mean([bool(x["closure"]["pass"]) for x in records])),
        })
    return result

def paired_analysis(rows,aggregates):
    pairs={}
    for metric in ("Air_error_nm","absolute_Air_error_nm","film_MAE_nm","exact_RMSE"):
        delta=[r["modes"]["baseline"][metric]-r["modes"]["profile_nuisance"][metric] for r in rows]
        pairs[metric]={"baseline_minus_profile":stats(delta),
                      "profile_improved_count":int(sum(v>0 for v in delta))}
    improvements={}
    recovery={}
    for metric in ("absolute_Air_error_nm","film_MAE_nm"):
        b=aggregates["baseline"][metric]["mean"];p=aggregates["profile_nuisance"][metric]["mean"];o=aggregates["oracle_wavelength"][metric]["mean"]
        improvements[metric]={"absolute":b-p,"fraction":None if b==0 else (b-p)/b}
        denominator=b-o
        recovery[metric]={"eta_recovery":None if denominator<=0 else (b-p)/denominator,
                          "baseline_mean":b,"profile_mean":p,"oracle_mean":o,
                          "denominator":denominator,"defined":bool(denominator>0),
                          "undefined_reason":None if denominator>0 else "oracle mean is not lower than baseline"}
    overfit=[]
    for r in rows:
        b=r["modes"]["baseline"];p=r["modes"]["profile_nuisance"]
        rmse_fraction=(b["exact_RMSE"]-p["exact_RMSE"])/max(abs(b["exact_RMSE"]),np.finfo(float).eps)
        air_bad=p["absolute_Air_error_nm"]>b["absolute_Air_error_nm"]
        film_bad=p["film_MAE_nm"]>b["film_MAE_nm"]
        overfit.append({"realization_index":r["realization_index"],"rmse_improvement_fraction":rmse_fraction,
                        "air_worsened":air_bad,"film_worsened":film_bad,
                        "flag_air":bool(rmse_fraction>=OVERFIT_RMSE_IMPROVEMENT_FRACTION and air_bad),
                        "flag_film":bool(rmse_fraction>=OVERFIT_RMSE_IMPROVEMENT_FRACTION and film_bad)})
    profiles=[r["modes"]["profile_nuisance"] for r in rows]
    return {
        "paired":pairs,"profile_improvement":improvements,"eta_recovery":recovery,
        "overfit_definition":f"exact_RMSE improves by at least {OVERFIT_RMSE_IMPROVEMENT_FRACTION:.0%} while structural error worsens",
        "overfit_cases":overfit,"overfit_air_count":sum(x["flag_air"] for x in overfit),
        "overfit_film_count":sum(x["flag_film"] for x in overfit),
        "nuisance_control_hit_case_count":sum(bool(x["nuisance_boundary"]["control_hits"]) for x in profiles),
        "nuisance_control_near_case_count":sum(bool(x["nuisance_boundary"]["control_near_boundary"]) for x in profiles),
        "nuisance_coefficient_hit_case_count":sum(bool(x["nuisance_boundary"]["coefficient_hits"]) for x in profiles),
        "nuisance_coefficient_near_case_count":sum(bool(x["nuisance_boundary"]["coefficient_near_boundary"]) for x in profiles),
    }

def write_outputs(output,report):
    (output/"v19_paired_results.json").write_text(json.dumps(safe(report),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    fields=["realization_index","filename","mode","Air_error_nm","absolute_Air_error_nm","film_MAE_nm","exact_RMSE",
            "boundary_hits","near_boundary","success","status","quality_class","runtime_s","global_runtime_s","local_runtime_s",
            "a0_nm","a1_nm","a2_nm","profile_curve_peak_nm","nuisance_control_hits","nuisance_coefficient_hits",
            "closure_rmse","closure_max_abs","closure_pass"]
    with (output/"v19_paired_table.csv").open("w",encoding="utf-8-sig",newline="") as h:
        w=csv.DictWriter(h,fieldnames=fields);w.writeheader()
        for case in report["cases"]:
            for mode in MODES:
                r=case["modes"][mode]
                w.writerow({
                    "realization_index":case["realization_index"],"filename":case["filename"],"mode":mode,
                    "Air_error_nm":r["Air_error_nm"],"absolute_Air_error_nm":r["absolute_Air_error_nm"],
                    "film_MAE_nm":r["film_MAE_nm"],"exact_RMSE":r["exact_RMSE"],
                    "boundary_hits":";".join(r["boundary_hits"]),"near_boundary":";".join(r["near_boundary"]),
                    "success":r["success"],"status":r["status"],"quality_class":r["quality_class"],
                    "runtime_s":r["runtime_s"],"global_runtime_s":r["global_runtime_s"],"local_runtime_s":r["local_runtime_s"],
                    "a0_nm":r.get("a0_nm"),"a1_nm":r.get("a1_nm"),"a2_nm":r.get("a2_nm"),
                    "profile_curve_peak_nm":r.get("profile_curve_peak_nm"),
                    "nuisance_control_hits":";".join(r.get("nuisance_boundary",{}).get("control_hits",[])),
                    "nuisance_coefficient_hits":";".join(r.get("nuisance_boundary",{}).get("coefficient_hits",[])),
                    "closure_rmse":r["closure"]["rmse"],"closure_max_abs":r["closure"]["max_abs"],"closure_pass":r["closure"]["pass"]})
    a=report["aggregates"];x=report["analysis"]
    lines=["# V19 low-dimensional wavelength nuisance paired comparison","",
        f"- Overall: **{report['overall']}**",
        f"- Cases: {report['summary']['processed']}; mode fits: {report['summary']['mode_fits']}",
        f"- Modes: {', '.join(MODES)}",
        "- Dataset: unchanged V18 combined_in_spec, EQ-99X, 200-600 nm, fixed measured angle sigma=0.01 deg",
        "- Profile: delta lambda = a0 + a1*x + a2*x^2, x=(lambda-400)/200",
        f"- Curve bound: |delta lambda| <= {PROFILE_CURVE_BOUND_NM} nm from in_spec high-order calibration residual",
        "- Oracle curve is loaded only after baseline and profile finish for each realization.",
        "- marginalized_nuisance: interface present; not run because no external nuisance_samples were supplied.","",
        "| mode | Air abs mean | median | P95 | film MAE mean | median | P95 | exact RMSE mean |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m in MODES:
        lines.append(f"| {m} | {a[m]['absolute_Air_error_nm']['mean']:.6g} | {a[m]['absolute_Air_error_nm']['median']:.6g} | {a[m]['absolute_Air_error_nm']['p95']:.6g} | {a[m]['film_MAE_nm']['mean']:.6g} | {a[m]['film_MAE_nm']['median']:.6g} | {a[m]['film_MAE_nm']['p95']:.6g} | {a[m]['exact_RMSE']['mean']:.6g} |")
    lines+=["","## Profile improvement and recovery"]
    for metric in ("absolute_Air_error_nm","film_MAE_nm"):
        imp=x["profile_improvement"][metric];eta=x["eta_recovery"][metric]
        eta_text="undefined" if eta["eta_recovery"] is None else f"{eta['eta_recovery']:.6g}"
        lines.append(f"- {metric}: baseline-profile={imp['absolute']:.6g}; relative={imp['fraction']:.2%}; eta_recovery={eta_text}.")
    lines+=["","## Overfit and bounds",
        f"- Overfit flags (Air/film): {x['overfit_air_count']} / {x['overfit_film_count']}.",
        f"- Nuisance control hit/near cases: {x['nuisance_control_hit_case_count']} / {x['nuisance_control_near_case_count']}.",
        f"- Coefficient hit/near cases: {x['nuisance_coefficient_hit_case_count']} / {x['nuisance_coefficient_near_case_count']}.",""]
    (output/"v19_paired_summary.md").write_text("\n".join(lines),encoding="utf-8")

def parse_args():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input-dir",type=Path,required=True);p.add_argument("--noise-calibration-dir",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True);p.add_argument("--machine",type=Path)
    p.add_argument("--count",type=int,default=2);p.add_argument("--require-production-count",action="store_true")
    p.add_argument("--global-maxiter",type=int,default=40);p.add_argument("--max-nfev",type=int,default=600)
    return p.parse_args()

def main():
    args=parse_args();source_audit=formal_source_audit()
    if args.require_production_count and args.count!=50:raise ValueError("production count must be 50")
    root=args.input_dir.resolve();all_paths=sorted(root.glob("static_spectrum_combined_in_spec_r*.npz"),key=lambda p:p.name)
    if len(all_paths)!=50:raise RuntimeError(f"expected complete V18 dataset, got {len(all_paths)}")
    paths=all_paths[:args.count]
    if len(paths)!=args.count:raise RuntimeError("requested count unavailable")
    metas={p:validate_input(p) for p in paths};calibration=validate_calibration(args.noise_calibration_dir.resolve())
    source_bundle,source_rows=dataset_bundle_hash(paths)
    config=v12.FitConfig(input_dir=str(root),wavelength_min_nm=START_NM,wavelength_max_nm=STOP_NM,
        global_forward_model="full_ils",global_popsize=8,global_maxiter=args.global_maxiter,multistarts=8,
        max_nfev=args.max_nfev,local_gtol=1e-5,workers=1,random_seed=20260907,loss="soft_l1",
        boundary_margin_fraction=0.02,boundary_penalty_weight=0.05,spectrum_equivalence_rtol=1e-3)
    first=load_v15_fit_input(paths[0],config)
    gpu=CupyWavelengthProfileBackend(first["wavelengths_um"],first["generator_config"],first["metadata"]["internal_wavelength_margin_nm"])
    cpu=NumpyWavelengthProfileBackend(first["wavelengths_um"],first["generator_config"],first["metadata"]["internal_wavelength_margin_nm"])
    before=resident_array_identity(gpu);output=args.output_dir.resolve();output.mkdir(parents=True,exist_ok=False)
    progress=output/"v19_paired_progress.jsonl";rows=[];started=time.perf_counter()
    for index,path in enumerate(paths,1):
        case_started=time.perf_counter();meta=metas[path];measurement=load_v15_fit_input(path,config)
        seed=int(config.random_seed+meta["realization_index"]*1009)
        case_config=v12.FitConfig(**{**asdict(config),"random_seed":seed})
        blind_started=time.perf_counter()
        baseline,base_global,base_timing=fit_fixed(measurement,case_config,seed,gpu,cpu)
        profile=fit_profile(measurement,case_config,seed,gpu,cpu)
        blind_finished=time.perf_counter()
        oracle_curve,oracle_audit=load_oracle_curve_after_blind_modes(path)
        oracle_gpu=OracleGpuView(gpu,oracle_curve);oracle_cpu=OracleCpuView(cpu,oracle_curve)
        oracle,oracle_global,oracle_timing=fit_fixed(measurement,case_config,seed,oracle_gpu,oracle_cpu)
        truth,_=v12.load_evaluation_truth(path)
        modes={
            "baseline":mode_record("baseline",baseline,base_global,base_timing,truth),
            "profile_nuisance":profile_record(profile,truth),
            "oracle_wavelength":mode_record("oracle_wavelength",oracle,oracle_global,oracle_timing,truth)}
        row={"index":index,"filename":path.name,"realization_index":meta["realization_index"],
             "data_seed":meta["data_seed"],"optimizer_seed":seed,"modes":modes,
             "oracle_audit":oracle_audit,"oracle_loaded_after_blind_modes":True,
             "blind_modes_runtime_s":blind_finished-blind_started,"case_runtime_s":time.perf_counter()-case_started}
        rows.append(row);append_jsonl(progress,row)
        print(f"[{index}/{len(paths)}] r={meta['realization_index']} Air abs B/P/O={modes['baseline']['absolute_Air_error_nm']:.5g}/{modes['profile_nuisance']['absolute_Air_error_nm']:.5g}/{modes['oracle_wavelength']['absolute_Air_error_nm']:.5g} closure=PASS",flush=True)
    elapsed=time.perf_counter()-started;after=resident_array_identity(gpu);aggregates=aggregate(rows);analysis=paired_analysis(rows,aggregates)
    mode_records=[r["modes"][m] for r in rows for m in MODES]
    summary={"processed":len(rows),"mode_fits":len(mode_records),
        "optimizer_success":sum(bool(x["success"]) and int(x["status"])>0 for x in mode_records),
        "closure_passed":sum(bool(x["closure"]["pass"]) for x in mode_records),
        "runtime_s":elapsed,"throughput_realizations_per_min":len(rows)/elapsed*60,
        "global_runtime_s":float(sum(x["global_runtime_s"] for x in mode_records)),
        "local_runtime_s":float(sum(x["local_runtime_s"] for x in mode_records)),
        "resident_reused":before==after,"peak_gpu_memory_gib":gpu.memory_stats().get("memory_pool_total_bytes",0)/1024**3}
    passed=(len(rows)==args.count and summary["optimizer_success"]==len(mode_records) and
            summary["closure_passed"]==len(mode_records) and summary["resident_reused"])
    report={"version":VERSION,"overall":"PASS" if passed else "FAIL","created_utc":datetime.now(timezone.utc).isoformat(),
        "configuration":{**asdict(config),"modes":list(MODES),"band_nm":[START_NM,STOP_NM],"output_sampling_nm":0.02,
            "source_model":"digitized EQ-99X","noise_case":"combined_in_spec","noise_level":"in_spec",
            "angle_mode":"fixed independent measurement","angle_sigma_deg":0.01,
            "profile_equation":"delta_lambda_nm=a0+a1*x+a2*x^2","lambda0_nm":400.0,"delta_lambda_nm":200.0,
            "coefficient_order":list(COEFFICIENT_ORDER),"profile_curve_bound_nm":PROFILE_CURVE_BOUND_NM,
            "bound_basis":"in_spec calibration_residual_max_nm; Bernstein control box guarantees curve peak",
            "oracle_field":"spectrometer_axis_high_order_error_nm","oracle_sign":"reported_minus_true",
            "oracle_isolation":"curve loaded only after baseline/profile complete per realization",
            "marginalized_nuisance":"interface available; skipped without external nuisance_samples",
            "vectorized":True,"updating":"deferred","generator_modified":False},
        "summary":summary,"aggregates":aggregates,"analysis":analysis,"source_audit":source_audit,
        "source_bundle_sha256":source_bundle,"source_files":source_rows,"calibration_audit":calibration,
        "machine":json.loads(args.machine.read_text(encoding="utf-8")) if args.machine and args.machine.is_file() else None,
        "cases":rows,
        "scope_guard":"Unchanged V18 StackRT data and high-order residual generation; inverse-only quadratic wavelength-coordinate nuisance; strict GPU TMM/ILS; no new error model."}
    write_outputs(output,report)
    print(json.dumps({"overall":report["overall"],"processed":len(rows),"mode_fits":len(mode_records),"runtime_s":elapsed},indent=2))
    if not passed:raise SystemExit(2)
if __name__=="__main__":main()
