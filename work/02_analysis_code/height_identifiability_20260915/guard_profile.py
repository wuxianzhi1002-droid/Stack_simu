"""Verify feasible support endpoints after a stopped profile optimization.

These are candidate support points relative to the found minimum, NOT certified
profile extrema or calibrated 95% confidence intervals.
"""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.stats import chi2
from run import inputs,dump,csvout

def read(p):return json.loads(p.read_text(encoding='utf-8'))

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--profile',type=Path,required=True)
    p.add_argument('--search',type=Path,required=True);p.add_argument('--coverage',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.device='cpu_numba';a.chunk=8
    from cpu_kernels import configure
    configure(2);m=inputs(a);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    raw=read(a.profile/'representative_profile_intervals.json')[0];stage=raw['stage']
    truth=np.asarray(read(a.search/(stage+'_00_coverage_seed.json'))['anchor']);case=next(r for r in read(a.coverage/'coverage_cases.json') if r['stage']==stage and r['realization']==0)
    best=np.asarray(case['parameters']);obs=m.predict(truth,stage)[0]+np.random.default_rng(2026091901).standard_normal(len(m.axis))*m.sigma
    qmin=float(np.sum(((m.predict(best,stage)[0]-obs)/m.sigma)**2));cut=float(chi2.ppf(.95,1));endpoints=[]
    for e in raw['endpoints']:
        endpoint=np.asarray(e['parameters']);tests=[]
        for factor in [1.,.999,.995,.99,.98,.95,.9,.5,0.]:
            candidate=best+factor*(endpoint-best);q=float(np.sum(((m.predict(candidate,stage)[0]-obs)/m.sigma)**2));tests.append({'factor':factor,'delta_chi2':q-qmin})
            if q-qmin<=cut:break
        endpoints.append({'sign':e['sign'],'Air_nm':float(candidate[0]),'parameters':candidate,'delta_chi2':q-qmin,'factor':factor,'tests':tests,'original_optimizer_success':e['success']})
    pp=np.array([endpoints[0]['parameters'],endpoints[1]['parameters']]);ts=np.linspace(0,1,21);path=pp[0]+ts[:,None]*(pp[1]-pp[0])
    yy=m.predict(path,stage);qq=np.sum(((yy-obs)/m.sigma)**2,axis=1)-qmin
    csvout(out/'candidate_support_path.csv',[{'Air_nm':float(x[0]),'delta_chi2':float(q),'feasible_relative_to_found_minimum':bool(q<=cut)} for x,q in zip(path,qq)])
    result={'stage':stage,'realization':0,'true_Air_nm':float(truth[0]),'fitted_Air_nm':float(best[0]),'cutoff':cut,'endpoints':endpoints,
            'sampled_path_points':len(path),'all_sampled_path_points_feasible':bool(np.all(qq<=cut)),
            'scope':'Feasible endpoint/path samples relative to current found qmin. Original optimizers failed; neither maximum width nor calibrated/global 95% CI is certified.'}
    dump(out/'candidate_support_segment.json',result);print(json.dumps({'stage':stage,'endpoints_nm':[r['Air_nm'] for r in endpoints],'all_sampled_path_points_feasible':result['all_sampled_path_points_feasible']},indent=2))

if __name__=='__main__':main()
