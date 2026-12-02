"""Eight-parameter strict GPU profile-nuisance optimizer for V19."""
from __future__ import annotations
import time
from collections import defaultdict
from dataclasses import dataclass
import numpy as np
from scipy.optimize import differential_evolution,least_squares
from scipy.stats import qmc
import tmm_joint_inversion_v12 as v12
from v10_gpu.global_search import robust_objective_batch_device
from .wavelength_profile_backend import (
    PROFILE_CURVE_BOUND_NM,controls_to_coefficients,controls_to_curve,
    nuisance_boundary_metrics,
)

STRUCTURAL_COUNT=5
NUISANCE_COUNT=3
TOTAL_COUNT=8

def bounds_arrays():
    lo,hi=v12.bounds_arrays()
    return np.r_[lo,np.full(3,-PROFILE_CURVE_BOUND_NM)],np.r_[hi,np.full(3,PROFILE_CURVE_BOUND_NM)]

def latin_population(seed,size):
    lo,hi=bounds_arrays()
    sample=qmc.LatinHypercube(d=TOTAL_COUNT,seed=int(seed)).random(n=int(size))
    return qmc.scale(sample,lo,hi)

def select_candidates(population,energies,count):
    lo,hi=bounds_arrays();span=hi-lo;selected=[];scaled=[]
    for idx in np.argsort(np.asarray(energies,dtype=np.float64)):
        row=np.asarray(population[idx],dtype=np.float64)
        q=(row-lo)/span
        if all(np.linalg.norm(q-old)>=0.03 for old in scaled):
            selected.append((row,int(idx),float(energies[idx])));scaled.append(q)
        if len(selected)>=int(count):break
    return selected

class ProfilePopulationObjective:
    def __init__(self,backend,observed,scale,indices,fixed_angle,config):
        self.backend=backend;self.cp=backend.cp;self.scale=float(scale);self.loss=str(config.loss)
        self.angle=float(fixed_angle);self.lo,self.hi=bounds_arrays();self.span=self.hi-self.lo
        self.margin=float(config.boundary_margin_fraction);self.weight=float(config.boundary_penalty_weight)
        ids=np.asarray(indices,dtype=np.int64);obs=np.asarray(observed,dtype=np.float64)
        with backend.device:
            self.observed=self.cp.asarray(obs[ids],dtype=self.cp.float64)
            self.indices=self.cp.asarray(ids,dtype=self.cp.int64)
            self.lo5=self.cp.asarray(self.lo[:5],dtype=self.cp.float64)
            self.span5=self.cp.asarray(self.span[:5],dtype=self.cp.float64)
        self.profiles=defaultdict(lambda:{"calls":0,"candidates":0,"batch_sizes":[],"wall_s":0.0,"gpu_s":0.0})
        self.phase="unspecified"
    def set_phase(self,phase):self.phase=str(phase)
    def _normalize(self,values):
        a=np.asarray(values,dtype=np.float64)
        if a.ndim==1 and a.shape==(TOTAL_COUNT,):a=a[None,:]
        elif a.ndim==2 and a.shape[0]==TOTAL_COUNT:a=a.T
        elif not(a.ndim==2 and a.shape[1]==TOTAL_COUNT):raise ValueError(f"expected 8D population, got {a.shape}")
        a=np.ascontiguousarray(a)
        if np.any(~np.isfinite(a)) or np.any(a<self.lo) or np.any(a>self.hi):raise ValueError("invalid profile population")
        return a
    def __call__(self,values):
        started=time.perf_counter();host=self._normalize(values);row=self.profiles[self.phase]
        row["calls"]+=1;row["candidates"]+=len(host);row["batch_sizes"].append(len(host));cp=self.cp
        with self.backend.device:
            e0,e1=(cp.cuda.Event() for _ in range(2));e0.record()
            physical=cp.asarray(host[:,:5],dtype=cp.float64)
            controls=cp.asarray(host[:,5:],dtype=cp.float64)
            full=cp.concatenate((physical,cp.full((len(host),1),self.angle,dtype=cp.float64)),axis=1)
            prediction=self.backend.predict_batch_profile_device(full,controls)
            residual=(prediction[:,self.indices]-self.observed[None,:])/self.scale
            spectrum=robust_objective_batch_device(residual,self.loss,cp)
            normalized=(physical-self.lo5[None,:])/self.span5[None,:]
            distance=cp.minimum(normalized,1.0-normalized)
            severity=cp.sum(cp.square(cp.clip((self.margin-distance)/self.margin,0.0,1.0)),axis=1)
            result_device=spectrum*(1.0+self.weight*severity)
            e1.record();e1.synchronize();row["gpu_s"]+=float(cp.cuda.get_elapsed_time(e0,e1))/1000.0
            result=cp.asnumpy(result_device).astype(np.float64,copy=False)
        row["wall_s"]+=time.perf_counter()-started
        if result.shape!=(len(host),) or np.any(~np.isfinite(result)):raise FloatingPointError("profile objective invalid")
        return result
    def profile(self):
        result={}
        for name,item in self.profiles.items():
            sizes=item["batch_sizes"]
            result[name]={
                "objective_calls":item["calls"],"candidate_evaluations":item["candidates"],
                "actual_batch_sizes":sizes,"min_batch_size":min(sizes) if sizes else 0,
                "max_batch_size":max(sizes) if sizes else 0,
                "mean_batch_size":float(np.mean(sizes)) if sizes else 0.0,
                "gpu_objective_time_s":item["gpu_s"],"objective_wall_time_s":item["wall_s"],
            }
        return result

@dataclass
class Evaluation:
    key:bytes
    solver:np.ndarray
    physical:np.ndarray
    full:np.ndarray
    controls:np.ndarray
    coefficients:np.ndarray
    prediction:np.ndarray
    residual:np.ndarray
    jacobian:np.ndarray

class ProfileCache:
    def __init__(self,backend,observed,scale,angle):
        self.backend=backend;self.observed=np.asarray(observed,dtype=np.float64);self.scale=float(scale);self.angle=float(angle)
        self.lo,self.hi=bounds_arrays();self.span=self.hi-self.lo;self.cached=None
        self.evaluations=self.hits=self.residual_calls=self.jacobian_calls=0;self.runtime_s=0.0
    def to_solver(self,physical):return np.clip((np.asarray(physical)-self.lo)/self.span,0.0,1.0)
    def from_solver(self,solver):return self.lo+np.asarray(solver)*self.span
    def evaluate(self,solver):
        z=np.ascontiguousarray(np.asarray(solver,dtype=np.float64))
        if z.shape!=(TOTAL_COUNT,) or np.any(~np.isfinite(z)):raise ValueError("profile local requires eight normalized values")
        key=z.tobytes()
        if self.cached is not None and key==self.cached.key:self.hits+=1;return self.cached
        steps=np.full(TOTAL_COUNT,1e-6);plus=np.repeat(z[None,:],TOTAL_COUNT,axis=0);minus=plus.copy();ii=np.arange(TOTAL_COUNT)
        plus[ii,ii]=np.minimum(1.0,z+steps);minus[ii,ii]=np.maximum(0.0,z-steps)
        den=plus[ii,ii]-minus[ii,ii];batch_solver=np.vstack((z[None,:],plus,minus));physical=self.from_solver(batch_solver)
        full=np.c_[physical[:,:5],np.full(1+2*TOTAL_COUNT,self.angle)]
        started=time.perf_counter();spectra=self.backend.predict_batch_profile(full,physical[:,5:]);self.runtime_s+=time.perf_counter()-started
        residuals=(spectra-self.observed[None,:])/self.scale
        jac=((residuals[1:1+TOTAL_COUNT]-residuals[1+TOTAL_COUNT:])/den[:,None]).T
        if np.any(~np.isfinite(residuals)) or np.any(~np.isfinite(jac)):raise FloatingPointError("profile cache NaN/Inf")
        controls=physical[0,5:];coeff=controls_to_coefficients(controls)
        self.cached=Evaluation(key,z.copy(),physical[0].copy(),full[0].copy(),controls.copy(),coeff.copy(),spectra[0].copy(),residuals[0].copy(),jac)
        self.evaluations+=1;return self.cached
    def residual(self,z):self.residual_calls+=1;return self.evaluate(z).residual
    def jacobian(self,z):self.jacobian_calls+=1;return self.evaluate(z).jacobian
    def snapshot(self):return {
        "local_batch_size":17,"actual_gpu_batch_evaluations":self.evaluations,"cache_hits":self.hits,
        "residual_calls":self.residual_calls,"jacobian_calls":self.jacobian_calls,"gpu_batch_runtime_s":self.runtime_s}

def rank_attempts(attempts,config):
    enriched=[]
    for source in attempts:
        row=dict(source);boundary=v12.boundary_metrics(np.asarray(row["final_physical"][:5]),config.boundary_margin_fraction)
        grade,quality=v12._quality({**row,"final_free":row["final_physical"][:5]},config)
        row.update(boundary=boundary,quality_grade=grade,quality_class=quality);enriched.append(row)
    valid=[r for r in enriched if np.isfinite(r["spectrum_cost"]) and np.isfinite(r["optimality"]) and int(r["status"])>=0]
    if not valid:raise RuntimeError("no valid profile candidate")
    minimum=min(r["spectrum_cost"] for r in valid);tol=max(abs(minimum)*config.spectrum_equivalence_rtol,1e-12)
    equivalent=[r for r in valid if r["spectrum_cost"]<=minimum+tol]
    min_candidate=min(valid,key=lambda r:(r["spectrum_cost"],r["call_index"]))
    selected=min(equivalent,key=lambda r:(r["quality_grade"],r["boundary"]["severity"],len(r["boundary"]["boundary_hits"]),r["optimality"],r["spectrum_cost"],r["call_index"]))
    return selected,{
        "attempts":enriched,"minimum_spectrum_cost":minimum,"equivalent_candidate_count":len(equivalent),
        "spectrum_equivalence_rtol":config.spectrum_equivalence_rtol,
        "boundary_preference_changed_selection":selected["call_index"]!=min_candidate["call_index"],
        "reason":"unchanged V18 strict spectrum equivalence ranking; structural boundary preference only",
    }

def matrix_diagnostics(jac):
    m=np.asarray(jac,dtype=np.float64);s=np.linalg.svd(m,compute_uv=False)
    return {"parameter_order":list(v12.FREE_PARAMS)+["b_minus_nm","b_mid_nm","b_plus_nm"],
            "local_batch_size":17,"singular_values":s,
            "condition_number":None if s[-1]==0 else float(s[0]/s[-1]),
            "smallest_singular_value":float(s[-1])}

def fit_profile(measurement,config,seed,gpu,cpu):
    observed=np.asarray(measurement["spectrum"],dtype=np.float64);scale=v12.v10.robust_scale(observed)
    pop_size=config.global_popsize*TOTAL_COUNT;population=latin_population(seed,pop_size)
    indices=np.arange(0,len(observed),max(1,int(config.global_stride)))
    objective=ProfilePopulationObjective(gpu,observed,scale,indices,measurement["fixed_angle_deg"],config)
    objective.set_phase("initial_audit");initial=objective(population.T);objective.set_phase("differential_evolution")
    started=time.perf_counter()
    de=differential_evolution(objective,bounds=list(zip(*bounds_arrays())),strategy="best1bin",
        maxiter=int(config.global_maxiter),popsize=int(config.global_popsize),tol=1e-7,
        mutation=(0.5,1.0),recombination=0.7,seed=int(seed),polish=False,init=population,
        updating="deferred",vectorized=True,workers=1)
    global_runtime=time.perf_counter()-started
    candidates=select_candidates(de.population,de.population_energies,config.multistarts)
    if len(candidates)!=config.multistarts:raise RuntimeError("not enough profile candidates")
    cache=ProfileCache(gpu,observed,scale,measurement["fixed_angle_deg"]);attempts=[];started=time.perf_counter()
    for call,(start,pop_index,energy) in enumerate(candidates,1):
        result=least_squares(cache.residual,x0=cache.to_solver(start),jac=cache.jacobian,
            bounds=(np.zeros(TOTAL_COUNT),np.ones(TOTAL_COUNT)),loss=config.loss,
            max_nfev=config.max_nfev,x_scale=1.0,ftol=1e-8,xtol=1e-8,gtol=config.local_gtol)
        ev=cache.evaluate(result.x)
        attempts.append({"call_index":call,"population_index":pop_index,"global_total_objective":energy,
            "final_solver":np.asarray(result.x),"final_physical":ev.physical.copy(),
            "success":bool(result.success),"status":int(result.status),"message":str(result.message),
            "spectrum_cost":float(result.cost),"optimality":float(result.optimality),
            "nfev":int(result.nfev),"njev":None if result.njev is None else int(result.njev)})
    local_runtime=time.perf_counter()-started
    selected,ranking=rank_attempts(attempts,config);ev=cache.evaluate(selected["final_solver"])
    cpu_prediction=cpu.predict_batch_profile(ev.full[None,:],ev.controls[None,:])[0]
    delta=ev.prediction-cpu_prediction;rmse=float(np.sqrt(np.mean(delta*delta)));max_abs=float(np.max(np.abs(delta)))
    closure={"rmse":rmse,"max_abs":max_abs,"nan_inf_count":int(delta.size-np.isfinite(delta).sum()),
             "pass":bool(rmse<=1e-10 and max_abs<=1e-8 and np.all(np.isfinite(delta)))}
    if not closure["pass"]:raise RuntimeError(f"profile CPU/GPU closure failed: {closure}")
    curve=controls_to_curve(ev.controls,gpu.x)
    return {
        "selected":selected,"ranking":ranking,"structural_parameters":ev.physical[:5],
        "full_parameters":ev.full,"nuisance_controls_nm":ev.controls,"nuisance_coefficients_nm":ev.coefficients,
        "profile_curve_peak_nm":float(np.max(np.abs(curve))),
        "nuisance_boundary":nuisance_boundary_metrics(ev.controls,ev.coefficients),
        "prediction":ev.prediction,"exact_rmse":float(np.sqrt(np.mean((ev.prediction-observed)**2))),
        "diagnostics":matrix_diagnostics(ev.jacobian),"closure":closure,"cache":cache.snapshot(),
        "global_profile":objective.profile(),"global_runtime_s":global_runtime,
        "local_runtime_s":local_runtime,"population_size":pop_size,
        "de_nit":int(de.nit),"de_nfev":int(de.nfev),"initial_objective_finite":bool(np.all(np.isfinite(initial))),
    }
