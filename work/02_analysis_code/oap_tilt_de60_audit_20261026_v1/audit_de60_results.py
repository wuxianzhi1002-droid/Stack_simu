from pathlib import Path
import json,hashlib,argparse,math
import numpy as np

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--repo',type=Path,required=True); ap.add_argument('--out',type=Path,required=True); a=ap.parse_args(); repo=a.repo.resolve(); out=a.out.resolve()
 v2=repo/'work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/cloud_run_20261026_01/output'
 v3=repo/'work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01'
 out.mkdir(parents=True,exist_ok=False)
 checksum=v3/'block_01/result_sha256_remote.txt'; records=[]
 for line in checksum.read_text(encoding='utf-8').splitlines():
  if not line.strip(): continue
  expected,rel=line.split('  ',1); rel=rel.strip()
  local=(v3/rel).resolve()
  if not local.is_file(): raise FileNotFoundError(f'Collected output missing: {rel}')
  actual=sha(local); records.append({'path':rel,'expected_sha256':expected,'local_sha256':actual,'match':actual==expected,'bytes':local.stat().st_size})
 if not records or not all(x['match'] for x in records): raise RuntimeError('Remote/local result hash mismatch or empty manifest')
 pair=load(v3/'inverse_progress.json')
 if pair.get('status')!='completed_both_seeds' or len(pair.get('completed',[]))!=2: raise RuntimeError('Pair continuation not completed')
 obs_sha=sha(v3/'output/observations_GH5.npz'); known_sha=sha(v3/'output/known_GH5.json')
 if obs_sha!=sha(v2/'observations_GH5.npz') or known_sha!=sha(v2/'known_GH5.json'): raise RuntimeError('v3 input differs from v2 identity')
 rows=[]
 for seed in (2026102601,2026102602):
  d2=v2/'inverse'/f'seed_{seed}'; d3=v3/'output/inverse'/f'seed_{seed}'
  s2=load(d2/'summary.json'); s3=load(d3/'summary.json'); g2=load(d2/'global.json'); g3=load(d3/'global.json'); m3=load(d3/'manifest.json')
  t3=[json.loads(x) for x in (d3/'de_trace.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
  with np.load(d2/'initialization.npz',allow_pickle=False) as z: i2={k:z[k].copy() for k in z.files}
  with np.load(d3/'initialization.npz',allow_pickle=False) as z: i3={k:z[k].copy() for k in z.files}
  init_equal=all(np.array_equal(i2[k],i3[k]) for k in i2.keys() & i3.keys()) and i2.keys()==i3.keys()
  if not init_equal: raise RuntimeError(f'Fresh same-seed population mismatch for {seed}')
  if m3.get('generation_limit')!=60 or len(t3)!=s3.get('DE_generations'): raise RuntimeError(f'Generation metadata inconsistency seed {seed}')
  if not s3.get('finite_arrays'): raise RuntimeError(f'Nonfinite output seed {seed}')
  rows.append({'seed':seed,'same_fresh_initialization_bitwise':init_equal,'observation_sha256_v2_v3_equal':s3.get('best') is not None and obs_sha==sha(v2/'observations_GH5.npz'),'known_sha256_v2_v3_equal':known_sha==sha(v2/'known_GH5.json'),'DE40':{'success':s2['DE_success'],'message':s2['DE_message'],'generations':s2['DE_generations'],'runtime_s':s2['DE_seconds'],'MSE':g2['MSE'],'convergence_last':load(d2/'progress.json').get('convergence') if (d2/'progress.json').exists() else None},'DE60':{'success':s3['DE_success'],'message':s3['DE_message'],'generations':s3['DE_generations'],'runtime_s':s3['DE_seconds'],'total_runtime_s':s3['total_seconds'],'generation_limit':m3['generation_limit'],'last_convergence':t3[-1]['convergence'] if t3 else None,'MSE':g3['MSE']},'DE_MSE_change':float(g3['MSE']-g2['MSE']),'DE_best_vector_max_abs_change':float(np.max(np.abs(np.asarray(g3['parameters'])-np.asarray(g2['parameters'])))),'local_RMSE_DE40':s2['best']['RMSE'],'local_RMSE_DE60':s3['best']['RMSE'],'local_RMSE_change':float(s3['best']['RMSE']-s2['best']['RMSE']),'local_best_success_DE60':s3['best']['success'],'local_candidate_count_DE60':s3['local_candidate_count'],'finite_arrays_DE60':s3['finite_arrays'],'output_summary_sha256':sha(d3/'summary.json'),'output_manifest_sha256':sha(d3/'manifest.json')})
 result={'task_id':'TASK_OAP_TILT_DE60_20261026_01','audit_status':'passed_collection_and_identity_checks','remote_output_file_count':len(records),'remote_output_hashes_all_match':all(x['match'] for x in records),'observation_sha256':obs_sha,'known_sha256':known_sha,'pair_continuation':pair,'seeds':rows,'scientific_interpretation':'DE convergence is assessed using each run鈥檚 optimizer success/message/nit and recorded convergence metric. A successful local least-squares fit is not evidence that global DE converged. These results concern numerical stopping behavior of approximate M0, not physical or uniqueness qualification.','files':records}
 (out/'de60_audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'audit_path':str(out/'de60_audit.json'),'remote_output_files':len(records),'all_hashes_match':result['remote_output_hashes_all_match'],'seeds':[{k:v for k,v in r.items() if k in ['seed','same_fresh_initialization_bitwise','DE40','DE60','DE_MSE_change','DE_best_vector_max_abs_change','local_RMSE_DE40','local_RMSE_DE60','local_best_success_DE60']} for r in rows]},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
