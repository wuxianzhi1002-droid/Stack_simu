import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np

def readj(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--project-root", type=Path, required=True)
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--package-root", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    a=ap.parse_args(); project=a.project_root.resolve(); run=a.run_dir.resolve(); package=a.package_root.resolve(); out=a.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    progress=readj(run/"batch_progress.json")
    if progress.get("status")!="completed_all_8" or len(progress.get("completed_cases",[]))!=8: raise ValueError("batch is not exactly completed_all_8")
    pkg=readj(package/"package_manifest.json"); rows=[]
    expected_axis=np.linspace(200.0,600.0,20001,dtype=np.float64)
    for c in progress["completed_cases"]:
        base=run/"cases"/c["case_id"]/"result"
        summary=readj(base/"summary.json"); result_manifest=readj(base/"manifest.json"); qual=readj(base/"qualification.json"); best=summary["best"]
        if not qual.get("passed"): raise ValueError("qualification failed: "+c["case_id"])
        if result_manifest.get("observation_sha256") != pkg["observations_sha256"][c["observations"]]: raise ValueError("observation hash mismatch: "+c["case_id"])
        with np.load(package/"data"/c["observations"],allow_pickle=False) as d: expected_obs=d["spectra"].copy(); obs_axis=d["wavelength_nm"].copy()
        with np.load(base/"joint_spectra.npz",allow_pickle=False) as d:
            wave=d["wavelength_nm"]; obs=d["observed"]; pred=d["predicted"]; resid=d["residual"]
            closure=float(np.max(np.abs(resid-(pred-obs))))
            rmse=float(np.sqrt(np.mean(resid**2))); maxabs=float(np.max(np.abs(resid)))
            finite=bool(np.isfinite(wave).all() and np.isfinite(obs).all() and np.isfinite(pred).all() and np.isfinite(resid).all())
            identity=bool(np.array_equal(wave,expected_axis) and np.array_equal(wave,obs_axis) and np.array_equal(obs,expected_obs) and obs.shape==(5,20001))
        if not identity or not finite or closure!=0 or not np.isclose(rmse,float(best["RMSE"]),rtol=1e-12,atol=1e-15) or maxabs!=float(best["max_abs_residual"]): raise ValueError("array/result closure audit failed: "+c["case_id"])
        rows.append({"case_id":c["case_id"],"stage":c["stage"],"variant":c["variant"],"observation":c["observations"],"seed":c["seed"],"local_candidates":summary["local_candidate_count"],"qualification_passed":qual["passed"],"qualification_CPU_GPU_max_abs":max(qual["CPU_GPU_max_abs"]),"qualification_scalar_TMM_max_abs":max(qual["scalar_TMM_closure_max_abs"]),"qualification_Jacobian_relative_L2":qual["Jacobian_relative_L2"],"qualification_detector_closure":qual["detector_closure"],"DE_success":summary["DE_success"],"DE_generations":summary["DE_generations"],"DE_message":summary["DE_message"],"best_local_success":best["success"],"RMSE_recomputed":rmse,"max_abs_residual":maxabs,"residual_closure_max_abs":closure,"total_seconds":summary["total_seconds"],"parameter_vector":best["parameters"],"array_identity_and_audit":"pass"})
    controls={("observations_GH9.npz",2026102503):project/"work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/collected/output/inverse/FQ_GH9/seed_2026102503",("observations_GH9.npz",2026102504):project/"work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/collected/output/inverse/FQ_GH9/seed_2026102504"}
    matched=[]
    for r in rows:
        key=(r["observation"],r["seed"])
        if key not in controls: continue
        d=controls[key]
        if not (d/"summary.json").is_file(): raise FileNotFoundError("historical same-seed control missing: "+str(d))
        b=readj(d/"summary.json")["best"]; p=np.asarray(r["parameter_vector"],dtype=np.float64); q=np.asarray(b["parameters"],dtype=np.float64)
        matched.append({"case_id":r["case_id"],"historical_baseline":str(d.relative_to(project)),"historical_RMSE":float(b["RMSE"]),"new_RMSE":r["RMSE_recomputed"],"RMSE_delta":r["RMSE_recomputed"]-float(b["RMSE"]),"parameter_delta_new_minus_historical":(p-q).tolist(),"historical_candidate_count":len(readj(d/"local_candidates.json"))})
    fields=list(rows[0])
    with (out/"inverse_strategy_summary.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for r in rows: w.writerow({**r,"parameter_vector":json.dumps(r["parameter_vector"],ensure_ascii=False)})
    result={"task":"TASK_M0_SEARCH_REPAIR_20261026_01","batch_status":progress["status"],"runs_audited":len(rows),"array_checks":"pass: exact observation/axis identity, finite arrays, residual closure and summary consistency for all runs","qualification_checks":"all eight passed stored callback qualification","rows":rows,"same_observation_seed_historical_comparisons":matched,"unmatched_S_both_cases":"GH5/GH7 seeds 2026102503/2504 have no same-seed S0 historical runs; do not claim paired strategy effect","truth_used":"no","scientific_limit":"M0 is approximate and finite-budget; DE reached its generation cap in the completed cases, so results do not establish global uniqueness or experimental accuracy. Fullband native FW/FG inputs remain absent."}
    (out/"inverse_strategy_audit.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8",newline="\n")

if __name__=="__main__": main()
