"""Conditional geometry coverage with exact-gauge membership before refitting.

The unrestricted inversion is unchanged. At the evaluation-only true height,
try the analytically identical spectrum obtained by trading ROI center and
reference delay. Only when this is outside bounds is a fixed-height fit needed.
No standard sample, calibration prior or extra data is introduced.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
from scipy.stats import chi2
from run import inputs,Fit,ACTIVE,SCALE,LOW,HIGH,freeze_parameters,dump,sha,progress

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--search',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--count',type=int,default=10);p.add_argument('--threads',type=int,default=6)
    a=p.parse_args();a.device='cpu_numba';a.chunk=8
    from cpu_kernels import configure
    configure(a.threads);m=inputs(a);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    sp=a.search/'geometry_00_coverage_seed.json';seed=json.loads(sp.read_text(encoding='utf-8'))
    dump(out/sp.name,seed)
    if seed['q']>.001:raise RuntimeError('Blind global seed did not recover design spectrum; coverage refused')
    truth=np.asarray(seed['anchor']);start=np.asarray(seed['parameters']);mean=m.predict(truth,'geometry')[0]
    rng=np.random.default_rng(2026091901);draws=rng.standard_normal((a.count,len(m.axis)));active=ACTIVE['geometry'];cut=float(chi2.ppf(.95,1))
    meta={'status':'running','count':a.count,'stage':'geometry','seed_source':str(sp.resolve()),'seed_sha256':sha(sp),'source_sha256':sha(__file__),
          'scope':'same unrestricted local inversion; conditional local profile membership with exact gauge shortcut; not blind global noise coverage'}
    dump(out/'coverage_manifest.json',meta);tick=time.perf_counter();rows=[]
    try:
        for j in range(a.count):
            obs=mean+draws[j]*m.sigma;init=start.copy();init[active]+=rng.standard_normal(len(active))*SCALE[active]*.015
            init=np.clip(init,LOW+1e-10*(HIGH-LOW),HIGH-1e-10*(HIGH-LOW));init=freeze_parameters('geometry',init)
            best,fit=Fit(m,obs,'geometry',init).solve(nfev=150)
            slope=1000*np.tan(np.deg2rad(best[18]));effective=best[0]+best[22]+slope*best[19]
            lo=max(LOW[0],effective-HIGH[22]-slope*HIGH[19]);hi=min(HIGH[0],effective-LOW[22]-slope*LOW[19])
            exact=lo<=truth[0]<=hi;fixed=best.copy();fixed[0]=truth[0]
            if exact:
                rhs=effective-truth[0];fixed[22]=np.clip(rhs,LOW[22],HIGH[22]);fixed[19]=(rhs-fixed[22])/slope
                y=m.predict(fixed,'geometry')[0];q=float(np.sum(((y-obs)/m.sigma)**2));tm={'q':q,'success':True}
                mismatch=float(np.max(abs(y-m.predict(best,'geometry')[0])))
                if mismatch>1e-8:raise RuntimeError('Exact gauge shortcut failed spectral identity')
            else:
                _,tm=Fit(m,obs,'geometry',fixed,active[1:]).solve(nfev=150);mismatch=None
            lr=max(0.,tm['q']-fit['q']);row={'stage':'geometry','realization':j,'Air_error_nm':float(best[0]-truth[0]),
                'q_min':fit['q'],'q_at_true_height':tm['q'],'LR_at_true_height':lr,'nominal_95_profile_set_contains_truth':lr<=cut,
                'unrestricted_success':fit['success'],'fixed_height_success':tm['success'],'negative_unclipped_LR':tm['q']<fit['q']-1e-6,
                'boundary_hit':bool(np.any((best[active]-LOW[active])/(HIGH[active]-LOW[active])<1e-5) or np.any((HIGH[active]-best[active])/(HIGH[active]-LOW[active])<1e-5)),
                'parameters':best,'exact_gauge_shortcut':bool(exact),'exact_gauge_spectral_mismatch':mismatch,'same_spectrum_height_interval_nm':[lo,hi],
                'unrestricted_optimizer_meta':fit,'fixed_height_optimizer_meta':tm}
            rows.append(row);dump(out/'coverage_cases.json',rows);progress(out,'coverage',stage='geometry',index=j+1,count=a.count,LR=lr,exact_gauge=exact,unrestricted_success=fit['success'])
        meta['status']='complete'
    except Exception as e:
        meta.update(status='failed',error=str(e));raise
    finally:
        meta.update(runtime_s=time.perf_counter()-tick,backend=m.audit());dump(out/'coverage_manifest.json',meta)

if __name__=='__main__':main()
