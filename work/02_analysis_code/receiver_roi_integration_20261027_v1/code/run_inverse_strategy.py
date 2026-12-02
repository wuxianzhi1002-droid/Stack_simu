import argparse,hashlib,json,time,traceback
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution,least_squares
from inverse_backend_v2 import UnknownFilm,LO,HI,SCALE,NAMES
from qualification_v2 import qualify
from m0_provenance_bridge import verify_sources,gpu_source_hashes,availability

DE_MAX_GENERATIONS=60

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(path,obj):
 path=Path(path); tmp=path.with_suffix(path.suffix+'.tmp')
 tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8'); tmp.replace(path)
def notify(out,t0,stage,**kw):
 x={'stage':stage,'elapsed_seconds':time.perf_counter()-t0,**kw}; save(out/'progress.json',x); print(json.dumps(x,ensure_ascii=False),flush=True)
def validate_package(root):
 m=json.loads((root/'package_manifest.json').read_text(encoding='utf-8'))
 for rel,expected in m['files'].items():
  actual=sha(root/rel)
  if actual!=expected: raise RuntimeError(f'package SHA mismatch: {rel} {actual} != {expected}')
 return m

def profile_candidates(g,out,notify_fn):
 grid=np.linspace(95.,105.,501,dtype=np.float64)
 templates=[[.2,.8,.7,.3],[.8,.2,.3,.7],[.5,.5,.5,.5]]
 all_cost=[]; all_params=[]; seeds=[]
 for k,fraction in enumerate(templates):
  films=LO[3:]+np.asarray(fraction,dtype=np.float64)*(HI[3:]-LO[3:])
  cand=np.column_stack([grid,np.zeros((len(grid),2)),np.tile(films,(len(grid),1))])
  cost=g.energies(cand); all_cost.append(cost); all_params.append(cand)
  minima=[i for i in range(1,len(grid)-1) if cost[i]<=cost[i-1] and cost[i]<=cost[i+1]]+[0,len(grid)-1]
  for rank,i in enumerate(sorted(minima,key=lambda j:cost[j])[:4],1):
   seeds.append({'source':f'profile_template_{k+1}_minimum_{rank}','parameters':cand[i].tolist(),'profile_mse':float(cost[i]),'grid_index':int(i),'L_um':float(grid[i])})
  notify_fn('profile_scan',template=k+1,templates=3,grid_points=len(grid),profile_seeds=len(seeds))
 np.savez_compressed(out/'profile_scan.npz',L_grid_um=grid,parameters=np.stack(all_params),mse=np.stack(all_cost))
 save(out/'profile_seeds.json',seeds); return seeds

def select_pool(items,mode,limit=12):
 order=sorted(range(len(items)),key=lambda i:items[i]['mse']); chosen=[]; records=[]; rounded=set()
 for rank,i in enumerate(order,1):
  it=items[i]; u=np.asarray(it['parameters'],dtype=np.float64); dup=False; key=None; reason=None
  if mode=='round_L_0p01um':
   key=f'{round(float(u[0]),2):.2f}'; dup=key in rounded
   if dup: reason='same rounded L_um (0.01 um bins) as a lower-MSE selected candidate'
  elif mode=='exact_full_vector':
   dup=any(np.array_equal(u,np.asarray(items[j]['parameters'],dtype=np.float64)) for j in chosen)
   if dup: reason='bitwise-equal full seven-parameter vector as a lower-MSE selected candidate'
  else: raise ValueError(mode)
  accepted=False
  if not dup and len(chosen)<limit:
   chosen.append(i); accepted=True
   if mode=='round_L_0p01um': rounded.add(key)
  elif not reason: reason=f'candidate cap {limit} reached'
  records.append({'rank_by_MSE':rank,'pool_index':i,'source':it['source'],'MSE':float(it['mse']),'parameters':u.tolist(),'dedup_key':key,'accepted':accepted,'rejection_reason':reason})
 return [items[i] for i in chosen],records

def main(args):
 root=args.root.resolve(); out=args.output.resolve()
 if out.exists(): raise FileExistsError(f'refusing overwrite {out}')
 out.mkdir(parents=True); t0=time.perf_counter()
 def n(stage,**kw): notify(out,t0,stage,**kw)
 try:
  n('initializing',variant=args.variant,case_id=args.case_id,seed=args.seed)
  package=validate_package(root)
  known_path=Path(args.known_config).resolve(); obs_path=Path(args.observations_path).resolve()
  task_manifest_path=Path(args.task_input_manifest).resolve()
  runs_root=(root/'runs').resolve()
  for pth in (known_path,obs_path,task_manifest_path):
   if not pth.is_relative_to(runs_root): raise RuntimeError(f'task input outside run output root: {pth}')
  task_manifest=json.loads(task_manifest_path.read_text(encoding='utf-8'))
  obs_sha=sha(obs_path); known_sha=sha(known_path)
  if task_manifest.get('task')!='TASK_OAP_TILT_DEFAULT_20261026_01': raise RuntimeError('task input manifest identity mismatch')
  if task_manifest.get('observation_file')!=str(obs_path) or task_manifest.get('observation_sha256')!=obs_sha: raise RuntimeError('observation identity mismatch')
  if task_manifest.get('known_file')!=str(known_path) or task_manifest.get('known_sha256')!=known_sha: raise RuntimeError('known-only config identity mismatch')
  if task_manifest.get('reference_calibration_sha256')!=sha(root/'data/reference_calibration.npz'): raise RuntimeError('fixed reference calibration identity mismatch')
  if task_manifest.get('instrument_sha256')!=sha(root/'data/instrument.json') or task_manifest.get('instrument_npz_sha256')!=sha(root/'data/instrument.npz'): raise RuntimeError('instrument identity mismatch')
  if task_manifest.get('seeds')!=[2026102601,2026102602] or args.seed not in task_manifest['seeds']: raise RuntimeError('seed not in task authorization')
  known=json.loads(known_path.read_text(encoding='utf-8'))
  forbidden={'gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm','case','truth','film_nm'}
  if forbidden & set(known): raise RuntimeError(f'unknown fit/truth keys: {sorted(forbidden & set(known))}')
  g=UnknownFilm(config=known,backend='cuda',chunk=2)
  with np.load(obs_path,allow_pickle=False) as d:
   axis=d['wavelength_nm']; spectra=d['spectra']
   if not np.array_equal(axis,g.b.axis): raise ValueError('observation wavelength axis differs from M0')
   g.b.set_observations(spectra)
  if g.b.observed.shape!=(5,20001) or float(g.b.axis[0])!=200 or float(g.b.axis[-1])!=600: raise ValueError('expected 5 ROI, 200–600 nm, 20001 points')
  n('qualifying_new_callbacks'); q0=g.forward_candidates; qualification=qualify(g,out)
  if not qualification.get('passed'): raise RuntimeError('callback qualification returned false')
  qcalls=g.forward_candidates-q0; runtime=availability()
  manifest={'task':'TASK_OAP_TILT_DEFAULT_20261026_01','followup_task':'TASK_OAP_TILT_DE60_20261026_01','case_id':args.case_id,'stage':args.stage,'variant':args.variant,'seed':args.seed,'observation_file':str(obs_path),'observation_sha256':obs_sha,'known_sha256':known_sha,'task_input_manifest_sha256':sha(task_manifest_path),'generation_config_sha256':task_manifest['config_sha256'],'fullband_sha256':task_manifest['fullband_sha256'],'instrument_sha256':sha(root/'data/instrument.json'),'instrument_npz_sha256':sha(root/'data/instrument.npz'),'reference_calibration_sha256':sha(root/'data/reference_calibration.npz'),'code_files_sha256':package['code_files_sha256'],'frozen_files_sha256':verify_sources(),'runtime':runtime,'parameters':NAMES,'bounds':[LO.tolist(),HI.tolist()],'population_size':56,'generation_limit':DE_MAX_GENERATIONS,'DE_tol':1e-8,'DE_atol':0,'updating':'deferred','vectorized':True,'polish':False,'local_random_starts':4,'local_max_nfev':100,'local_ftol':1e-11,'local_xtol':1e-11,'local_gtol':1e-10,'precision':'float64/complex128','GPU_batch_chunk':2,'M0':'TMM + local wedge + uniform circular ROI average; no full-spatial forward','truth_access':'none; no generation file or recovered parameter passed to optimizer','DE_initialization':'fresh seeded bounds-uniform 56x7; same RNG order for every strategy','profile_scan':'3 fixed film-fraction templates x 501-point L grid; local starts only after DE' if args.variant in ('S_init','S_both') else 'not used','dedup':'round(L_um,2)' if args.variant=='S_init' else 'exact full seven-vector' if args.variant in ('S_dedup','S_both') else 'round(L_um,2)','max_local_candidates':12}
  save(out/'manifest.json',manifest); n('qualified',qualification_calls=qcalls,runtime=runtime)
  rng=np.random.default_rng(args.seed); population=rng.uniform(LO,HI,size=(56,7)); extra=rng.uniform(LO,HI,size=(4,7))
  np.savez_compressed(out/'initialization.npz',population=population,extra_local_starts=extra)
  gen=0; de_start=time.perf_counter(); trace=out/'de_trace.jsonl'
  def callback(x,conv):
   nonlocal gen
   gen+=1; item={'generation':gen,'max_generations':DE_MAX_GENERATIONS,'convergence':float(conv),'elapsed_seconds':time.perf_counter()-t0}
   with trace.open('a',encoding='utf-8') as f: f.write(json.dumps(item)+'\n')
   n('global_DE',generation=gen,total=DE_MAX_GENERATIONS,convergence=float(conv))
  de=differential_evolution(lambda x:g.energies(x.T),list(zip(LO,HI)),init=population,seed=args.seed,maxiter=DE_MAX_GENERATIONS,tol=1e-8,atol=0,updating='deferred',vectorized=True,polish=False,callback=callback)
  de_seconds=time.perf_counter()-de_start
  save(out/'global.json',{'parameters':de.x.tolist(),'MSE':float(de.fun),'success':bool(de.success),'message':str(de.message),'generations':int(de.nit),'population':de.population.tolist(),'population_energies':de.population_energies.tolist()})
  items=[]
  for rank,i in enumerate(np.argsort(de.population_energies)[:8],1): items.append({'source':f'DE_best_{rank}','parameters':de.population[i].tolist()})
  for i,u in enumerate(extra,1): items.append({'source':f'fresh_random_local_{i}','parameters':u.tolist()})
  profile_seconds=0.0; pcount=0
  if args.variant in ('S_init','S_both'):
   pstart=time.perf_counter(); prof=profile_candidates(g,out,n); pcount=len(prof); profile_seconds=time.perf_counter()-pstart
   for item in prof: items.append({'source':item['source'],'parameters':item['parameters']})
  costs=g.energies(np.stack([it['parameters'] for it in items]))
  for it,cost in zip(items,costs): it['mse']=float(cost)
  mode='round_L_0p01um' if args.variant=='S_init' else 'exact_full_vector'
  chosen,selection=select_pool(items,mode,12)
  selected=[{**it,'MSE':it['mse']} for it in chosen]
  save(out/'candidate_selection.json',{'dedup_mode':mode,'pool_count':len(items),'selected_count':len(chosen),'selected':selected,'ranked_pool':selection})
  if not chosen: raise RuntimeError('no local starts selected')
  local_start=time.perf_counter(); rows=[]
  for i,item in enumerate(chosen,1):
   start=np.asarray(item['parameters'],dtype=np.float64)
   fit=least_squares(lambda x:g.evaluate_local(x)[0],start/SCALE,jac=lambda x:g.evaluate_local(x)[1],bounds=(LO/SCALE,HI/SCALE),max_nfev=100,ftol=1e-11,xtol=1e-11,gtol=1e-10)
   residual,jac=g.evaluate_local(fit.x)
   row={'rank':i,'start_source':item['source'],'start_parameters':start.tolist(),'parameters':(fit.x*SCALE).tolist(),'success':bool(fit.success),'nfev':int(fit.nfev),'njev':int(fit.njev),'message':str(fit.message),'RMSE':float(np.sqrt(np.mean(residual**2))),'max_abs_residual':float(np.max(np.abs(residual))),'scaled_Jacobian_singular_values':np.linalg.svd(jac,compute_uv=False).tolist()}
   rows.append(row); save(out/'local_candidates.json',rows); n('local_fit',candidate=i,total=len(chosen),RMSE=row['RMSE'],success=row['success'])
  local_seconds=time.perf_counter()-local_start; rows.sort(key=lambda r:r['RMSE']); save(out/'local_candidates.json',rows)
  best=rows[0]; pred=g.b.host(g.predict(np.asarray(best['parameters'])[None])[0]); obs=g.b.host(g.b.observed)
  np.savez_compressed(out/'joint_spectra.npz',wavelength_nm=g.b.axis,observed=obs,predicted=pred,residual=pred-obs)
  summary={'stage':'completed','variant':args.variant,'case_id':args.case_id,'seed':args.seed,'best':best,'local_candidate_count':len(rows),'DE_success':bool(de.success),'DE_message':str(de.message),'DE_generations':int(de.nit),'DE_seconds':de_seconds,'profile_seconds':profile_seconds,'profile_seed_count':pcount,'local_fit_seconds':local_seconds,'total_seconds':time.perf_counter()-t0,'forward_candidates_total':int(g.forward_candidates),'qualification_forward_candidates':int(qcalls),'spatial_forward_calls':0,'observation_shape':list(obs.shape),'wavelength_range_nm':[float(g.b.axis[0]),float(g.b.axis[-1])],'finite_arrays':bool(np.isfinite(obs).all() and np.isfinite(pred).all() and np.isfinite(pred-obs).all()),'limits':'M0 approximate inverse; finite search is not global uniqueness or experimental accuracy'}
  save(out/'summary.json',summary); n('completed',RMSE=best['RMSE'],DE_success=bool(de.success),local_candidate_count=len(rows))
 except Exception as e:
  n('failed',exception_type=type(e).__name__,error=str(e),traceback=traceback.format_exc()); raise
if __name__=='__main__':
 ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); ap.add_argument('--case-id',required=True); ap.add_argument('--stage',required=True); ap.add_argument('--variant',choices=['S_init','S_dedup','S_both'],required=True); ap.add_argument('--observations-path',required=True); ap.add_argument('--known-config',required=True); ap.add_argument('--task-input-manifest',required=True); ap.add_argument('--seed',type=int,required=True); main(ap.parse_args())