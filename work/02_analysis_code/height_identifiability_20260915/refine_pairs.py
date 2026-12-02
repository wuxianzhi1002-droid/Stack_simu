"""Both members of a counterexample may move: bounded nonlinear pair search.

This complements fixed-anchor support searches. Feasible results certify lower
bounds on Dh, even if the optimizer cannot certify a global optimum.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from run import inputs,save_pair,dump,progress,SCALE,LOW,HIGH,ACTIVE,RHO

def refine(m,stage,pa,pb,out,tag,maxiter):
    active=ACTIVE[stage];s=SCALE[active];n=len(active)
    origin=np.r_[pa[active],pb[active]];ss=np.r_[s,s]
    lower=(np.r_[LOW[active],LOW[active]]-origin)/ss
    upper=(np.r_[HIGH[active],HIGH[active]]-origin)/ss
    cache={};trace=[];started=time.perf_counter()
    def parameters(u):
        a=pa.copy();b=pb.copy();values=origin+ss*u;a[active]=values[:n];b[active]=values[n:];return a,b
    def evaluate(u):
        key=np.asarray(u).tobytes()
        if cache.get('key')!=key:
            a,b=parameters(u);ya,ja=m.jacobian(a,stage);yb,jb=m.jacobian(b,stage)
            r=(yb-ya)/m.sigma;J=np.c_[-ja*s,jb*s]/m.sigma[:,None]
            cache.update(key=key,r=r,J=J)
        return cache['r'],cache['J']
    def objective(u):a,b=parameters(u);return -(b[0]-a[0])
    def objective_jac(u):g=np.zeros(2*n);g[0]=1;g[n]=-1;return g
    def constraint(u):r,J=evaluate(u);return RHO**2-float(r@r)
    def constraint_jac(u):r,J=evaluate(u);return -2*r@J
    def callback(u):
        a,b=parameters(u);r,J=evaluate(u)
        row={'iteration':len(trace)+1,'Dh_nm':float(b[0]-a[0]),'rho':float(np.linalg.norm(r)),'a':a,'b':b}
        trace.append(row)
        if len(trace)%10==0:progress(out,'pair_refinement',tag=tag,iteration=len(trace),Dh_nm=row['Dh_nm'],rho=row['rho'])
    # Orient the pair once so positive separation is maximized.
    if pb[0]<pa[0]:return refine(m,stage,pb,pa,out,tag,maxiter)
    result=minimize(objective,np.zeros(2*n),jac=objective_jac,bounds=list(zip(lower,upper)),
        constraints={'type':'ineq','fun':constraint,'jac':constraint_jac},method='SLSQP',callback=callback,
        options={'maxiter':maxiter,'ftol':1e-8})
    a,b=parameters(result.x)
    # Keep the best genuinely feasible trace point; do not relabel an infeasible
    # optimizer endpoint as a discovered ambiguity.
    candidates=[(pa,pb)]+[(np.asarray(t['a']),np.asarray(t['b'])) for t in trace if t['rho']<=RHO+1e-9]
    feasible=[]
    for x,y in candidates:
        spec=m.predict([x,y],stage);rho=float(np.linalg.norm((spec[1]-spec[0])/m.sigma))
        if rho<=RHO+1e-9:feasible.append((abs(y[0]-x[0]),x,y))
    if not feasible:raise RuntimeError('No feasible seed pair')
    feasible.sort(key=lambda v:v[0],reverse=True);_,a,b=feasible[0]
    record=save_pair(m,out,tag,stage,a,b)
    record.update(optimizer_success=bool(result.success),optimizer_status=int(result.status),message=str(result.message),iterations=int(result.nit),runtime_s=time.perf_counter()-started)
    dump(out/(tag+'_optimization.json'),record);dump(out/(tag+'_trace.json'),trace)
    progress(out,'pair_complete',tag=tag,Dh_nm=record['Dh_nm'],rho=record['rho'],success=record['optimizer_success'])
    return record

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--search-dir',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--device',choices=['cpu_numba','gpu'],default='cpu_numba')
    p.add_argument('--threads',type=int,default=6);p.add_argument('--chunk',type=int,default=8);p.add_argument('--maxiter',type=int,default=80)
    p.add_argument('--stages',default='structure,material_axis,geometry')
    a=p.parse_args()
    if a.device=='cpu_numba':
        from cpu_kernels import configure
        configure(a.threads)
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);m=inputs(a)
    summary_path=a.search_dir/'search_summary.json'
    if not summary_path.exists():summary_path=a.search_dir/'constructive_summary.json'
    records=json.loads(summary_path.read_text(encoding='utf-8'));rows=[]
    for stage in a.stages.split(','):
        source=max((r for r in records if r['stage']==stage and r['feasible']),key=lambda r:r['Dh_nm'])
        pa=np.array(list(source['parameters_a'].values()));pb=np.array(list(source['parameters_b'].values()))
        rows.append(refine(m,stage,pa,pb,out,stage+'_joint_pair',a.maxiter));dump(out/'joint_pair_summary.json',rows)
    dump(out/'backend.json',m.audit())

if __name__=='__main__':main()
