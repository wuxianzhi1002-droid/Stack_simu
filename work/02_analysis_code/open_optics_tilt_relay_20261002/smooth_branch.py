"""Separate controlled illumination experiment; NEVER replaces hard top-hat.

E(r)=exp[-(r/0.5mm)^8], hence 1mm is the intensity 1/e^2 diameter.
Keeps all interfaces, geometry, pupil and ROI definitions unchanged.
"""
import argparse,time
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from spatial import Cavity,remove_central_factors,restore_central_factors,reconstruct
from run_tests import CONFIGS,save
from threadpoolctl import threadpool_limits
threadpool_limits(2)

def main(out):
    names=[n for n in CONFIGS if not n.startswith('pupil')];start=time.perf_counter();gridrows=[]
    kwargs={'beta_deg':(.0008,.0006),'beam_profile':'supergaussian8'}
    for w in [200.,251.55311764705883,400.,600.]:
        values=[]
        for n in [256,512]:
            c=Cavity(w,n=n,**kwargs);p=c.paths()
            values.append([c.intensity(p,**CONFIGS[name]) for name in names])
        gridrows.append({'w_nm':w,'difference_R':np.array(values[1])-values[0]})
        print('SMOOTH GRID',w,time.perf_counter()-start,flush=True)
    maxgrid=np.max(abs(np.array([r['difference_R'] for r in gridrows])),axis=0)
    save(out/'smooth_spatial_gate.json',{'checks':[{'case':name,'max_abs_R_256_to_512':maxgrid[j],
         'passed':bool(maxgrid[j]<2e-5)} for j,name in enumerate(names)],'rows':gridrows,'criterion_max_abs_R':2e-5,
         'illumination':'Separate super-Gaussian E=exp[-(r/0.5mm)^8], not original hard aperture or measured source.'})
    knots=np.unique(np.r_[np.arange(199.,601.,10.),601.]);grams=[]
    for j,w in enumerate(knots):
        c=Cavity(w,n=256,**kwargs);p=c.paths();grams.append([c.gram(p,**CONFIGS[name]) for name in names])
        if j%10==0:print('SMOOTH KNOT',j,len(knots),time.perf_counter()-start,flush=True)
    geometry=remove_central_factors(np.array(grams),knots)
    np.savez_compressed(out/'smooth_geometry_gram.npz',knots_nm=knots,geometry=geometry,case_names=names)
    spline=CubicSpline(knots,geometry,axis=0);testw=np.r_[200.,201.137,251.55311764705883,np.linspace(205.731,598.213,31)]
    exact=[];pred=[]
    for j,w in enumerate(testw):
        c=Cavity(w,n=256,**kwargs);p=c.paths();exact.append([c.intensity(p,**CONFIGS[name]) for name in names])
        gg=restore_central_factors(spline(np.array([w])),np.array([w]))[0]
        pred.append([reconstruct(gg[k][None],np.array([w]))[0] for k in range(len(names))])
    err=np.array(pred)-np.array(exact);maximum=np.max(abs(err),axis=0)
    save(out/'smooth_spectral_gate.json',{'cases':names,'wavelengths_nm':testw,'errors':err,
         'max_abs_R_per_case':maximum,'nominal_pass':bool(maximum[names.index('nominal')]<2e-5),
         'criterion_max_abs_R':2e-5,'scope':'Separate smooth beam hypothesis, 34 direct-field holdouts; not a hard-aperture repair.'})
    np.savez_compressed(out/'smooth_holdout.npz',w_nm=testw,exact=exact,pred=pred)
    print('SMOOTHFINAL grid',maxgrid,'spectral',maximum,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args();main(Path(args.out))
