import argparse,csv,json
from pathlib import Path
import numpy as np

def readj(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--project-root',type=Path,required=True); ap.add_argument('--run-dir',type=Path,required=True); ap.add_argument('--output-dir',type=Path,required=True); a=ap.parse_args()
 project=a.project_root.resolve(); run=a.run_dir.resolve(); out=a.output_dir.resolve(); out.mkdir(parents=True,exist_ok=True); progress=readj(run/'batch_progress.json'); rows=[]
 for c in progress.get('completed_cases',[]):
  base=Path(c['output']); summary=readj(base/'summary.json'); best=summary['best']
  with np.load(base/'joint_spectra.npz',allow_pickle=False) as d:
   wave=d['wavelength_nm']; obs=d['observed']; pred=d['predicted']; resid=d['residual']; closure=float(np.max(np.abs(resid-(pred-obs))))
   rmse=float(np.sqrt(np.mean(resid**2))); maxabs=float(np.max(np.abs(resid))); finite=bool(np.isfinite(wave).all() and np.isfinite(obs).all() and np.isfinite(pred).all() and np.isfinite(resid).all())
  if list(obs.shape)!=[5,20001] or wave[0]!=200 or wave[-1]!=600 or not finite or closure!=0 or not np.isclose(rmse,float(best['RMSE']),rtol=1e-12,atol=1e-15) or maxabs!=float(best['max_abs_residual']): raise ValueError('array audit failed: '+c['case_id'])
  rows.append({'case_id':c['case_id'],'stage':c['stage'],'variant':c['variant'],'observation':c['observations'],'seed':c['seed'],'local_candidates':summary['local_candidate_count'],'DE_success':summary['DE_success'],'DE_generations':summary['DE_generations'],'RMSE_recomputed':rmse,'summary_RMSE':float(best['RMSE']),'max_abs_residual':maxabs,'residual_closure_max_abs':closure,'total_seconds':summary['total_seconds'],'parameter_vector':best['parameters'],'array_audit':'pass'})
 controls={( 'observations_GH9.npz',2026102503):project/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/collected/output/inverse/FQ_GH9/seed_2026102503',( 'observations_GH9.npz',2026102504):project/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/collected/output/inverse/FQ_GH9/seed_2026102504'}
 matched=[]
 for r in rows:
  key=(r['observation'],r['seed'])
  if key not in controls: continue
  d=controls[key]; b=readj(d/'summary.json')['best']; p=np.asarray(r['parameter_vector']); q=np.asarray(b['parameters'])
  matched.append({'case_id':r['case_id'],'historical_baseline':str(d.relative_to(project)),'historical_RMSE':float(b['RMSE']),'new_RMSE':r['RMSE_recomputed'],'RMSE_delta':r['RMSE_recomputed']-float(b['RMSE']),'parameter_delta_new_minus_historical':(p-q).tolist(),'historical_candidate_count':len(readj(d/'local_candidates.json'))})
 fields=list(rows[0]) if rows else []
 with (out/'inverse_strategy_summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
  for r in rows: w.writerow({**r,'parameter_vector':json.dumps(r['parameter_vector'],ensure_ascii=False)})
 result={'task':'TASK_M0_SEARCH_REPAIR_20261026_01','batch_status':progress['status'],'runs_audited':len(rows),'array_checks':'pass for completed runs' if rows else 'no completed runs','rows':rows,'same_observation_seed_historical_comparisons':matched,'unmatched_S_both_cases':'GH5/GH7 seeds 2026102503/2504 have no same-seed S0 historical runs; do not claim paired strategy effect','truth_used':'no','scientific_limit':'M0 is approximate and finite-budget; no global uniqueness or experimental-accuracy claim. Fullband native FW/FG inputs remain absent.'}
 (out/'inverse_strategy_audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__': main()