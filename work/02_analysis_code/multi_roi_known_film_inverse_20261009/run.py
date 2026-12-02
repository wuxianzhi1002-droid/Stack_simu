"""Known-film blind-start pilot. Proxy search, actual spatial residual iteration.

No truth geometry is passed to search(), refine(), or fixed_gap_fit().
Sparse, widely separated spectral windows are not a fullband certificate.
"""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from scipy.special import j1
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares

ROOT=Path(__file__).resolve().parents[3]
WEB=ROOT/'work/02_analysis_code/optical_spectrum_web_multi_roi_20261009'
sys.path.insert(0,str(WEB))
from simulator import DEFAULT,instrument,direct_grams,central_factors,reconstruct_current,roi_layout
from interfaces import cavity_terms

OUT=ROOT/'work/04_results_and_datasets/multi_roi_known_film_inverse_20261009_run01'
WINDOWS=[(200.,202.),(400.,402.),(598.,600.)]
BASE=dict(DEFAULT,node_step_nm=.625,output_step_nm=.04,check_level='spectral')
LO=np.array([95.,-.005,-.005]);HI=np.array([105.,.005,.005])
SCALE=np.array([.1,.001,.001])
TICK=time.perf_counter()


def save(name,data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')


def config(u,start,stop):
    return dict(BASE,gap_um=float(u[0]),beta_x_deg=float(u[1]),beta_y_deg=float(u[2]),start_nm=start,stop_nm=stop)


class Window:
    def __init__(self,start,stop):
        self.start=start;self.stop=stop
        self.p=config([100.,0.,0.],start,stop)
        self.axis,self.model,self.response=instrument(self.p)
        self.w=self.model.internal_nm
        self.knots=np.unique(np.r_[np.arange(np.floor(self.w.min()),self.w.max(),.625),np.ceil(self.w.max())])
        r0,rb,td,tu,rw,_=cavity_terms(self.w,np.array([30.,10.,40.,40.]),gap_angle_deg=BASE['theta_deg'])
        a=np.empty((len(self.w),13),complex);a[:,0]=r0
        a[:,1:]=(td*tu*rw)[:,None]*(rb*rw)[:,None]**np.arange(12)
        self.correlations=np.array([np.sum(a[:,m:]*a[:,:13-m].conj(),axis=1) for m in range(13)])
        self.q=4*np.pi*np.cos(np.deg2rad(BASE['theta_deg']))/self.w
        self.centers=np.array([[r['x_um'],r['y_um']] for r in roi_layout(self.p)])*1000

    def proxy(self,u):
        """Uniform local planar-cavity disk intensity, NO diffraction/pupil field.

        Explicitly a search/Jacobian proxy, never the final certified forward.
        Disk integration uses 2 J1(z)/z, including the zero-slope limit.
        """
        slope=np.tan(np.deg2rad(u[1:]))
        local_nm=float(u[0])*1000+self.centers@slope
        radial_nm=BASE['roi_um']*500*np.linalg.norm(slope)
        raw=np.repeat(self.correlations[0].real[:,None],5,axis=1)
        for m in range(1,13):
            z=m*self.q*radial_nm
            disk=np.divide(2*j1(z),z,out=np.ones_like(z),where=abs(z)>1e-14)
            raw+=2*np.real((self.correlations[m]*disk)[:,None]*np.exp(1j*m*self.q[:,None]*local_nm[None]))
        return np.array([self.response(raw[:,j]) for j in range(5)])

    def spatial(self,u,label):
        p=config(u,self.start,self.stop)
        key=hashlib.sha256(json.dumps(p,sort_keys=True).encode()).hexdigest()[:20]
        cache=OUT/('spatial_'+key+'.npz')
        if cache.exists():
            with np.load(cache,allow_pickle=False) as a:return a['observed']
        gg=[]
        for i,w in enumerate(self.knots):
            print('SPATIAL',label,self.start,i+1,len(self.knots),'wave',round(float(w),4),flush=True)
            g,_=direct_grams(w,p);gg.append(g)
        geometry=np.array(gg)/central_factors(self.knots,p)[:,None]
        spline=CubicSpline(self.knots,geometry,axis=0)
        raw=reconstruct_current(spline(self.w)*central_factors(self.w,p)[:,None],self.w,p)
        observed=np.array([self.response(raw[:,j]) for j in range(5)])
        np.savez_compressed(cache,observed=observed,knots=self.knots,geometry=geometry,
                            parameters=np.array(u),wavelength_nm=self.axis)
        return observed


def joined(windows,u,spatial=False,label='fit'):
    return np.concatenate([w.spatial(u,label) if spatial else w.proxy(u) for w in windows],axis=1)


def proxy_fit(windows,data,start,fixed_L=None,correction=None,max_nfev=65):
    correction=np.zeros_like(data) if correction is None else correction
    if fixed_L is None:
        lo,hi=LO/SCALE,HI/SCALE
        fun=lambda x:(joined(windows,x*SCALE)+correction-data).ravel()
        fit=least_squares(fun,np.clip(start,LO+1e-9,HI-1e-9)/SCALE,bounds=(lo,hi),
                          diff_step=1e-5,max_nfev=max_nfev,ftol=1e-11,xtol=1e-11,gtol=1e-10)
        u=fit.x*SCALE
    else:
        fun=lambda x:(joined(windows,np.r_[fixed_L,x*.001])+correction-data).ravel()
        fit=least_squares(fun,np.clip(start[1:]/.001,-4.9999,4.9999),bounds=(-5.,5.),
                          diff_step=1e-5,max_nfev=max_nfev,ftol=1e-11,xtol=1e-11,gtol=1e-10)
        u=np.r_[fixed_L,fit.x*.001]
    return u,dict(nfev=int(fit.nfev),success=bool(fit.success),
                  RMSE=float(np.sqrt(np.mean(fun(fit.x)**2))))


def search(windows,data):
    # Full specified L bounds, zero-slope initialization; truth is not an input.
    values=[]
    for i,L in enumerate(np.linspace(95.,105.,501)):
        error=joined(windows,[L,0.,0.])-data
        values.append(float(np.mean(error**2)))
        if i%50==0:print('PROXY GLOBAL',i,'of 501',flush=True)
    grid=np.linspace(95.,105.,501);cost=np.array(values)
    minima=[i for i in range(1,500) if cost[i]<=cost[i-1] and cost[i]<=cost[i+1]]+[0,500]
    chosen=sorted(minima,key=lambda i:cost[i])[:8]
    # Fixed starts spanning both signs of both angles; no generated angle seeds.
    fixed_starts=[[95.2,-.004,.004],[97.4,.004,-.004],[99.6,-.003,-.003],
                  [100.4,.003,.003],[102.6,-.004,.002],[104.8,.002,-.004]]
    starts=[np.array([grid[i],0.,0.]) for i in chosen]+[np.array(x) for x in fixed_starts]
    rows=[]
    for start in starts:
        u,info=proxy_fit(windows,data,start)
        rows.append(dict(start=start.tolist(),parameters=u.tolist(),**info))
        print('PROXY FIT',rows[-1],flush=True)
    rows.sort(key=lambda r:r['RMSE'])
    candidates=[]
    for r in rows:
        u=np.array(r['parameters'])
        if all(abs(u[0]-v[0])>.01 for v in candidates):candidates.append(u)
    np.savez_compressed(OUT/'global_profile.npz',L_um=grid,proxy_MSE=cost)
    save('search.json',dict(bounds=[LO.tolist(),HI.tolist()],profile_points=501,
         angle_bounds_deg=[-.005,.005],rows=rows,candidates=[v.tolist() for v in candidates],
         scope='Finite approximate-model search, not exclusion of every exact spatial solution.'))
    return candidates,rows


def refine(windows,data,start,label,fixed_L=None,max_iterations=5):
    # Defect correction / quasi-Newton: spatial residual, proxy Jacobian.
    # The correction is recomputed at the candidate, never at truth geometry.
    u=np.array(start,float);history=[]
    if fixed_L is not None:u[0]=fixed_L
    for iteration in range(max_iterations):
        exact=joined(windows,u,True,f'{label}_{iteration}')
        residual=exact-data
        row=dict(iteration=iteration,parameters=u.tolist(),
                 RMSE=float(np.sqrt(np.mean(residual**2))),max_abs_R=float(np.max(abs(residual))))
        history.append(row);save(label+'_iterations.json',dict(history=history))
        print('EXACT ITERATION',label,row,flush=True)
        if row['max_abs_R']<2e-7:break
        corrected=exact-joined(windows,u)
        new,fit=proxy_fit(windows,data,u,fixed_L,corrected)
        row['proxy_step']=fit;row['step']=(new-u).tolist()
        if np.linalg.norm((new-u)/SCALE)<1e-7:break
        u=new
    # Always measure returned parameters using actual spatial forward.
    final=joined(windows,u,True,label+'_final')
    residual=final-data
    result=dict(parameters=u.tolist(),history=history,
                RMSE=float(np.sqrt(np.mean(residual**2))),max_abs_R=float(np.max(abs(residual))),
                fixed_L_um=fixed_L,method='Spatial-residual defect correction with analytic proxy Jacobian; no frozen truth geometry')
    save(label+'.json',result)
    np.savez_compressed(OUT/(label+'_spectra.npz'),observed=data,predicted=final,residual=residual)
    return result


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    protected=[WEB/'simulator.py',WEB/'continuous_receiver.py']
    hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    windows=[Window(*r) for r in WINDOWS]
    # Synthetic truth deliberately differs from all declared starts/defaults.
    # Only generation and post-fit evaluation use this private value.
    truth=np.array([100.173,.0011,-.0007])
    data=joined(windows,truth,True,'generate_truth')
    np.savez_compressed(OUT/'observations.npz',spectra=data,
                        wavelength_nm=np.concatenate([w.axis for w in windows]),
                        roi_ids=np.array(['C','X-','X+','Y-','Y+']))
    save('generation.json',dict(truth_parameters=truth.tolist(),configuration=BASE,
         windows_nm=WINDOWS,noise='none',known_films_nm=[30,10,40,40],
         numerics='N512, W1.6 mm, pupil128/512, ROI24/96, node0.625 nm; strict internal0.002 nm + ILS0.02 nm'))
    candidates,rows=search(windows,data)
    chosen=candidates[0]
    joint=refine(windows,data,chosen,'joint')
    # Fixed-L fit starts from zero angles, not truth or recovered truth angles.
    fixed_L=float(np.linspace(95.,105.,501)[np.argmin(np.load(OUT/'global_profile.npz')['proxy_MSE'])])
    fixed_start,info=proxy_fit(windows,data,np.array([fixed_L,0.,0.]),fixed_L)
    fixed=refine(windows,data,fixed_start,'fixed_coarse_L',fixed_L,max_iterations=3)
    # Repeat angular fit with externally correct L: explicitly oracle control.
    oracle_start,info=proxy_fit(windows,data,np.array([truth[0],0.,0.]),truth[0])
    oracle=refine(windows,data,oracle_start,'oracle_L_control',truth[0],max_iterations=3)
    rivals=[]
    for j,u in enumerate(candidates[1:3]):
        y=joined(windows,u,True,'rival_'+str(j));err=y-data
        rivals.append(dict(parameters=u.tolist(),RMSE=float(np.sqrt(np.mean(err**2))),max_abs_R=float(np.max(abs(err))),
                           scope='Exact spatial evaluation of proxy-selected competing basin; not exhaustive exact global search.'))
    # Independent monochromatic spatial wavelengths, outside all fit windows.
    checks=[]
    fitted=np.array(joint['parameters'])
    for wave in [237.137,351.793,463.113,543.973]:
        print('INDEPENDENT SPATIAL',wave,flush=True)
        _,a=direct_grams(wave,config(truth,200,600));_,b=direct_grams(wave,config(fitted,200,600))
        checks.append(dict(wavelength_nm=wave,max_abs_R=float(np.max(abs(a-b)))))
    # A separate grid gate at a shortwave fit point; do not confuse small fit
    # residual on the same grid with continuous-limit accuracy.
    grid=[]
    for u,name in [(truth,'truth'),(fitted,'fit')]:
        print('GRID GATE',name,flush=True)
        p=config(u,200,600);_,a=direct_grams(200.26,p);_,b=direct_grams(200.26,p,1024)
        grid.append(dict(case=name,per_roi_difference_R=abs(a-b).tolist(),max_abs_R=float(np.max(abs(a-b)))))
    for result in [joint,fixed,oracle]:
        err=np.array(result['parameters'])-truth
        result['gap_error_nm']=float(err[0]*1000)
        result['angle_errors_deg']=err[1:].tolist()
        result['angle_errors_urad']=(np.deg2rad(err[1:])*1e6).tolist()
    summary=dict(truth_parameters=truth.tolist(),joint=joint,fixed_coarse_L=fixed,oracle_L_control=oracle,
         competing_basin_spatial_checks=rivals,independent_wavelengths=checks,grid_gate=grid,
         protected_hashes=hashes,elapsed_seconds=time.perf_counter()-TICK,
         scope='One noiseless known-film case with blind finite proxy search, candidate-dependent spatial residual iteration and sampled checks. NOT fullband, exact-global exclusion, statistical angle precision or experimental certification.')
    assert hashes=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    save('summary.json',summary);print('FINISHED',json.dumps(summary,ensure_ascii=False),flush=True)


if __name__=='__main__':main()
