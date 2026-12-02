"""Sealed blind search: observations/standard only; no generated sample coefficients."""
import os,sys,json,time,hashlib,argparse
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution,least_squares
from forward_model import Dataset,LO,HI,SCALE,coefficients,residual_and_jac
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1';P=Path(__file__).resolve().parent;pa=argparse.ArgumentParser();pa.add_argument('case',choices=['wedge_full','parallel_full','wedge_cut']);pa.add_argument('--generations',type=int,default=40);pa.add_argument('--local-nfev',type=int,default=100);a=pa.parse_args();O=B/'run_v2'/a.case;O.mkdir(parents=True,exist_ok=False);t0=time.perf_counter();src=B/('observation_parallel_aligned.npz' if a.case=='parallel_full' else 'observation_wedge.npz');band=(220.,580.) if a.case=='wedge_cut' else (200.,600.);d=Dataset(src,band=band,stride=16);rng=np.random.default_rng(20261011)
def save(name,data):
 tmp=O/(name+'.tmp');tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8');tmp.replace(O/name)
def notify(stage,**x):
 k={'stage':stage,'elapsed_s':time.perf_counter()-t0,**x};save('progress.json',k);
 with (O/'search_log.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(k,ensure_ascii=False)+'\n');f.flush()
 print(json.dumps(k),flush=True)
manifest={'case':a.case,'input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'seed':20261011,'bounds_LO':LO.tolist(),'bounds_HI':HI.tolist(),'NAMES':['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'],'coarse_grid':501,'film_template_fractions':[[.2,.8,.7,.3],[.8,.2,.3,.7],[.5,.5,.5,.5]],'population':56,'generations':a.generations,'local_max_nfev':a.local_nfev,'max_local_starts':12,'objective_native_stride':16,'native_points_fit':len(d.w),'band_nm':band,'bands':'220-580 is detector-FFT post-selection only','weight':'fixed variance of observed sample+standard shot/dark/read in common-T scenario; no division by standard','forward':'13-path complex uniform disk, no sample-truth coefficient or candidate spatial correction; point frequency approximation to finite scan','no_truth_read':True,'initialization':'bounds-only templates and seeded random; no truth seeds','candidate_evaluations_exclude_analytic_TMM_partial_calls':True};save('manifest.json',manifest);notify('coarse_start')
# At zero slope all 5 candidate spectra are identical. Algebra collapses the weighted residual over ROIs.
s=d.standard/d.sigma[:,None];o=d.sample/d.sigma[:,None];A=np.sum(abs(s)**2,axis=0);Bcross=np.sum(o*np.conj(s),axis=0);C=np.sum(abs(o)**2);grid=np.linspace(95,105,501);profiles=[];seeds=[];templates=manifest['film_template_fractions']
for k,fr in enumerate(templates):
 film=LO[3:]+np.asarray(fr)*(HI[3:]-LO[3:]);r0,tt,rw=coefficients(d.w,film);U=np.exp(1j*4*np.pi*grid[:,None]*1000/d.w[None,:]);q=(-r0*rw)[None,:]*U;rr=r0[None,:]+(tt*rw)[None,:]*U*(1-q**12)/(1-q);cost=(C+np.sum(A[None,:]*abs(rr)**2+2*np.real(Bcross[None,:]*np.conj(rr)),axis=1))/(2*5*len(d.w));profiles.append(cost);minima=[i for i in range(1,500) if cost[i]<=cost[i-1] and cost[i]<=cost[i+1]]+[0,500]
 for i in sorted(minima,key=lambda x:cost[x])[:4]:seeds.append(np.r_[grid[i],0.,0.,film])
 notify('coarse_template',template=k+1)
# Verify vectorized coarse calculation against direct complex objective.
check=[]
for v in seeds[:3]:
 i=int(round((v[0]-95)/.02));check.append(abs(d.cost(v)-profiles[0][i]))
if max(check)>1e-10:raise RuntimeError('coarse algebra mismatch')
pop=rng.uniform(LO,HI,size=(56,7));pop[:len(seeds)]=seeds;np.savez_compressed(O/'initialization.npz',population=pop,profile_L_um=grid,profile_cost=np.array(profiles));gen=0
def cb(x,conv):
 global gen
 gen+=1;notify('DE',generation=gen,objective=float(d.cost(x)),convergence=float(conv))
res=differential_evolution(d.cost,list(zip(LO,HI)),init=pop,seed=20261011,maxiter=a.generations,tol=0.,atol=0.,updating='deferred',polish=False,callback=cb);save('global.json',{'parameters':res.x.tolist(),'objective':float(res.fun),'success':bool(res.success),'message':str(res.message),'generations':int(res.nit),'population':res.population.tolist(),'population_energies':res.population_energies.tolist(),'calls_so_far':d.calls});notify('DE_done',objective=float(res.fun),generations=int(res.nit))
pool=list(res.population[np.argsort(res.population_energies)])+seeds+list(pop);costs=np.array([d.cost(v) for v in pool]);chosen=[];keys=set()
for i in np.argsort(costs):
 u=np.array(pool[i]);key=round(float(u[0]),2)
 if key not in keys:chosen.append(u);keys.add(key)
 if len(chosen)==12:break
records=[]
for i,start in enumerate(chosen):
 cache={}
 def ev(x):
  key=np.ascontiguousarray(x).tobytes()
  if key not in cache:
   rr,jj=residual_and_jac(d,x*SCALE);cache.clear();cache[key]=(rr,jj*SCALE[None,:])
  return cache[key]
 try:
  fit=least_squares(lambda x:ev(x)[0],start/SCALE,jac=lambda x:ev(x)[1],bounds=(LO/SCALE,HI/SCALE),max_nfev=a.local_nfev,ftol=1e-10,xtol=1e-10,gtol=1e-10);rr,jj=ev(fit.x);row={'start':start.tolist(),'parameters':(fit.x*SCALE).tolist(),'objective':float(rr@rr),'success':bool(fit.success),'nfev':int(fit.nfev),'njev':int(fit.njev),'message':fit.message,'scaled_jacobian_singular_values':np.linalg.svd(jj,compute_uv=False).tolist()}
 except Exception as exc:row={'start':start.tolist(),'failed':str(exc),'objective':None}
 records.append(row);save('local_candidates.json',records);notify('local',candidate=i+1,total=len(chosen),objective=row['objective'])
good=sorted([v for v in records if v['objective'] is not None],key=lambda v:v['objective']);assert good
# Final native-grid fit of best subsampled basin; still no truth input.
full=Dataset(src,band=band,stride=1)
for row in good:row['native_pre_refine_objective']=full.cost(row['parameters'])
good.sort(key=lambda row:row['native_pre_refine_objective']);save('native_ranked_candidates.json',good);cache={}
def evfull(x):
 key=np.ascontiguousarray(x).tobytes()
 if key not in cache:
  rr,jj=residual_and_jac(full,x*SCALE);cache.clear();cache[key]=(rr,jj*SCALE[None,:])
 return cache[key]
notify('native_refine_start',native_points=len(full.w));fit=least_squares(lambda x:evfull(x)[0],np.array(good[0]['parameters'])/SCALE,jac=lambda x:evfull(x)[1],bounds=(LO/SCALE,HI/SCALE),max_nfev=a.local_nfev,ftol=1e-10,xtol=1e-10,gtol=1e-10);rr,jj=evfull(fit.x);out={'case':a.case,'parameters':(fit.x*SCALE).tolist(),'native_objective':float(rr@rr),'success':bool(fit.success),'nfev':int(fit.nfev),'njev':int(fit.njev),'message':fit.message,'scaled_jacobian_singular_values':np.linalg.svd(jj,compute_uv=False).tolist(),'selected_local_candidate':good[0],'n_local_candidates':len(records),'coarse_candidate_evaluations':1503,'subsample_forward_evaluations':d.calls,'full_forward_evaluations':full.calls,'total_elapsed_s':time.perf_counter()-t0,'sealed_without_truth_access':True};save('sealed_fit.json',out);notify('sealed',objective=out['native_objective'],parameters=out['parameters'])
