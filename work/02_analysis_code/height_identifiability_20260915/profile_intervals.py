"""Representative noisy-data nonlinear height support intervals (local branch).

Coverage for all 50 draws is checked separately by the fixed-true-height LR
test. These representative endpoints are not claimed to enumerate every
disconnected global confidence component.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2
from run import inputs,Fit,dump,progress,ACTIVE,SCALE

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--search',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--threads',type=int,default=6)
    p.add_argument('--coverage-root',type=Path);p.add_argument('--stages',default=','.join(ACTIVE));p.add_argument('--maxiter',type=int,default=100)
    a=p.parse_args();a.device='cpu_numba';a.chunk=8
    from cpu_kernels import configure
    configure(a.threads)
    m=inputs(a);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    cases=json.loads(((a.coverage_root or a.search)/'coverage_cases.json').read_text(encoding='utf-8'));noise=np.random.default_rng(2026091901).standard_normal(len(m.axis));rows=[]
    for stage in a.stages.split(','):
        case=next(r for r in cases if r['stage']==stage and r['realization']==0)
        seed=json.loads((a.search/(stage+'_00_coverage_seed.json')).read_text(encoding='utf-8'))
        truth=np.asarray(seed['anchor']);best=np.asarray(case['parameters']);obs=m.predict(truth,stage)[0]+noise*m.sigma
        qmin=float(np.sum(((m.predict(best,stage)[0]-obs)/m.sigma)**2));limit=qmin+chi2.ppf(.95,1)
        endpoints=[]
        for sign in [-1,1]:
            f=Fit(m,obs,stage,best);lo,hi=f.bounds();trace=[]
            def con(u):r,J=f.evaluate(u);return limit-float(r@r)
            def cjac(u):r,J=f.evaluate(u);return -2*r@J
            def grad(u):g=np.zeros(len(u));g[0]=-sign;return g
            result=minimize(lambda u:-sign*u[0],np.zeros(len(lo)),jac=grad,method='SLSQP',bounds=list(zip(lo,hi)),
                constraints={'type':'ineq','fun':con,'jac':cjac},options={'maxiter':a.maxiter,'ftol':1e-7})
            end=f.vector(result.x);q=float(np.sum(((m.predict(end,stage)[0]-obs)/m.sigma)**2))
            endpoints.append({'sign':sign,'Air_nm':float(end[0]),'parameters':end,'Delta_chi2':q-qmin,'success':bool(result.success),'status':int(result.status),'feasible':q<=limit+1e-5})
            progress(out,'profile_endpoint',stage=stage,sign=sign,Air_nm=end[0],delta_chi2=q-qmin,success=bool(result.success))
        row={'stage':stage,'realization':0,'true_Air_nm':float(truth[0]),'fitted_Air_nm':float(best[0]),'cutoff':float(chi2.ppf(.95,1)),'endpoints':endpoints,
             'scope':'representative noisy-data locally connected profile support component; all-global disconnected components not certified'}
        rows.append(row);dump(out/'representative_profile_intervals.json',rows)
    dump(out/'backend.json',m.audit())

if __name__=='__main__':main()
