from __future__ import annotations
import csv, hashlib, json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
V1=ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/collection_01'
V4=ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/collected/output'
C1=ROOT/'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v1'
C4=ROOT/'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4'
OUT=ROOT/'work/04_results_and_datasets/oap_m0_search_stability_20261026_v1/audit_01'
CASES=[('F0_GH5',2026102501,V1/'inverse/F0_GH5/seed_2026102501'),('F0_GH5',2026102502,V1/'inverse/F0_GH5/seed_2026102502'),('FQ_GH7',2026102501,V1/'inverse/FQ_GH7/seed_2026102501'),('FQ_GH7',2026102502,V1/'inverse/FQ_GH7/seed_2026102502'),('FQ_GH9',2026102503,V4/'inverse/FQ_GH9/seed_2026102503'),('FQ_GH9',2026102504,V4/'inverse/FQ_GH9/seed_2026102504')]
OBS={'F0_GH5':C1/'data/observations.npz','FQ_GH7':V1/'observations_GH7.npz','FQ_GH9':C4/'data/observations_GH9.npz'}
PARAMS=['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_npz(p):
 with np.load(p,allow_pickle=False) as z:return {k:np.asarray(z[k]) for k in z.files}
def rmse(x): x=np.asarray(x,dtype=np.float64);return float(np.sqrt(np.mean(x*x)))
def maxabs(x): return float(np.max(np.abs(x)))
def obs_arrays(case):
 a=load_npz(OBS[case]);wave=a.get('wavelength_nm',a.get('axis_nm'));spec=a.get('spectra',a.get('roi_spectra'))
 if wave is None or spec is None: raise ValueError(f'unknown observation schema {case}: {list(a)}')
 return wave,spec

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 # Verify observation identities before any cross-condition calculation.
 waves={};observations={};obshash={}
 for case,p in OBS.items():
  waves[case],observations[case]=obs_arrays(case);obshash[case]=sha(p)
  if observations[case].shape!=(5,20001) or not np.isfinite(observations[case]).all():raise ValueError(f'invalid observation array {case}')
  if not np.array_equal(waves[case],np.linspace(200.,600.,20001)):raise ValueError(f'unexpected wavelength axis {case}')
 if not all(np.array_equal(waves['F0_GH5'],waves[k]) for k in waves):raise ValueError('observation axes disagree')
 # The six stored inverse outputs must bind to the exact known observation and agree with their summaries.
 pred={};records=[];all_residual_checks=[];candidate_starts={}
 bounds=None
 for case,seed,folder in CASES:
  man=json.loads((folder/'manifest.json').read_text(encoding='utf-8'));summary=json.loads((folder/'summary.json').read_text(encoding='utf-8'));glob=json.loads((folder/'global.json').read_text(encoding='utf-8'));cands=json.loads((folder/'local_candidates.json').read_text(encoding='utf-8'));arr=load_npz(folder/'joint_spectra.npz')
  if man.get('seed')!=seed or man.get('observation_sha256')!=obshash[case]:raise ValueError(f'manifest identity mismatch: {case} {seed}; manifest={man.get('observation_sha256')} observed={obshash[case]}')
  if summary.get('stage')!='completed' or arr['observed'].shape!=(5,20001) or not np.isfinite(arr['observed']).all() or not np.isfinite(arr['predicted']).all() or not np.isfinite(arr['residual']).all():raise ValueError(f'incomplete/nonfinite inverse: {case} {seed}')
  if not np.array_equal(arr['wavelength_nm'],waves[case]):raise ValueError(f'axis mismatch: {case} {seed}')
  if not np.array_equal(arr['observed'],observations[case]):raise ValueError(f'NPZ observed differs from sealed observation: {case} {seed}')
  recomputed=arr['predicted']-arr['observed'];closure=maxabs(recomputed-arr['residual'])
  if closure!=0.0:raise ValueError(f'residual array mismatch {case} {seed}: {closure}')
  calc_rmse=rmse(arr['residual']);calc_max=maxabs(arr['residual']);reported=float(summary['best']['RMSE'])
  if abs(calc_rmse-reported)>max(1e-14,abs(reported)*1e-11):raise ValueError(f'RMSE mismatch {case} {seed}: {calc_rmse} vs {reported}')
  if bounds is None:bounds=man['bounds']
  elif man['bounds']!=bounds:raise ValueError('historical bounds differ')
  pred[(case,seed)]=arr['predicted'];candidate_starts[(case,seed)]=cands
  records.append({'case':case,'seed':seed,'observation_sha256':obshash[case],'joint_npz_sha256':sha(folder/'joint_spectra.npz'),'candidate_count':len(cands),'reported_rmse':reported,'recomputed_rmse':calc_rmse,'recomputed_max_abs':calc_max,'residual_closure_max_abs':closure,'global_success':bool(glob['success']),'global_generations':int(glob['generations']),'global_message':glob['message'],'float64_arrays':all(np.asarray(v).dtype==np.float64 for v in [arr['wavelength_nm'],arr['observed'],arr['predicted'],arr['residual']]),'candidate_starts_L_um':[float(x['start'][0]) for x in cands],'candidate_starts_round_L_0p01_groups':len({round(float(x['start'][0]),2) for x in cands})})
 # Validate source and calibration identities across versions; new_sources manifests bind runner/backend hashes.
 files=['data/known.json','data/instrument.json','data/instrument.npz','data/reference_calibration.npz','code/inverse_backend_v2.py','frozen/seven_backend.py','frozen/array_namespace.py','frozen/interfaces.py','frozen/commercial_model.py']
 identities={}
 for rel in files:
  a=C1/rel;b=C4/rel
  if not a.is_file() or not b.is_file():raise FileNotFoundError(rel)
  ha,hb=sha(a),sha(b)
  if ha!=hb:raise ValueError(f'v1/v4 M0 identity mismatch: {rel} {ha} != {hb}')
  identities[rel]=ha
 for code_root,manifest_label in [(C1,'v1'),(C4,'v4')]:
  known=json.loads((code_root/'data/known.json').read_text(encoding='utf-8'))
  if {'gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm','truth','film_nm'}&set(known):raise ValueError(f'unknown parameter leak in {manifest_label} known')
 for case,seed,folder in CASES:
  man=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
  source= C4 if case=='FQ_GH9' else C1
  if man['new_sources'].get('run_inverse_fresh_m0.py')!=sha(source/'code/run_inverse_fresh_m0.py'):raise ValueError(f'runner hash not matching manifest {case} {seed}')
  if man['new_sources'].get('inverse_backend_v2.py')!=sha(source/'code/inverse_backend_v2.py'):raise ValueError(f'backend hash not matching manifest {case} {seed}')
 # Cross residuals: saved predictions against all three sealed observations; no optimization or model calls.
 cross=[]
 for case,seed,_ in CASES:
  for target in OBS:
   d=pred[(case,seed)]-observations[target]
   cross.append({'prediction_case':case,'prediction_seed':seed,'target_observation':target,'prediction_sha256':sha(next(f for c,s,f in CASES if c==case and s==seed)/'joint_spectra.npz'),'observation_sha256':obshash[target],'rmse':rmse(d),'max_abs':maxabs(d)})
 gh7_seed1=next(r for r in records if r['case']=='FQ_GH7' and r['seed']==2026102501)
 gh9diff=rmse(observations['FQ_GH7']-observations['FQ_GH9'])
 gh7_prediction_cross=next(x for x in cross if x['prediction_case']=='FQ_GH7' and x['prediction_seed']==2026102501 and x['target_observation']=='FQ_GH9')
 upper=gh7_seed1['recomputed_rmse']+gh9diff
 if gh7_prediction_cross['rmse']>upper+1e-14:raise ValueError('Minkowski upper bound violated')
 # Verify the historical 8-best DE points for the cited GH9 seed have few L groups.
 gfolder=V4/'inverse/FQ_GH9/seed_2026102503';g=json.loads((gfolder/'global.json').read_text(encoding='utf-8'));pop=np.asarray(g['population'],dtype=np.float64);energies=np.asarray(g['population_energies'],dtype=np.float64);top=pop[np.argsort(energies)[:8]]
 top8_groups=len({round(float(x[0]),2) for x in top})
 # Persist tabular and machine-readable audits.
 with (OUT/'cross_residuals.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(cross[0]));w.writeheader();w.writerows(cross)
 output={'state':'phase_a_historical_posthoc_audit_pass','execution_boundary':'local array post-processing only; no optics, optimization, GPU or remote calls','observations':{k:{'path':str(v.relative_to(ROOT)),'sha256':obshash[k],'shape':list(observations[k].shape),'finite':bool(np.isfinite(observations[k]).all()),'axis_start_nm':float(waves[k][0]),'axis_end_nm':float(waves[k][-1]),'axis_count':len(waves[k])} for k,v in OBS.items()},'shared_m0_identity_sha256':identities,'historical_runs':records,'cross_residuals':cross,'GH7_seed01_to_GH9_cross_rmse':gh7_prediction_cross['rmse'],'GH7_seed01_original_rmse':gh7_seed1['recomputed_rmse'],'GH7_to_GH9_observation_rmse':gh9diff,'triangle_inequality_upper_bound':upper,'triangle_inequality_pass':gh7_prediction_cross['rmse']<=upper+1e-14,'GH9_seed03_top8_DE_rounded_L_groups':top8_groups,'GH9_seed03_final_retained_local_candidates':len(candidate_starts[('FQ_GH9',2026102503)]),'provenance_limits':['Cross residual is post-hoc only; no values or parameters passed to any optimizer','M0 forward code and fixed calibration SHA match between v1/v4','historical GH5/GH7 seeds are 2501/2502 and GH9 seeds 2503/2504, so cross-order parameter shifts are not paired','fresh M0 search protocol did not use the old three-template x 501-point L scan; that scan appears in legacy run_inverse_v2.py','a passed data identity audit does not establish scientific qualification']}
 (OUT/'historical_search_audit.json').write_text(json.dumps(output,indent=2,ensure_ascii=False,allow_nan=False)+'\\n',encoding='utf-8')
 print(json.dumps({'state':output['state'],'cross_rmse':gh7_prediction_cross['rmse'],'triangle_upper':upper,'triangle_pass':output['triangle_inequality_pass'],'GH9_top8_rounded_L_groups':top8_groups,'runs':[(r['case'],r['seed'],r['recomputed_rmse'],r['candidate_count']) for r in records]},ensure_ascii=False))
if __name__=='__main__':main()




