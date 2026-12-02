"""Audit sparse-band ghost wave field and padding sensitivity."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'ghost_tail_audit_01';O.mkdir(parents=True,exist_ok=False)
def field(name):
 with np.load(R/name/'p0_ghost_400.npz') as z:return z['fields'].copy()
a=field('p0_ghost_main_band_pad4_01');b=field('p0_ghost_main_band_sparse_pad4_01');c=field('p0_ghost_main_band_sparse_pad8_01');d=field('p0_ghost_main_band_sparse_pad16_01')
def err(x,y):return [float(np.linalg.norm(x[i]-y[i])/np.linalg.norm(y[i])) for i in range(2)]
def power(z):return .5*np.real(np.sum(z[:,0]*z[:,3].conj()-z[:,1]*z[:,2].conj(),axis=(-2,-1)))*(8e-3/512)**2
r={'scope':'400 nm central GH5 two polarizations, first ghost, common P0 8mm square and Nyquist-limited angular square. Not physical stop leakage, finite apertures or all modes.','pad4_full_to_sparse_complex_l2':err(a,b),'pad8_to_pad16_complex_l2':err(c,d),'pad8_flux_W':power(c).tolist(),'pad16_flux_W':power(d).tolist(),'pad8_vs_pad16_flux_relative':(power(c)/power(d)-1).tolist(),'conclusion':'Unconverged ghost tail: not a leakage specification or upper bound.'}
(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
