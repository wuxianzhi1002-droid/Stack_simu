"""Independent tilted-polarization and numerical invariant cross-checks."""
import argparse
from pathlib import Path
import numpy as np
import tmm
from spatial import Cavity,P,indices
from run_tests import save
from threadpoolctl import threadpool_limits
threadpool_limits(2)

def main(out):
    rows=[]
    for w in [200.,403.,600.]:
        c=Cavity(w,n=16,side_m=80e-6,beta_deg=(.3,-.2))
        for iy,ix in [(0,0),(1,2),(3,1),(-2,3)]:
            ki=c.ki[:,iy,ix]/c.k;ko=c.ko[:,iy,ix]/c.k
            ss=np.cross(c.normal,ki);ss/=np.linalg.norm(ss)
            pi=np.cross(ss,ki);po=np.cross(ss,ko)
            angle=np.arccos(np.dot(c.normal,ki))
            for pol in ['p','s']:
                ei=pi if pol=='p' else ss
                xy=c.J[:,:,iy,ix]@ei[:2]
                eo=np.r_[xy,-np.dot(ko[:2],xy)/ko[2]]
                coefficient=np.dot(eo,po if pol=='p' else ss)
                ref=tmm.coh_tmm(pol,indices([w])[1:,0],[np.inf,*P[1:],np.inf],angle,w)['r']
                rows.append({'w_nm':w,'mode':[iy,ix],'polarization':pol,
                    'local_angle_deg':np.rad2deg(angle),'complex_amplitude_error':abs(coefficient-ref),
                    'transversality_error':abs(np.dot(eo,ko))})
    gg=np.load(out/'gram_knots.npz')['grams']
    save(out/'extra_checks.json',{'tilted_polarization_vs_independent_tmm':rows,
       'max_complex_error':max(r['complex_amplitude_error'] for r in rows),
       'gram_hermitian_max':np.max(abs(gg-gg.swapaxes(-1,-2).conj())),
       'gram_min_eigenvalue':np.linalg.eigvalsh(gg).min(),
       'passed':all(r['complex_amplitude_error']<1e-10 for r in rows)})
    print('EXTRA',max(r['complex_amplitude_error'] for r in rows),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args();main(Path(args.out))
