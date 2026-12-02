"""N=512 re-evaluation after N=256 failed withheld-wavelength gates."""
import argparse,time
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from spatial import Cavity,remove_central_factors,restore_central_factors,reconstruct
from run_tests import save,CONFIGS
from threadpoolctl import threadpool_limits
threadpool_limits(2)

def main(out):
    old=np.load(out/'gram_knots.npz');knots=old['knots_nm'];names=list(old['case_names'])
    checkpoint=out/'gram512_checkpoint.npz';grams=[];start=time.perf_counter()
    if checkpoint.exists():grams=list(np.load(checkpoint)['grams'])
    for j,w in enumerate(knots):
        if j<len(grams):continue
        c=Cavity(w,n=512,beta_deg=(.0008,.0006));p=c.paths()
        grams.append([c.gram(p,**CONFIGS[name]) for name in names])
        if j%5==0 or j==len(knots)-1:
            np.savez_compressed(checkpoint,knots_nm=knots[:j+1],grams=np.array(grams),case_names=names)
            print('REFINE512',j,len(knots),time.perf_counter()-start,flush=True)
    grams=np.array(grams);geometry=remove_central_factors(grams,knots)
    np.savez_compressed(out/'geometry_gram512.npz',knots_nm=knots,geometry=geometry,case_names=names)
    spline=CubicSpline(knots,geometry,axis=0)
    oldw=np.load(out/'spectral_holdout.npz')['w_nm']
    # Additional holdouts not used by the failed gate or sampled knots.
    testw=np.unique(np.r_[oldw,[203.377,249.819,252.227,278.163,341.793,388.713,463.113,543.973,598.213]])
    exacts=[];preds=[]
    hc=out/'holdout512_checkpoint.npz'
    if hc.exists():
        prior=np.load(hc);exacts=list(prior['exact']);preds=list(prior['pred'])
    for j,w in enumerate(testw):
        if j<len(exacts):continue
        c=Cavity(w,n=512,beta_deg=(.0008,.0006));p=c.paths()
        exacts.append([c.intensity(p,**CONFIGS[name]) for name in names])
        gg=restore_central_factors(spline(np.array([w])),np.array([w]))[0]
        preds.append([reconstruct(gg[k][None],np.array([w]))[0] for k in range(len(names))])
        if j%5==0 or j==len(testw)-1:
            np.savez_compressed(hc,w_nm=testw[:j+1],exact=exacts,pred=preds)
            print('HOLDOUT512',j,len(testw),time.perf_counter()-start,flush=True)
    err=np.array(preds)-np.array(exacts);maxerr=np.max(abs(err),axis=0)
    report={'cases':names,'wavelengths_nm':testw,'errors':err,'max_abs_R_per_case':maxerr,
       'criterion_max_abs_R':2e-5,'nominal_pass':bool(maxerr[names.index('nominal')]<2e-5),
       'grid':512,'knots':len(knots),'method':'Geometry Gram interpolation with exact analytic TMM and carrier. N512 replaces failed N256 spectral approximation.',
       'scope':'49 withheld wavelengths; finite-grid systematic bounds still separate.'}
    save(out/'spectral_gate512.json',report);print('FINAL512',maxerr,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args();main(Path(args.out))
