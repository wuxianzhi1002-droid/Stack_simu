"""Fullband conditional model-mismatch tests with unchanged strict instrument.

No additional fit nuisance, measured gap angle fixed; RF material matched in
both truth and fit. These are local paired bias tests, NOT global D_h coverage.
"""
import argparse, copy, json, sys, time
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
from threadpoolctl import threadpool_limits
from spatial import ROOT,P,indices,rt,reconstruct,restore_central_factors
from run_tests import save
from fullband_limit import Flat

threadpool_limits(2)
sys.path.insert(0,str(ROOT/'work/02_analysis_code/gpu_acc'))
from v16_optimizer.eq99x_spectrometer import Eq99xNumpyStrictSpectrometerBackend

class Platform:
    def __init__(self):
        inp=np.load(ROOT/'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz',allow_pickle=False)
        self.axis=inp['axis'];self.sigma=inp['sigma'];self.config=json.loads(inp['config_json'].item())
        self.formal=Eq99xNumpyStrictSpectrometerBackend(self.axis/1000,self.config,float(inp['margin'])).model
        self.w=self.formal.internal_nm;self.fixed=np.sin(np.deg2rad(.1));self.flat=Flat(self.w,indices(self.w),self.fixed)
        self.lo=np.array([95000.,20.,1.,30.,30.]);self.hi=np.array([105000.,40.,20.,50.,50.])
        self.scale=self.hi-self.lo
    def response(self,r,source_factor=None,ils_factor=1.,shared_source=False):
        f=self.formal
        if ils_factor==1 and source_factor is None:
            return f.exposure_ratio*f._convolve_and_sample(f.electron_weight*r)/f.reference_sampled
        weight=f.electron_weight*(1 if source_factor is None else source_factor)
        def conv(a):
            return np.interp(f.reported_nm,f.internal_nm,gaussian_filter1d(a,
                f.ils_sigma_nm/f.internal_step_nm*ils_factor,mode='nearest',truncate=f.ils_truncate_sigma))
        denominator=conv(weight if shared_source else f.electron_weight)
        return f.exposure_ratio*conv(weight*r)/denominator
    def predict(self,p):return self.response(self.flat.raw(p))
    def fit(self,data):
        fit=least_squares(lambda u:(self.predict(self.lo+self.scale*u)-data)/self.sigma,
            (P-self.lo)/self.scale,bounds=(np.zeros(5),np.ones(5)),diff_step=1e-5,
            max_nfev=65,xtol=1e-10,ftol=1e-9,gtol=1e-7)
        p=self.lo+self.scale*fit.x; residual=self.predict(p)-data
        return {'parameters_nm':p,'gap_bias_vs_origin_nm':p[0]-P[0],
            'film_bias_nm':p[1:]-P[1:],'RMSE':np.sqrt(np.mean(residual**2)),
            'rho':np.linalg.norm(residual/self.sigma),'success':bool(fit.success),
            'active_mask':fit.active_mask,'nfev':fit.nfev},residual

def fullband(out,variant='hard'):
    prefix='' if variant=='hard' else 'smooth_'
    gate=json.loads((out/('spectral_gate512.json' if variant=='hard' else 'smooth_spectral_gate.json')).read_text())
    spatial_gate=json.loads((out/('spatial_gate512.json' if variant=='hard' else 'smooth_spatial_gate.json')).read_text())
    allowed={r['case']:r['passed'] for r in spatial_gate['checks']}
    if not any(v<gate['criterion_max_abs_R'] and allowed[n] for n,v in zip(gate['cases'],gate['max_abs_R_per_case'])):
        raise RuntimeError('No branch passes both gates; paired fit not permitted')
    plat=Platform(); a=np.load(out/('geometry_gram512.npz' if variant=='hard' else 'smooth_geometry_gram.npz')); names=list(a['case_names']); knots=a['knots_nm']
    if plat.w.min()<knots.min() or plat.w.max()>knots.max():raise RuntimeError('No spline extrapolation permitted')
    spline=CubicSpline(knots,a['geometry'],axis=0); spectra=np.empty((len(names),len(plat.w)))
    for start in range(0,len(plat.w),2048):
        w=plat.w[start:start+2048];gg=restore_central_factors(spline(w),w)
        for j in range(len(names)):spectra[j,start:start+len(w)]=reconstruct(gg[:,j],w)
    rows=[];truth=[];res=[]
    for j,name in enumerate(names):
        if gate['max_abs_R_per_case'][j]>=gate['criterion_max_abs_R'] or not allowed[name]:
            rows.append({'case':name,'released':False,'reason':'interpolation or N512->1024 gate failed'});continue
        y=plat.response(spectra[j]); row,r=plat.fit(y);row['case']=name;row['released']=True
        center=(50e-6,0) if name=='offset_x50' else ((0,50e-6) if name=='offset_y50' else (0,0))
        actual_shift_nm=1e9*np.dot(np.tan(np.deg2rad([.0008,.0006])),center)
        row['true_ROI_center_gap_shift_nm']=actual_shift_nm
        row['gap_bias_vs_ROI_center_nm']=row['gap_bias_vs_origin_nm']-actual_shift_nm
        row['height_bias_vs_ROI_center_nm']=-row['gap_bias_vs_ROI_center_nm']
        rows.append(row);truth.append(y);res.append(r);print('PAIR',name,json.dumps(row,default=lambda a:a.tolist()),flush=True)
        save(out/(prefix+'paired.json'),{'scope':'Local matched-RF single-angle fit of 2D tilted finite-beam forward; noiseless systematic bias only.',
            'illumination_variant':variant,
            'rows':rows,'noise_metric':'historical sigma_R assumed diagonal; not newly calibrated experimental noise',
            'global_identifiability_verified':False,'interval_coverage_verified':False})
    save(out/(prefix+'paired.json'),{'scope':'Local matched-RF single-angle fit; noiseless systematic bias only.',
        'illumination_variant':variant,'rows':rows,'global_identifiability_verified':False,'interval_coverage_verified':False,
        'noise_metric':'historical diagonal sigma_R, not measured new-hardware uncertainty'})
    np.savez_compressed(out/(prefix+'paired_spectra.npz'),w_nm=plat.axis,case_names=[r['case'] for r in rows if r['released']],truth=truth,residual=res,sigma=plat.sigma)
    # Linear model-error projection quantifies the local numerical error amplification.
    step=np.array([.02,.002,.002,.002,.002]);jac=[]
    for j,h in enumerate(step):
        delta=np.zeros(5);delta[j]=h
        jac.append((plat.predict(P+delta)-plat.predict(P-delta))/(2*h)/plat.sigma)
    jac=np.array(jac).T; sensitivity=np.linalg.pinv(jac)[0]/plat.sigma
    save(out/(prefix+'numerical_sensitivity.json'),{'gap_nm_per_uniform_R_error_L1':np.sum(abs(sensitivity)),
        'interpretation':'Worst-sign local linear bound: max absolute observed spectral numerical error times this factor. Not global or a rigorous interpolation bound.',
        'singular_values':np.linalg.svd(jac,compute_uv=False)})

def sensitivity(out):
    plat=Platform();raw=plat.flat.raw(P);rows=[];truth=[];res=[]
    def case(name,y,assumption):
        row,r=plat.fit(y);row.update(case=name,assumption=assumption);rows.append(row);truth.append(y);res.append(r)
        print('SENSITIVITY',name,row['gap_bias_vs_origin_nm'],row['RMSE'],flush=True)
        save(out/'sensitivity.json',{'scope':'Separate controlled parallel-plane sensitivities, NOT silently merged into the spatial model. No real uncertainty distribution claimed.','rows':rows})
    case('matched_control',plat.response(raw),'Identical matched RF and strict ILS in truth/fit.')
    for f in [.9,1.1,1.5]:case(f'ILS_{f:.1f}',plat.response(raw,ils_factor=f),f'Truth FWHM={.02*f} nm; fit retains 0.02 nm; not a measured ILS tolerance.')
    slope=(plat.w-400.)/200.
    for amp in [.001,.01]:
        case(f'differential_source_tilt_{amp}',plat.response(raw,source_factor=1+amp*slope),f'Sample-only spectral tilt +/- {amp*100}% across band; reference unchanged.')
    case('common_source_tilt_1percent',plat.response(raw,source_factor=1+.01*slope,shared_source=True),'Both channels have same 1% spectral tilt; only noncommutation with ILS remains.')
    for thickness in [1.,5.]:
        ni=np.insert(indices(plat.w),1,1.7,axis=0)
        rr=rt(plat.w,ni,np.r_[thickness,P],plat.fixed)[2]
        case(f'hypothetical_RF_layer_{thickness}nm',plat.response(rr),f'Lossless n=1.7, {thickness} nm RF coating. Reciprocal TMM interfaces; illustrative only, no vendor coating claim. Gap measured from coating bottom.')
    # Independent incoherent angular ensemble, finite source assumption only.
    from numpy.polynomial.hermite import hermgauss
    source={}
    for order in [3,5]:
        x,weight=hermgauss(order); weight/=np.sqrt(np.pi); rr=np.zeros_like(raw)
        for i in range(order):
            for j in range(order):
                theta=np.array([np.deg2rad(.1),0.])+np.sqrt(2)*x[[i,j]]*np.array([100e-6,180e-6])/2.354820045/203.2e-3
                transverse=np.linalg.norm(np.sin(theta))
                n=indices(plat.w);c=np.sqrt(1-(transverse/n)**2+0j)
                # Global Ex decomposed into local p/s in each azimuth.
                pweight=np.sin(theta[0])**2/max(transverse**2,1e-300)
                rp=Flat(plat.w,n,transverse).raw(P)
                rs=rt(plat.w,n,P,transverse,'s')[2]
                rr+=weight[i]*weight[j]*(pweight*rp+(1-pweight)*rs)
        source[order]=plat.response(rr)
    case('assumed_finite_source_5x5',source[5],'Independent Gaussian angular modes, plasma FWHM100x180um/f203.2mm. Parallel infinite plane, not measured EQ99X coherence and not combined with wedge.')
    save(out/'source_quadrature.json',{'max_abs_R_3x3_to_5x5':np.max(abs(source[3]-source[5])),
         'weighted_rho_3x3_to_5x5':np.linalg.norm((source[3]-source[5])/plat.sigma)})
    np.savez_compressed(out/'sensitivity_spectra.npz',w_nm=plat.axis,case_names=[r['case'] for r in rows],truth=truth,residual=res,sigma=plat.sigma)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['fullband','sensitivity']);ap.add_argument('--out',required=True);ap.add_argument('--variant',choices=['hard','smooth'],default='hard');args=ap.parse_args()
    if args.stage=='fullband':fullband(Path(args.out),args.variant)
    else:sensitivity(Path(args.out))
