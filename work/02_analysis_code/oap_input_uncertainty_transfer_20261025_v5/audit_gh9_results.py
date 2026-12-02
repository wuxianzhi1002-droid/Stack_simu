from __future__ import annotations
import csv, hashlib, json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[3]
V1=ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/collection_01'
V1_AUDIT=ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/analysis_01/inverse_audit.json'
V3=ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v3/collected/output'
V4=ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/collected/output'
OUT=ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v5/analysis_01'
PARAMS=['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
SEEDS_GH9=[2026102503,2026102504]
OBS_SHA='8bb3275d18c5a729c635feacb0817b0bffe9da6705546bfde9316cfbee7f93d0'
BUNDLE_SHA={'v3':'9ebef23614f0ac9cdefa95144c22211d271ae21ce2448700fbc0badeb3f0b229','v4':'7450c69b8b0301b7f77079bf806f21f91550e3193345a535f4623e1ddd285ae5'}

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for block in iter(lambda:f.read(8*1024*1024),b''): h.update(block)
 return h.hexdigest()

def load_npz(path):
 with np.load(path,allow_pickle=False) as z: return {k:np.asarray(z[k]) for k in z.files}

def finite(arrays): return all(np.isfinite(v).all() for v in arrays.values() if np.issubdtype(v.dtype,np.number))

def diff_metrics(a,b):
 d=np.asarray(b,dtype=float)-np.asarray(a,dtype=float)
 return {'max_abs':float(np.max(np.abs(d))),'rmse':float(np.sqrt(np.mean(d*d))),'mean_abs':float(np.mean(np.abs(d)))}

def audit_nodes():
 folder=V3/'node_cache'; good=[]; bad=[]
 for marker in folder.glob('*/complete.json'):
  m=json.loads(marker.read_text(encoding='utf-8'))
  if m.get('inputs',{}).get('order')!=9: continue
  arr=marker.parent/m['array_file']
  if not arr.is_file() or sha(arr)!=m.get('array_sha256'): bad.append(str(marker)); continue
  good.append({'wave_nm':float(m['inputs']['wave']),'sha256':m['array_sha256']})
 return {'order9_nodes':len(good),'unique_wavelengths':len({x['wave_nm'] for x in good}),'bad_nodes':bad}

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 old=json.loads(V1_AUDIT.read_text(encoding='utf-8')); truth=old['truth_parameters']
 files={
  'GH5':V1/'fullband_job_gh7_fq_01/fullband_GH5.npz',
  'GH7':V1/'fullband_job_gh7_fq_01/fullband_GH7.npz',
  'GH9':V3/'fullband_job_gh9_fq_02/fullband_GH9.npz'}
 spectra={};arrays={};input_hashes={}
 for order,path in files.items():
  arrays[order]=load_npz(path);input_hashes[order]=sha(path)
  if not finite(arrays[order]): raise ValueError(f'nonfinite fullband NPZ: {order}')
  if arrays[order]['roi_spectra'].shape!=(5,20001): raise ValueError(f'bad spectrum shape: {order}')
  spectra[order]=arrays[order]['roi_spectra']
 axis=arrays['GH5']['wavelength_nm']
 if not (np.array_equal(axis,arrays['GH7']['wavelength_nm']) and np.array_equal(axis,arrays['GH9']['wavelength_nm'])): raise ValueError('wavelength axes differ')
 if not (axis[0]==200 and axis[-1]==600 and axis.size==20001): raise ValueError('unexpected wavelength coverage')
 spectral=[]
 for a,b in [('GH5','GH7'),('GH7','GH9')]:
  d=spectra[b]-spectra[a]
  for i in range(5):
   m=diff_metrics(spectra[a][i],spectra[b][i]); spectral.append({'comparison':f'{a}_to_{b}','roi':i+1,**m})
 with (OUT/'spectrum_comparison_by_roi.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(spectral[0]));w.writeheader();w.writerows(spectral)
 report=json.loads((V3/'fullband_job_gh9_fq_02/fullband_report.json').read_text(encoding='utf-8'))
 smoke=json.loads((V3/'cpu_gpu_smoke.json').read_text(encoding='utf-8'))
 nodes=audit_nodes()
 if nodes['order9_nodes']!=93 or nodes['unique_wavelengths']!=93 or nodes['bad_nodes']: raise ValueError(f'GH9 node cache audit failed: {nodes}')
 if report.get('quadrature',{}).get('7_to_9',{}).get('max_abs_R')!=0.0001370252769570257: raise ValueError('unexpected recorded GH7->GH9 metric')
 if not smoke.get('passed') or smoke.get('quadrature_order')!=9: raise ValueError('GH9 CPU/GPU smoke not passed')
 if sha(ROOT/'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/data/observations_GH9.npz')!=OBS_SHA: raise ValueError('GH9 observation hash mismatch')
 known=json.loads((ROOT/'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/data/known.json').read_text(encoding='utf-8'))
 forbidden={'gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm','case','truth','film_nm'}
 if forbidden.intersection(known): raise ValueError('M0 known input leaks fitted parameters')
 inv=[]; residual_rows=[]
 for case in ['F0_GH5','FQ_GH7']:
  for seed,entry in old['cases'][case]['seeds'].items():
   inv.append({'case':case,'seed':int(seed),'observation_sha256':entry['observation_sha256'],'rmse':entry['best_rmse'],'max_abs':entry['best_max_abs'],'global_optimizer_success':entry['global_optimizer_success'],'generations':entry['global_generations'],'best_parameters':entry['best_parameters'],'delta_from_truth':entry['parameter_delta_from_generator'],'residual_by_roi':entry['residual_by_roi'],'finite':entry['all_spectral_arrays_finite'],'elapsed_seconds':entry['elapsed_seconds'],'local_candidate_count':entry['local_candidate_count']})
 for seed in SEEDS_GH9:
  folder=V4/f'inverse/FQ_GH9/seed_{seed}'
  summary=json.loads((folder/'summary.json').read_text(encoding='utf-8'));manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'));global_result=json.loads((folder/'global.json').read_text(encoding='utf-8'))
  if summary.get('stage')!='completed' or manifest.get('observation_sha256')!=OBS_SHA: raise ValueError(f'inverse not sealed or wrong observation: {seed}')
  with np.load(folder/'joint_spectra.npz',allow_pickle=False) as z: joint={k:np.asarray(z[k]) for k in z.files}
  if joint['observed'].shape!=(5,20001) or not finite(joint): raise ValueError(f'inverse spectral arrays invalid: {seed}')
  residual_by=[]
  for i,row in enumerate(joint['residual']):
   rm=float(np.sqrt(np.mean(row*row)));mx=float(np.max(np.abs(row)))
   residual_by.append({'roi_index':i+1,'rmse':rm,'max_abs':mx})
   residual_rows.append({'seed':seed,'roi':i+1,'rmse':rm,'max_abs':mx})
  params=dict(zip(PARAMS,map(float,summary['best']['parameters'])))
  delta={k:params[k]-float(truth[k]) for k in PARAMS}
  inv.append({'case':'FQ_GH9','seed':seed,'observation_sha256':manifest['observation_sha256'],'rmse':summary['best']['RMSE'],'max_abs':summary['best']['max_abs'],'global_optimizer_success':global_result['success'],'generations':global_result['generations'],'best_parameters':params,'delta_from_truth':delta,'residual_by_roi':residual_by,'finite':True,'elapsed_seconds':summary['total_seconds'],'local_candidate_count':summary['rows'],'bounds_reached':{'beta_x_near_limit':abs(params['beta_x_deg'])>=0.045,'beta_y_near_limit':abs(params['beta_y_deg'])>=0.045}})
 with (OUT/'inverse_seed_summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=['case','seed','rmse','max_abs','global_optimizer_success','generations','elapsed_seconds','local_candidate_count','observation_sha256']);w.writeheader()
  for x in inv:w.writerow({k:x.get(k) for k in w.fieldnames})
 with (OUT/'gh9_residual_by_roi.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=['seed','roi','rmse','max_abs']);w.writeheader();w.writerows(residual_rows)
 comparisons={}
 for a,b in [('GH5','GH7'),('GH7','GH9')]:
  comparisons[f'{a}_to_{b}']={'overall':diff_metrics(spectra[a],spectra[b]),'per_roi':[next(x for x in spectral if x['comparison']==f'{a}_to_{b}' and x['roi']==i) for i in range(1,6)],'max_abs_gate_2e-5_pass':bool(np.max(np.abs(spectra[b]-spectra[a]))<2e-5)}
 q=report.get('quadrature',{})
 addendum={'report_source_assumptions_quadrature_orders':report.get('source_assumptions',{}).get('quadrature_orders'),'actual_computed_orders':[3,5,7,9],'metadata_note':'The GH9 report source_assumptions list remains the frozen F0 config [3,5,7]; GH9 execution is independently evidenced by 93 GH9 cache identities, selected_order=9, and order-9 CPU/GPU smoke. Do not read the stale list as proof GH9 was omitted.'}
 output={'state':'postprocess_audit_complete','truth_source':'F0 frozen generator configuration used only after spectra and all inverse runs were sealed','truth_parameters':truth,'fullband_npz_sha256':input_hashes,'all_spectral_arrays_finite':True,'shape':[5,20001],'band_nm':[float(axis[0]),float(axis[-1])],'spectral_comparisons':comparisons,'GH9_nodes':nodes,'GH9_CPU_GPU_smoke':smoke,'GH9_reported_quadrature':q,'GH9_detector_closure':report.get('detector_closure'),'GH9_finite_source_convergence_pass':report.get('finite_source_convergence_pass'),'GH9_report_metadata_addendum':addendum,'inverse_runs':inv,'known_input_truth_keys_absent':True,'observation_GH9_sha256':OBS_SHA,'bundle_sha256':BUNDLE_SHA,'conclusion_limits':['GH9 finite-source convergence failed and is not treated as converged','M0 results are finite-budget approximate inverse outcomes, not uniqueness or experimental accuracy','source seeds are different between conditions; seed comparisons are not paired','only FQ order changed; no full-band native window/grid-control input was available']}
 (OUT/'gh9_transfer_audit.json').write_text(json.dumps(output,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
 fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
 for ax,(a,b) in zip(axs,[('GH5','GH7'),('GH7','GH9')]):
  delta=np.abs(spectra[b]-spectra[a])
  for i in range(5):ax.plot(axis,delta[i],lw=.8,label=f'ROI {i+1}')
  ax.axhline(2e-5,color='black',ls='--',lw=.8,label='2e-5 threshold')
  ax.set_ylabel(f'|R({b}) − R({a})|');ax.set_title(f'{a} to {b}: quadrature-only full-band difference');ax.grid(alpha=.22)
 axs[0].legend(ncol=6,fontsize=8,loc='upper right');axs[-1].set_xlabel('Wavelength (nm)');fig.tight_layout();fig.savefig(OUT/'quadrature_spectrum_difference.png',bbox_inches='tight');plt.close(fig)
 fig,axs=plt.subplots(1,2,figsize=(11,4),sharex=True,sharey=True)
 for ax,seed in zip(axs,SEEDS_GH9):
  folder=V4/f'inverse/FQ_GH9/seed_{seed}'
  with np.load(folder/'joint_spectra.npz',allow_pickle=False) as z:res=np.asarray(z['residual']);wave=np.asarray(z['wavelength_nm'])
  for i,row in enumerate(res):ax.plot(wave,row,lw=.7,label=f'ROI {i+1}')
  ax.set_title(f'GH9 M0 residuals, seed {seed}');ax.set_xlabel('Wavelength (nm)');ax.grid(alpha=.22)
 axs[0].set_ylabel('Predicted − observed reflectance');axs[1].legend(ncol=5,fontsize=8,loc='upper center');fig.tight_layout();fig.savefig(OUT/'gh9_m0_residuals.png',bbox_inches='tight');plt.close(fig)
 archive_paths={'v3':ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v3/archives/gh9_full_repro_bundle.tar.gz','v4':ROOT/'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v4/archives/gh9_inverse_bundle.tar.gz'}
 archive_hashes={k:sha(v) for k,v in archive_paths.items()}
 if archive_hashes!=BUNDLE_SHA: raise ValueError(f'archive SHA mismatch: {archive_hashes}')
 output_files=['gh9_transfer_audit.json','spectrum_comparison_by_roi.csv','inverse_seed_summary.csv','gh9_residual_by_roi.csv','quadrature_spectrum_difference.png','gh9_m0_residuals.png']
 manifest={'task':'OAP input numerical sensitivity transfer GH9 post-run audit','version':'v5','audit_script':str(Path(__file__).relative_to(ROOT)),'audit_script_sha256':sha(Path(__file__)),'python_version':__import__('sys').version.split()[0],'numpy_version':np.__version__,'matplotlib_version':plt.matplotlib.__version__,'input_hashes':{'F0_GH5':input_hashes['GH5'],'FQ_GH7':input_hashes['GH7'],'FQ_GH9':input_hashes['GH9'],'GH9_observation':sha(ROOT/'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/data/observations_GH9.npz')},'bundle_hashes':archive_hashes,'output_hashes':{name:sha(OUT/name) for name in output_files},'remote_check':{'host':'cvm-para-ubuntu-20261020195904','machine_id':'0e62539d025cd1a765069ab2265665d0','gpu_uuid':'GPU-3f0da1c6-ece1-6a02-7620-5f505adf84f8','disk_uuid':'f6a39a1f-2c71-43c1-af42-23c865183f5d','task_processes_active':False,'gpu_utilization_percent':0,'gpu_memory_used_mib':0,'available_disk_gb':4.7}}
 (OUT/'analysis_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({'audit':str(OUT/'gh9_transfer_audit.json'),'spectra':comparisons,'gh9_nodes':nodes,'GH9_inverse':[(x['seed'],x['rmse'],x['max_abs']) for x in inv if x['case']=='FQ_GH9']},ensure_ascii=False))
if __name__=='__main__':main()
