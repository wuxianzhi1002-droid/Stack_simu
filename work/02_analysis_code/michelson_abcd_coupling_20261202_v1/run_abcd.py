"""Four-group sealed search. Input only public measurement and independent coupling."""
import os,sys,json,time,hashlib,argparse
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution,least_squares
from fit_model import Model,m
from coupling_surrogate_v3 import Coupling
from coupling_second_v4 import Second
from shared_fts import SharedFTS
R=Path(__file__).resolve().parents[3];B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";pa=argparse.ArgumentParser();pa.add_argument("case",choices=["blind_1","blind_2","blind_3"]);pa.add_argument("group",choices=list("ABCD"));pa.add_argument("--generations",type=int,default=40);pa.add_argument("--local-nfev",type=int,default=100);a=pa.parse_args();O=B/"fits"/a.case/a.group;obs=B/"blind_observations"/a.case/"observation.npz";t0=time.perf_counter();rng=np.random.default_rng(20261011);
if a.group in "BD":
 assessment=B/"calibration_final_assessment.json"
 if not assessment.exists() or json.loads(assessment.read_text()).get("usable_for_blind") is not True:raise RuntimeError("reviewed independent coupling assessment required before B/D fitting")
coupling=Coupling() if a.group in "BD" else None;second=Second() if a.group in "BD" else None;d=Model(obs,a.group,coupling,16,second=second);O.mkdir(parents=True,exist_ok=False)
def save(name,data):
 tmp=O/(name+".tmp");tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf8");tmp.replace(O/name)
def log(stage,**kwargs):
 obj={"stage":stage,"seconds":time.perf_counter()-t0,**kwargs};save("progress.json",obj)
 with (O/"log.jsonl").open("a",encoding="utf8") as f:f.write(json.dumps(obj)+"\n")
 print(json.dumps(obj),flush=True)
save("manifest.json",{"observation_sha256":hashlib.sha256(obs.read_bytes()).hexdigest(),"film_measurement_sha256":hashlib.sha256((obs.parent/"film_measurement.json").read_bytes()).hexdigest(),"calibration_assessment_sha256":hashlib.sha256((B/"calibration_final_assessment.json").read_bytes()).hexdigest() if a.group in "BD" else None,"case":a.case,"group":a.group,"seed":20261011,"bounds_lo":m.LO.tolist(),"bounds_hi":m.HI.tolist(),"coarse_grid":501,"film_template_fractions":[[.2,.8,.7,.3],[.8,.2,.3,.7],[.5,.5,.5,.5]],"population":56,"generations":a.generations,"local_starts":12,"selection":"uniform native frequency stride16, same across groups","full_final":"native finite-window shared standard operator","no_private_path_access":True})
grid=np.linspace(95,105,501);profiles=[];seeds=[]
for fr in [[.2,.8,.7,.3],[.8,.2,.3,.7],[.5,.5,.5,.5]]:
 film=m.LO[3:]+np.asarray(fr)*(m.HI[3:]-m.LO[3:]);r0,tt,rw=m.coefficients(d.w,film);base=tt*rw;vals=[]
 for L in grid:
  unit=np.exp(1j*4*np.pi*L*1000/d.w);q=-r0*rw*unit;rr=np.broadcast_to(r0+base*unit*(1-q**12)/(1-q),(5,len(d.w))).astype(complex).copy()
  if coupling is not None:
   rr+=base[None,:]*unit[None,:]*(coupling(d.w,L,0,0)-1)
   rr+=(base*(-r0*rw))[None,:]*unit[None,:]**2*(second(d.w,L,0,0)-1)
  v=(d.sample+d.standard*rr)/d.sigma[:,None];cost=float(np.mean(np.abs(v)**2)/2)
  if d.prior:cost+=float(np.sum(((film-np.asarray(d.prior["measured_nm"]))/np.asarray(d.prior["sigma_nm"]))**2)/(2*5*d.nfull))
  vals.append(cost)
 vals=np.array(vals);profiles.append(vals);mins=[i for i in range(1,500) if vals[i]<=vals[i-1] and vals[i]<=vals[i+1]]+[0,500]
 for i in sorted(mins,key=lambda i:vals[i])[:4]:seeds.append(np.r_[grid[i],0,0,film])
 log("coarse_template",template=len(profiles))
assert abs(d.pointcost(seeds[0])-profiles[0][np.argmin(abs(grid-seeds[0][0]))])<1e-9
pop=rng.uniform(m.LO,m.HI,size=(56,7));pop[:len(seeds)]=seeds;np.savez_compressed(O/"initialization.npz",population=pop,profile_L_um=grid,profile_cost=np.array(profiles));gen=0
def cb(x,conv):
 global gen
 gen+=1;log("DE",generation=gen,objective=float(d.pointcost(x)),convergence=float(conv))
fit=differential_evolution(d.pointcost,list(zip(m.LO,m.HI)),init=pop,seed=20261011,maxiter=a.generations,tol=0,atol=0,updating="deferred",polish=False,callback=cb);save("global.json",{"parameters":fit.x.tolist(),"objective":float(fit.fun),"population":fit.population.tolist(),"energies":fit.population_energies.tolist(),"nfev":int(fit.nfev),"message":str(fit.message)})
pool=list(fit.population)+seeds+list(pop);vals=np.array([d.pointcost(x) for x in pool]);chosen=[];keys=set()
for idx in np.argsort(vals):
 u=np.array(pool[idx]);key=round(float(u[0]),2)
 if key not in keys:chosen.append(u);keys.add(key)
 if len(chosen)==12:break
records=[]
for i,start in enumerate(chosen):
 cache={}
 def ev(x):
  key=x.tobytes()
  if key not in cache:
   r,j=d.point_with_jac(x*m.SCALE);cache.clear();cache[key]=(r,j*m.SCALE[None,:])
  return cache[key]
 fit=least_squares(lambda x:ev(x)[0],start/m.SCALE,jac=lambda x:ev(x)[1],bounds=(m.LO/m.SCALE,m.HI/m.SCALE),max_nfev=a.local_nfev,ftol=1e-10,xtol=1e-10,gtol=1e-10);r=d.point(fit.x*m.SCALE);row={"start":start.tolist(),"parameters":(fit.x*m.SCALE).tolist(),"objective":float(r@r),"success":bool(fit.success),"nfev":int(fit.nfev),"message":fit.message};records.append(row);save("local_candidates.json",records);log("local",candidate=i+1,objective=row["objective"])
full=Model(obs,a.group,coupling,1,second=second)
for row in records:row["native_point_objective"]=float(full.pointcost(row["parameters"]))
records.sort(key=lambda row:row["native_point_objective"]);save("native_ranked_candidates.json",records);op=SharedFTS(np.load(obs)["standard_fft_full"]);assert np.max(abs(op.target_wave-full.w))<1e-8;log("finite_refine_start",standard_identity=op.standard_identity_error()[0]);
cache={}
def evfull(x):
 key=x.tobytes()
 if key not in cache:
  r,j=full.finite_with_jac(x*m.SCALE,op);cache.clear();cache[key]=(r,j*m.SCALE[None,:])
 return cache[key]
fit=least_squares(lambda x:evfull(x)[0],np.array(records[0]["parameters"])/m.SCALE,jac=lambda x:evfull(x)[1],bounds=(m.LO/m.SCALE,m.HI/m.SCALE),max_nfev=a.local_nfev,ftol=1e-9,xtol=1e-9,gtol=1e-9);r=full.finite(fit.x*m.SCALE,op);save("sealed_fit.json",{"parameters":(fit.x*m.SCALE).tolist(),"finite_objective":float(r@r),"success":bool(fit.success),"nfev":int(fit.nfev),"message":fit.message,"local_candidates":len(records),"coarse_evaluations":1503,"point_calls":d.calls,"native_calls":full.calls,"seconds":time.perf_counter()-t0,"truth_access":False});log("sealed",objective=float(r@r))
