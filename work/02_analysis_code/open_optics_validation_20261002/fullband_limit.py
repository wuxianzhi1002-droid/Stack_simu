"""P2/P3 full spectral band in the validated parallel plane-wave LIMIT.

Explicitly not a released finite-beam/wedge system. Reuses the unchanged
formal source/QE/ILS response, but RF material and incidence port are explicit.
Coarse spectra are only global candidate generators. Every final rank uses
the formal 0.002 nm grid + ILS and all 20,001 pixels.
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution, least_squares, minimize
from scipy.ndimage import gaussian_filter1d
from numba import njit
from interfaces import indices,cavity_r
from run_validation import ROOT,P,save

@njit(cache=True)
def raw(p,w,q,kz):
    result=np.empty(len(w))
    for i in range(len(w)):
        r=(q[5,i]-q[6,i])/(q[5,i]+q[6,i])
        for j in range(4,-1,-1):
            a=(q[j,i]-q[j+1,i])/(q[j,i]+q[j+1,i])
            z=r*np.exp(2j*kz[j+1,i]*p[j])
            r=(a+z)/(1+a*z)
        result[i]=abs(r)**2
    return result

class Flat:
    def __init__(self,w,n,transverse):
        c=np.sqrt(1-(transverse/n)**2+0j)
        self.w=w;self.q=n/c;self.kz=2*np.pi*n*c/w
    def raw(self,p):return raw(p,self.w,self.q,self.kz)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
    inp=ROOT/'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz'
    a=np.load(inp,allow_pickle=False);axis=a['axis'];sigma=a['sigma'];config=json.loads(a['config_json'].item())
    sys.path.insert(0,str(ROOT/'work/02_analysis_code/gpu_acc'))
    from v16_optimizer.eq99x_spectrometer import Eq99xNumpyStrictSpectrometerBackend
    formal=Eq99xNumpyStrictSpectrometerBackend(axis/1000,config,float(a['margin'])).model
    w=formal.internal_nm;fixed=np.sin(np.deg2rad(.1));legacy_t=5.8284*fixed
    physical=Flat(w,indices(w),fixed);legacy=Flat(w,formal.n_matrix,legacy_t)
    def response(r):return formal.exposure_ratio*formal._convolve_and_sample(formal.electron_weight*r)/formal.reference_sampled
    def predict(p):return response(physical.raw(p))
    y=predict(P)
    frozen= formal.predict(np.r_[P[0]/1000,P[1:],.1])
    closure=float(np.max(abs(response(legacy.raw(P))-frozen)))
    physical_closure=float(np.max(abs(physical.raw(P)-abs(cavity_r(w,P))**2)))
    if max(closure,physical_closure)>1e-9: raise RuntimeError('Strict adapter closure failed')
    lo=np.array([95000.,20.,1.,30.,30.]);hi=np.array([105000.,40.,20.,50.,50.]);scale=hi-lo
    # Global candidate generation only, no ILS approximation admitted to final scores.
    coarse_axis=axis[::2];csigma=sigma[::2];cf=Flat(coarse_axis,indices(coarse_axis),fixed)
    cy=cf.raw(P)
    def coarse_cost(u):return np.sum(((cf.raw(lo+scale*u)-cy)/csigma)**2)
    candidates=[('nominal',P.copy())];global_rows=[]
    for seed in [10201,10202]:
        fit=differential_evolution(coarse_cost,[(0.,1.)]*5,popsize=12,maxiter=160,tol=1e-6,seed=seed,polish=True)
        q=lo+scale*fit.x;candidates.append((str(seed),q))
        global_rows.append({'seed':seed,'candidate_nm':q,'success':bool(fit.success),'message':str(fit.message),'nfev':fit.nfev})
        print('FULLBAND GLOBAL',seed,q,fit.fun,flush=True)
    # Include adjacent 400 nm fringe orders explicitly, within original bounds.
    for shift in [-600.,-400.,-200.,200.,400.,600.]:candidates.append((f'fringe_{shift}',P+np.array([shift,0,0,0,0])))
    rows=[];spectra=[]
    def residual(u,data=y):return (predict(lo+scale*u)-data)/sigma
    for name,q in candidates:
        fit=least_squares(residual,(q-lo)/scale,bounds=(np.zeros(5),np.ones(5)),diff_step=1e-5,
            max_nfev=100,ftol=1e-9,xtol=1e-10,gtol=1e-7)
        pp=lo+scale*fit.x;ys=predict(pp);rho=np.linalg.norm((ys-y)/sigma)
        rows.append({'start':name,'parameters_nm':pp,'rho':rho,'gap_difference_nm':pp[0]-P[0],
             'success':bool(fit.success),'nfev':fit.nfev,'active_mask':fit.active_mask})
        spectra.append(ys);print('FULLBAND STRICT',name,rho,pp[0]-P[0],flush=True)
    # Construct actual rho<=2 alternatives along the local weakest direction.
    # This is a WITNESS (lower bound), never a global maximum assertion.
    h=np.array([.02,.002,.002,.002,.002]);J=[]
    for j in range(5):
        v=np.zeros(5);v[j]=h[j];J.append((predict(P+v)-predict(P-v))/(2*h[j])/sigma)
    J=np.array(J).T;U,S,V=np.linalg.svd(J,full_matrices=False);direction=V[-1]
    witnesses=[]
    for sign in [-1,1]:
        v=sign*direction
        bound=min([(hi[j]-P[j])/v[j] if v[j]>0 else (lo[j]-P[j])/v[j] for j in range(5) if abs(v[j])>1e-12])
        left=0.;right=min(bound,4/S[-1])
        for _ in range(30):
            step=(left+right)/2
            rho=np.linalg.norm((predict(P+step*v)-y)/sigma)
            if rho<=1.999: left=step
            else:right=step
        pp=P+left*v;ys=predict(pp)
        witnesses.append({'parameters_nm':pp,'rho':np.linalg.norm((ys-y)/sigma),'gap_difference_nm':pp[0]-P[0]})
        spectra.append(ys)
    # Nonlinear adversarial search: maximize actual height separation from truth
    # under the full strict spectral metric, not merely the weakest SVD direction.
    adversarial=[]
    for sign in [-1.,1.]:
        def cons(delta):
            res=(predict(P+delta)-y)/sigma
            return 1.999**2-np.dot(res,res)
        opt=minimize(lambda delta:-sign*delta[0],np.zeros(5),method='SLSQP',
            bounds=list(zip(lo-P,hi-P)),constraints={'type':'ineq','fun':cons},
            options={'maxiter':100,'ftol':1e-9,'eps':1e-4})
        pp=P+opt.x;ys=predict(pp)
        adversarial.append({'parameters_nm':pp,'rho':np.linalg.norm((ys-y)/sigma),
            'gap_difference_nm':pp[0]-P[0],'success':bool(opt.success),'message':str(opt.message)})
        spectra.append(ys);print('ADVERSARIAL',adversarial[-1],flush=True)
    # P2: RF hardware model mismatch versus legacy fixed RefReflector, bounded local fit.
    def oldpred(pp):return response(legacy.raw(pp))
    oldfit=least_squares(lambda u:(oldpred(lo+scale*u)-y)/sigma,(P-lo)/scale,
         bounds=(np.zeros(5),np.ones(5)),max_nfev=100,diff_step=1e-5)
    oldp=lo+scale*oldfit.x;oldres=oldpred(oldp)-y
    # Correct-model noise coverage: 10 local-fit repetitions, not global/profile coverage.
    rng=np.random.default_rng(10203);mc=[]
    covariance=np.linalg.pinv(J.T@J); local_sd=float(np.sqrt(covariance[0,0]))
    for rep in range(10):
        ym=y+sigma*rng.standard_normal(len(y))
        fit=least_squares(lambda u:residual(u,ym),(P-lo)/scale,bounds=(np.zeros(5),np.ones(5)),
            max_nfev=40,diff_step=1e-5,ftol=1e-6)
        pp=lo+scale*fit.x
        mc.append({'rep':rep,'gap_error_nm':pp[0]-P[0],'local_95_interval_covers_truth':abs(pp[0]-P[0])<=1.96*local_sd,'success':bool(fit.success)})
        print('MC',rep,pp[0]-P[0],flush=True)
    all_parameters=[P]+[r['parameters_nm'] for r in rows+witnesses+adversarial]
    all_spectra=[y]+spectra
    accepted_pairs=[]
    for i in range(len(all_spectra)):
        for j in range(i):
            rho=float(np.linalg.norm((all_spectra[i]-all_spectra[j])/sigma))
            if rho<=2.:
                accepted_pairs.append({'a_nm':all_parameters[i],'b_nm':all_parameters[j],
                    'rho':rho,'height_difference_nm':abs(all_parameters[i][0]-all_parameters[j][0]),
                    'spectrum_indices_with_truth_first':[i,j]})
    best_pair=max(accepted_pairs,key=lambda r:r['height_difference_nm'])
    report={'scope':'200-600 nm parallel plane wave, physical silica lower boundary, fixed GAP angle 0.1 degree; NOT finite-beam/wedge P3',
        'noise':'Historical sigma_R reused as hypothetical independent diagonal Gaussian observations; excludes wavelength, material, source/reference covariance. Not physical-source recalibrated.',
        'input_npz':str(inp.relative_to(ROOT)),'legacy_strict_adapter_max_R_error':closure,'physical_raw_adapter_max_R_error':physical_closure,
        'global_searches':global_rows,'strict_candidates':rows,'weak_direction_witnesses':witnesses,
        'nonlinear_height_adversarial_searches':adversarial,'worst_observed_pair':best_pair,
        'observed_Dh_lower_bound_nm':best_pair['height_difference_nm'],'rho_threshold':2.,
        'cross_fringe_accepted_found':any(abs(r['gap_difference_nm'])>100 and r['rho']<=2 for r in rows),
        'all_other_solutions_excluded':False,'global_Dh_upper_bound_nm':None,
        'local_gap_sd_nm':local_sd,'local_coverage_repetitions':mc,
        'local_empirical_coverage':sum(r['local_95_interval_covers_truth'] for r in mc)/len(mc),
        'global_profile_interval_coverage_verified':False,
        'P2_legacy_hardware_mismatch':{'fitted_nm':oldp,'Air_bias_nm':oldp[0]-P[0],
           'film_bias_nm':oldp[1:]-P[1:],'spectral_RMSE':float(np.sqrt(np.mean(oldres**2))),
           'rho':float(np.linalg.norm(oldres/sigma)),'active_mask':oldfit.active_mask,'success':bool(oldfit.success)},
        'seconds':time.perf_counter()-start}
    save(out/'fullband_limit.json',report)
    np.savez_compressed(out/'fullband_spectra.npz',wavelength_nm=axis,sigma=sigma,truth=y,
          candidates=np.array(spectra),residuals=np.array(spectra)-y,legacy_fit=oldpred(oldp),legacy_residual=oldres)
    print('FULLBAND DONE',report['observed_Dh_lower_bound_nm'],report['local_empirical_coverage'],flush=True)

if __name__=='__main__':main()
