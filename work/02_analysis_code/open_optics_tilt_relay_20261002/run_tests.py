"""Reproducible staged gates, no edits to the formal forward/inverse code."""
import argparse, hashlib, importlib.metadata, json, sys, time
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from threadpoolctl import threadpool_limits
from spatial import Cavity,P,ROOT,indices,rt,reconstruct
from interfaces import cavity_r

threadpool_limits(2)

def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else float(v)),encoding='utf-8')

def manifest(out):
    paths=['work/02_analysis_code/tmm_joint_inversion_v10.py',
        'wiki/04_Experiments/OpenSource_Optical_System_Survey_20260930.md',
        'wiki/CURRENT_SIMULATION_TASK.md',
        'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz']
    save(out/'input_manifest.json',{'sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
        'versions':{p:importlib.metadata.version(p) for p in ['numpy','scipy','finufft','tmm','prysm','hcipy']}})

def gates(out):
    manifest(out); rows=[]
    # Independent direct synthesis checks NUFFT sign, origin, axis order, normalization.
    c=Cavity(403,n=16,side_m=120e-6,beta_deg=(.013,-.009))
    rng=np.random.default_rng(20261002); ef=rng.normal(size=(2,16,16))+1j*rng.normal(size=(2,16,16))
    got=c.wafer(ef); coeff=np.einsum('ijyx,jyx->iyx',c.J,ef)*c.wafer_phase*c.origin
    direct=(coeff.reshape(2,-1)@np.exp(1j*(c.ko[0].ravel()[:,None]*c.x.ravel()+c.ko[1].ravel()[:,None]*c.y.ravel()))).reshape(2,16,16)
    rows.append({'test':'2D NUFFT versus independent direct sum','error':np.linalg.norm(got-direct)/np.linalg.norm(direct),'limit':2e-11})
    # Exact parallel finite-beam angular TMM, not just a single central plane wave.
    for w in [200.,403.,600.]:
        c=Cavity(w,n=128,beta_deg=(0.,0.)); paths=c.paths(16)
        actual=np.sum(paths*np.exp(1j*np.arange(17)*c.phi)[:,None,None,None],axis=0)
        ef=np.fft.fft2(c.incident); ap=ef[0]*c.cp+ef[1]*c.sp; ass=-ef[0]*c.sp+ef[1]*c.cp
        nmat=indices([w])[:,:,None]; tr=np.hypot(c.kx,c.ky)/c.k
        rp=rt(np.full((c.n,c.n),w),nmat,P,tr,'p')[0]; rs=rt(np.full((c.n,c.n),w),nmat,P,tr,'s')[0]
        exact=np.fft.ifft2(np.array([rp*ap*c.cp-rs*ass*c.sp,rp*ap*c.sp+rs*ass*c.cp]))
        rows.append({'test':f'parallel vector angular TMM {w} nm','error':np.linalg.norm(actual-exact)/np.linalg.norm(exact),'limit':3e-10})
    # Oblique plane wave: reflected k, phase and Jones amplitude tested at a FFT-bin mode.
    c=Cavity(403,n=32,side_m=160e-6,beta_deg=(.3,-.2)); ef=np.zeros((2,32,32),complex)
    ef[0,1,2]=c.n**2/c.origin[1,2]/c.n**2
    got=c.wafer(ef)
    expected=c.J[:,0,1,2,None,None]*np.exp(1j*(c.ko[0,1,2]*c.x+c.ko[1,1,2]*c.y))*c.wafer_phase[1,2]
    rows.append({'test':'oblique plane-wave reflected phase and polarization','error':np.linalg.norm(got-expected)/np.linalg.norm(expected),'limit':2e-11})
    c=Cavity(400,n=256,beta_deg=(.0008,.0006)); paths=c.paths(20)
    ref=c.intensity(paths); convergence=[]
    for k in [4,8,12,16,20]: convergence.append({'returns':k,'R':c.intensity(paths[:k+1]),'delta_R':c.intensity(paths[:k+1])-ref})
    rows.append({'test':'12 versus 20 returns','error':abs(convergence[2]['delta_R']),'limit':1e-9})
    # M=.25 amplitude factor 1/|M| and image pixel area M^2 exactly cancel.
    e,u=c.image(paths[1]); intensity=np.real(np.sum(e*np.conj(u),axis=0))
    power_obj=intensity.sum()*c.dx**2; power_img=(intensity/.25**2).sum()*(c.dx*.25)**2
    rows.append({'test':'ideal relay magnification power normalization','error':abs(power_img/power_obj-1),'limit':1e-13})
    report={'checks':rows,'returns_convergence':convergence,'passed':all(r['error']<r['limit'] for r in rows),
        'scope':'Planar isotropic wafer; 2D vector angular map + RF boundary. No dtmm full wedge certification.'}
    save(out/'gates.json',report);print(json.dumps(report,default=float),flush=True)
    if not report['passed']:raise RuntimeError('Core gate failed; do not integrate')

CONFIGS={
 'roi100':{'roi_diameter_m':100e-6},
 'nominal':{},
 'roi400':{'roi_diameter_m':400e-6},
 'offset_x50':{'roi_center_m':(50e-6,0.)},
 'offset_y50':{'roi_center_m':(0.,50e-6)},
 'pupil002':{'na':.002},
 'pupil0003':{'na':.0003},
 'focus100':{'focus_depth_m':100e-6},
}

def spatial(out):
    if not json.loads((out/'gates.json').read_text())['passed']:raise RuntimeError('Gate missing')
    rows=[]; start=time.perf_counter()
    for w in [200.,300.137,400.,500.231,600.]:
        for n,side in [(128,1.6e-3),(256,1.6e-3),(512,1.6e-3),(512,2.4e-3)]:
            c=Cavity(w,n=n,side_m=side,beta_deg=(.0008,.0006)); paths=c.paths()
            for name,cfg in CONFIGS.items():
                rows.append({'w_nm':w,'N':n,'side_m':side,'case':name,'R':c.intensity(paths,**cfg)})
            print('SPATIAL',w,n,side,'seconds',time.perf_counter()-start,flush=True)
    checks=[]
    for w in sorted(set(r['w_nm'] for r in rows)):
        for name in CONFIGS:
            rr=[r for r in rows if r['w_nm']==w and r['case']==name]
            checks.append({'w_nm':w,'case':name,'N256_to_512_abs_R':abs(rr[1]['R']-rr[2]['R']),
                          'expanded_box_abs_R':abs(rr[2]['R']-rr[3]['R'])})
    # ROI area quadrature independently refined.
    c=Cavity(400,n=256,beta_deg=(.0008,.0006)); paths=c.paths()
    quad=[{'sub':s,'R':c.intensity(paths,sub=s)} for s in [4,8,16,32]]
    save(out/'spatial.json',{'rows':rows,'convergence':checks,'ROI_subpixel_quadrature':quad,
         'criterion_max_abs_R':2e-5,'nominal_pass':all(max(r['N256_to_512_abs_R'],r['expanded_box_abs_R'])<2e-5 for r in checks if r['case']=='nominal'),
         'note':'N=128 cannot represent the full 0.0125 pupil at 200 nm; diagnostic only. A changed box also changes pupil sampling.'})
    # Persist actual complex fields, not rendered geometry.
    np.savez_compressed(out/'fields_400nm.npz',x_m=c.x,y_m=c.y,
         total_field=np.sum(paths*np.exp(1j*np.arange(len(paths))*c.phi)[:,None,None,None],axis=0),
         image_nominal=c.image(np.sum(paths*np.exp(1j*np.arange(len(paths))*c.phi)[:,None,None,None],axis=0))[0])

def spectral(out):
    spatial_report=json.loads((out/'spatial.json').read_text())
    if not spatial_report['nominal_pass']:raise RuntimeError('Spatial gate failed')
    start=time.perf_counter(); knots=np.arange(199.,601.001,5.); knots=np.unique(np.r_[knots,601.])
    configs=[name for name in CONFIGS if max(max(r['N256_to_512_abs_R'],r['expanded_box_abs_R'])
         for r in spatial_report['convergence'] if r['case']==name)<spatial_report['criterion_max_abs_R']]
    grams=[]
    checkpoint=out/'gram_checkpoint.npz'
    if checkpoint.exists():
        prior=np.load(checkpoint)
        if list(prior['case_names'])!=configs:raise RuntimeError('Checkpoint configuration changed')
        if not np.array_equal(prior['knots_nm'],knots[:len(prior['knots_nm'])]):raise RuntimeError('Checkpoint wavelengths changed')
        grams=list(prior['grams'])
    for wi,w in enumerate(knots):
        if wi<len(grams):continue
        c=Cavity(w,n=256,beta_deg=(.0008,.0006)); paths=c.paths()
        grams.append([c.gram(paths,**CONFIGS[name]) for name in configs])
        if wi%5==0 or wi==len(knots)-1:
            np.savez_compressed(checkpoint,knots_nm=knots[:wi+1],grams=np.array(grams),case_names=configs)
        if wi%10==0: print('GRAM',wi,len(knots),'seconds',time.perf_counter()-start,flush=True)
    grams=np.array(grams); np.savez_compressed(out/'gram_knots.npz',knots_nm=knots,grams=grams,case_names=configs)
    spline=CubicSpline(knots,grams,axis=0)
    # Independent wavelengths include short-wave edge and uniformly distributed non-knots.
    testw=np.r_[200.,201.137,202.519,np.linspace(205.731,595.219,35),599.347,600.]
    errs=[]; exacts=[]; approximations=[]
    for wi,w in enumerate(testw):
        c=Cavity(w,n=256,beta_deg=(.0008,.0006)); paths=c.paths()
        exact=np.array([c.intensity(paths,**CONFIGS[name]) for name in configs])
        pred=np.array([reconstruct(spline(w)[j][None],np.array([w]))[0] for j in range(len(configs))])
        exacts.append(exact);approximations.append(pred);errs.append(pred-exact)
    errs=np.array(errs); passed=np.max(abs(errs[:,configs.index('nominal')]))<2e-5
    save(out/'spectral_gate.json',{'wavelengths_nm':testw,'cases':configs,'errors':errs,
         'max_abs_R_per_case':np.max(abs(errs),axis=0),'criterion_max_abs_R':2e-5,'nominal_pass':bool(passed),
         'method':'Interpolate slow path Gram matrices, NEVER undersample raw fringes; exact carrier on strict grid.',
         'scope':'Interpolation gate checked at 40 withheld wavelengths, not a rigorous uniform error bound.'})
    np.savez_compressed(out/'spectral_holdout.npz',w_nm=testw,exact=exacts,approx=approximations)
    print('SPECTRAL_GATE',passed,np.max(abs(errs),axis=0),flush=True)
    if not passed:raise RuntimeError('Spectral interpolation not released')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['gates','spatial','spectral']);ap.add_argument('--out',required=True);args=ap.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    globals()[args.stage](out)
