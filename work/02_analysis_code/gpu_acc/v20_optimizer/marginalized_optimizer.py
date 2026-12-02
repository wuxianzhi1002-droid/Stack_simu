"""Five-parameter strict GPU inversion marginalized over an external curve pool."""
from __future__ import annotations
import time
from collections import defaultdict
from dataclasses import dataclass
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import differential_evolution,minimize
import tmm_joint_inversion_v12 as v12
from v10_gpu.global_search import robust_objective_batch_device

PAIR_CHUNK_SIZE=256

def _stable_nll_device(component_costs,log_weights,cp):
    terms=log_weights[None,:]-component_costs
    anchor=cp.max(terms,axis=1,keepdims=True)
    return -(anchor[:,0]+cp.log(cp.sum(cp.exp(terms-anchor),axis=1)))

class MarginalPoolEngine:
    def __init__(self,backend,curves,weights,pair_chunk_size=PAIR_CHUNK_SIZE):
        self.backend=backend;self.cp=backend.cp;self.device=backend.device
        q=np.asarray(curves,dtype=np.float64);w=np.asarray(weights,dtype=np.float64)
        if q.ndim!=2 or q.shape[1]!=backend.contract.reported_nm.size or len(q)<2 or np.any(~np.isfinite(q)):
            raise ValueError("pool curves must have shape (M,N_reported)")
        if w.shape!=(len(q),) or np.any(~np.isfinite(w)) or np.any(w<0) or not np.any(w>0):
            raise ValueError("pool weights invalid")
        w=w/w.sum();self.curves=q;self.weights=w;self.M=len(q);self.pair_chunk_size=int(pair_chunk_size)
        if self.pair_chunk_size<self.M: raise ValueError("pair chunk must hold at least one full nuisance pool")
        self.candidate_chunk=max(1,self.pair_chunk_size//self.M)
        with self.device:
            self.curves_device=self.cp.asarray(q,dtype=self.cp.float64)
            self.log_weights_device=self.cp.asarray(np.where(w>0,np.log(w),-np.inf),dtype=self.cp.float64)
            self.synchronize()
        self.calls=self.gpu_batches=self.candidate_evaluations=self.pair_evaluations=0
        self.chunk_sizes=[];self.wall_s=self.gpu_s=0.0
    def synchronize(self): return self.backend.synchronize()
    def pool_identity(self):
        return {"curve_pointer":int(self.curves_device.data.ptr),"weight_pointer":int(self.log_weights_device.data.ptr),
                "curve_shape":list(self.curves_device.shape),"curve_dtype":str(self.curves_device.dtype)}
    def _spectra_chunk_device(self,full_device):
        cp=self.cp;b=self.backend;c=b.contract;C=full_device.shape[0]
        reflectance=b.tmm_backend.predict_batch_device(full_device)
        filtered=b._convolve_device(b.electron_weight_device[None,:]*reflectance)
        repeated=cp.repeat(filtered,self.M,axis=0)
        curves=cp.tile(self.curves_device,(C,1))
        centers=b.reported_nm_device[None,:]-curves
        sample=b._sample_candidate_device(repeated,centers)
        reference=b._sample_candidate_device(cp.broadcast_to(b.reference_filtered_device[None,:],repeated.shape),centers)
        return (c.exposure_ratio*sample/cp.maximum(reference,1e-30)).reshape(C,self.M,-1)
    def evaluate(self,free_candidates,fixed_angle,observed,scale,indices=None,return_components=False):
        host=np.asarray(free_candidates,dtype=np.float64)
        if host.ndim==1:host=host[None,:]
        lo,hi=v12.bounds_arrays()
        if host.ndim!=2 or host.shape[1]!=5 or len(host)==0 or np.any(~np.isfinite(host)) or np.any(host<lo) or np.any(host>hi):
            raise ValueError("free candidates invalid")
        obs=np.asarray(observed,dtype=np.float64);ids=np.arange(len(obs),dtype=np.int64) if indices is None else np.asarray(indices,dtype=np.int64)
        if not np.isfinite(scale) or scale<=0 or ids.ndim!=1 or len(ids)==0: raise ValueError("invalid residual contract")
        started=time.perf_counter();self.calls+=1;self.candidate_evaluations+=len(host);self.pair_evaluations+=len(host)*self.M
        costs=[];components=[];cp=self.cp
        with self.device:
            obs_d=cp.asarray(obs[ids],dtype=cp.float64);ids_d=cp.asarray(ids,dtype=cp.int64)
            for begin in range(0,len(host),self.candidate_chunk):
                chunk=host[begin:begin+self.candidate_chunk];self.chunk_sizes.append(len(chunk)*self.M);self.gpu_batches+=1
                e0,e1=cp.cuda.Event(),cp.cuda.Event();e0.record()
                free_d=cp.asarray(chunk,dtype=cp.float64);full=cp.concatenate((free_d,cp.full((len(chunk),1),float(fixed_angle),dtype=cp.float64)),axis=1)
                spectra=self._spectra_chunk_device(full)
                residual=(spectra[:,:,ids_d]-obs_d[None,None,:])/float(scale)
                component=robust_objective_batch_device(residual.reshape(len(chunk)*self.M,-1),"soft_l1",cp).reshape(len(chunk),self.M)
                nll=_stable_nll_device(component,self.log_weights_device,cp)
                e1.record();e1.synchronize();self.gpu_s+=float(cp.cuda.get_elapsed_time(e0,e1))/1000.0
                costs.append(cp.asnumpy(nll));
                if return_components: components.append(cp.asnumpy(spectra))
        self.wall_s+=time.perf_counter()-started
        result=np.concatenate(costs).astype(np.float64,copy=False)
        if result.shape!=(len(host),) or np.any(~np.isfinite(result)): raise FloatingPointError("marginal costs invalid")
        return (result,np.concatenate(components,axis=0)) if return_components else result
    def profile(self):
        return {"logical_calls":self.calls,"gpu_batch_calls":self.gpu_batches,"candidate_evaluations":self.candidate_evaluations,
            "nuisance_pair_evaluations":self.pair_evaluations,"nuisance_sample_count":self.M,
            "candidate_chunk_size":self.candidate_chunk,"pair_chunk_limit":self.pair_chunk_size,
            "actual_pair_chunk_sizes":self.chunk_sizes,"max_pair_chunk_size":max(self.chunk_sizes) if self.chunk_sizes else 0,
            "gpu_time_s":self.gpu_s,"wall_time_s":self.wall_s}

class MarginalPopulationObjective:
    def __init__(self,engine,observed,scale,indices,angle,config):
        self.engine=engine;self.observed=observed;self.scale=scale;self.indices=indices;self.angle=angle;self.config=config
        self.lo,self.hi=v12.bounds_arrays();self.span=self.hi-self.lo;self.phases=defaultdict(lambda:{"calls":0,"candidates":0,"wall_s":0.0});self.phase="unspecified"
    def set_phase(self,value):self.phase=str(value)
    def __call__(self,values):
        started=time.perf_counter();a=np.asarray(values,dtype=np.float64)
        if a.ndim==1 and a.shape==(5,):a=a[None,:]
        elif a.ndim==2 and a.shape[0]==5:a=a.T
        elif not(a.ndim==2 and a.shape[1]==5):raise ValueError(f"bad population shape {a.shape}")
        spectrum=self.engine.evaluate(a,self.angle,self.observed,self.scale,self.indices)
        normalized=(a-self.lo)/self.span;distance=np.minimum(normalized,1-normalized)
        severity=np.sum(np.square(np.clip((self.config.boundary_margin_fraction-distance)/self.config.boundary_margin_fraction,0,1)),axis=1)
        total=spectrum*(1+self.config.boundary_penalty_weight*severity)
        row=self.phases[self.phase];row["calls"]+=1;row["candidates"]+=len(a);row["wall_s"]+=time.perf_counter()-started
        return total
    def profile(self):return dict(self.phases)

@dataclass
class LocalEvaluation:
    key:bytes;z:np.ndarray;free:np.ndarray;cost:float;gradient:np.ndarray

class MarginalLocalCache:
    def __init__(self,engine,observed,scale,angle):
        self.engine=engine;self.observed=observed;self.scale=scale;self.angle=angle;self.lo,self.hi=v12.bounds_arrays();self.span=self.hi-self.lo
        self.cached=None;self.evaluations=self.hits=0;self.runtime_s=0.0
    def to_unit(self,x):return np.clip((np.asarray(x)-self.lo)/self.span,0,1)
    def from_unit(self,z):return self.lo+np.asarray(z)*self.span
    def evaluate(self,z):
        q=np.ascontiguousarray(np.asarray(z,dtype=np.float64));key=q.tobytes()
        if self.cached is not None and key==self.cached.key:self.hits+=1;return self.cached
        if q.shape!=(5,) or np.any(~np.isfinite(q)):raise ValueError("five normalized parameters required")
        step=np.full(5,1e-6);plus=np.repeat(q[None,:],5,axis=0);minus=plus.copy();ii=np.arange(5)
        plus[ii,ii]=np.minimum(1,q+step);minus[ii,ii]=np.maximum(0,q-step);den=plus[ii,ii]-minus[ii,ii]
        candidates=self.from_unit(np.vstack((q[None,:],plus,minus)))
        started=time.perf_counter();costs=self.engine.evaluate(candidates,self.angle,self.observed,self.scale);self.runtime_s+=time.perf_counter()-started
        gradient=(costs[1:6]-costs[6:11])/den
        self.cached=LocalEvaluation(key,q.copy(),candidates[0].copy(),float(costs[0]),gradient.copy());self.evaluations+=1
        return self.cached
    def fun_jac(self,z):
        e=self.evaluate(z);return e.cost,e.gradient
    def snapshot(self):return {"logical_batch_size":11,"physical_curve_pairs_per_logical_batch":11*self.engine.M,"evaluations":self.evaluations,"cache_hits":self.hits,"runtime_s":self.runtime_s}

def rank_attempts(attempts,config):
    rows=[]
    for source in attempts:
        r=dict(source);r["boundary"]=v12.boundary_metrics(np.asarray(r["final_free"]),config.boundary_margin_fraction)
        r["quality_class"]="terminated" if r["success"] else ("budget_exhausted" if r["status"]==1 else "finite_other")
        r["quality_grade"]=0 if r["success"] else (1 if r["status"]==1 else 2);rows.append(r)
    valid=[r for r in rows if np.isfinite(r["spectrum_cost"])]
    if not valid:raise RuntimeError("no finite marginalized candidate")
    minimum=min(r["spectrum_cost"] for r in valid);tol=max(abs(minimum)*config.spectrum_equivalence_rtol,1e-12)
    equivalent=[r for r in valid if r["spectrum_cost"]<=minimum+tol]
    selected=min(equivalent,key=lambda r:(r["quality_grade"],r["boundary"]["severity"],len(r["boundary"]["boundary_hits"]),r["spectrum_cost"],r["call_index"]))
    return selected,{"attempts":rows,"minimum_marginal_nll":minimum,"equivalent_candidate_count":len(equivalent),"spectrum_equivalence_rtol":config.spectrum_equivalence_rtol,
        "reason":"strict marginalized spectral equivalence, then termination quality and unchanged structural boundary preference"}

def fit_marginalized(measurement,config,seed,engine,cpu_backend):
    observed=np.asarray(measurement["spectrum"],dtype=np.float64);scale=v12.v10.robust_scale(observed);angle=float(measurement["fixed_angle_deg"])
    indices=np.arange(0,len(observed),max(1,int(config.global_stride)));population=v12.latin_hypercube_population(seed,config.global_popsize*5)
    objective=MarginalPopulationObjective(engine,observed,scale,indices,angle,config)
    objective.set_phase("initial_audit");initial=objective(population.T);objective.set_phase("differential_evolution")
    t=time.perf_counter();de=differential_evolution(objective,bounds=[v12.v10.BOUNDS[n] for n in v12.FREE_PARAMS],strategy="best1bin",
        maxiter=config.global_maxiter,popsize=config.global_popsize,tol=1e-7,mutation=(0.5,1.0),recombination=0.7,seed=seed,
        polish=False,init=population,workers=1,updating="deferred",vectorized=True);global_s=time.perf_counter()-t
    candidates=v12.select_diverse_candidates(de.population,de.population_energies,config.multistarts)
    if len(candidates)!=config.multistarts:raise RuntimeError("insufficient marginalized starts")
    cache=MarginalLocalCache(engine,observed,scale,angle);attempts=[];t=time.perf_counter()
    for call,(start,pop_index,energy) in enumerate(candidates,1):
        st=time.perf_counter();res=minimize(cache.fun_jac,cache.to_unit(start),method="L-BFGS-B",jac=True,bounds=[(0,1)]*5,
            options={"maxiter":config.max_nfev,"maxfun":config.max_nfev,"ftol":1e-8,"gtol":config.local_gtol,"maxls":30})
        ev=cache.evaluate(res.x);attempts.append({"call_index":call,"population_index":pop_index,"global_total_objective":float(energy),
            "final_solver":np.asarray(res.x),"final_free":ev.free,"success":bool(res.success),"status":int(res.status),"message":str(res.message),
            "spectrum_cost":ev.cost,"optimality":float(np.linalg.norm(ev.gradient,np.inf)),"nfev":int(res.nfev),"njev":int(res.njev),"runtime_s":time.perf_counter()-st})
    local_s=time.perf_counter()-t;selected,ranking=rank_attempts(attempts,config);free=np.asarray(selected["final_free"]);full=v12.full_parameters(free,angle)
    marginal_cost,component_gpu=engine.evaluate(free,angle,observed,scale,return_components=True);component_gpu=component_gpu[0]
    reflectance_cpu=cpu_backend.tmm_backend.predict_batch(full[None,:])
    c=cpu_backend.contract
    filtered_cpu=gaussian_filter1d(cpu_backend.electron_weight[None,:]*reflectance_cpu,sigma=c.ils_sigma_samples,axis=-1,mode="nearest",truncate=c.ils_truncate_sigma)
    centers_cpu=c.reported_nm[None,:]-engine.curves
    component_cpu=c.exposure_ratio*cpu_backend._sample(np.broadcast_to(filtered_cpu,(engine.M,filtered_cpu.shape[1])),centers_cpu)/np.maximum(
        cpu_backend._sample(np.broadcast_to(cpu_backend.reference_filtered[None,:],(engine.M,filtered_cpu.shape[1])),centers_cpu),1e-30)
    delta=component_gpu-component_cpu;closure={"rmse":float(np.sqrt(np.mean(delta*delta))),"max_abs":float(np.max(np.abs(delta))),
        "nan_inf_count":int(delta.size-np.isfinite(delta).sum())};closure["pass"]=bool(closure["rmse"]<=1e-10 and closure["max_abs"]<=1e-8 and closure["nan_inf_count"]==0)
    if not closure["pass"]:raise RuntimeError(f"marginal pool CPU/GPU closure failed {closure}")
    residual=(component_gpu-observed[None,:])/scale;cost=np.asarray(v12.v10.robust_objective_batch(residual,config.loss),dtype=np.float64) if hasattr(v12.v10,"robust_objective_batch") else np.asarray([v12.v10.robust_objective(row,config.loss) for row in residual])
    logpost=np.log(engine.weights)-cost;logpost-=np.max(logpost);post=np.exp(logpost);post/=post.sum()
    predictive=np.sum(post[:,None]*component_gpu,axis=0);component_rmse=np.sqrt(np.mean((component_gpu-observed[None,:])**2,axis=1));map_index=int(np.argmax(post))
    return {"free_parameters":free,"full_parameters":full,"marginal_nll":float(marginal_cost[0]),"posterior_predictive_RMSE":float(np.sqrt(np.mean((predictive-observed)**2))),
        "map_component_RMSE":float(component_rmse[map_index]),"weighted_component_RMSE":float(np.sum(post*component_rmse)),"map_pool_index":map_index,
        "posterior_effective_sample_size":float(1/np.sum(post*post)),"posterior_max_weight":float(post.max()),"posterior_weights":post,
        "boundary":selected["boundary"],"selected":selected,"ranking":ranking,"closure":closure,"global_runtime_s":global_s,"local_runtime_s":local_s,
        "runtime_s":global_s+local_s,"population_size":len(population),"de_nit":int(de.nit),"de_nfev":int(de.nfev),"initial_finite":bool(np.all(np.isfinite(initial))),
        "global_profile":objective.profile(),"local_cache":cache.snapshot()}
