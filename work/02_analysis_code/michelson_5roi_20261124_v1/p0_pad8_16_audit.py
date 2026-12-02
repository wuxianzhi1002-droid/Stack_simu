"""Compare saved P0 8x and 16x zero padded complex fields."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'p0_audit_02';O.mkdir(parents=True,exist_ok=False)
def load(n):
 with np.load(R/n/'p0_main_400.npz') as z:return z['fields'].copy()
a=load('p0_wave_sparse_pad8_01');b=load('p0_wave_sparse_pad16_01');crop=np.s_[:,:,128:384,128:384]
def error(x,y):return [float(np.linalg.norm(x[i]-y[i])/np.linalg.norm(y[i])) for i in range(2)]
def power(z):return .5*np.real(np.sum(z[:,0]*z[:,3].conj()-z[:,1]*z[:,2].conj(),axis=(-2,-1)))*(8e-3/512)**2
r={'scope':'400 nm central source; compare new propagation input padding, not legacy source/OAP convergence','pad8_vs_16_full_complex_relative_l2':error(a,b),'pad8_vs_16_central_4mm_complex_relative_l2':error(a[crop],b[crop]),'pad8_vs_16_full_flux_relative':(power(a)/power(b)-1).tolist(),'phase_reference':'no fitted global phase removed; both use the same physical reference','qualification':'No declared tolerance passed; no independent output sampling or finite-interface-aperture check.'}
(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
