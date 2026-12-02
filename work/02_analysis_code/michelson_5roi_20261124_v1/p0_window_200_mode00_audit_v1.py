"""Same physical P0 field with 8mm vs 16mm numerical windows."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'p0_window_200_mode00_audit_01';O.mkdir(parents=True,exist_ok=False)
def get(name):
 with np.load(R/name/'p0_main_field.npz') as z:return z['fields'].copy(),z['x_m'].copy()
a,x=get('p0_200_mode00_01');b,y=get('p0_200_mode00_16mm_01');assert np.allclose(x,y[256:768],rtol=0,atol=1e-15);crop=b[:,:,256:768,256:768];dx=x[1]-x[0]
def flux(f):return np.real(np.sum(f[:,0]*f[:,3].conj()-f[:,1]*f[:,2].conj(),axis=(1,2)))*.5*dx**2
pa=flux(a);pb=flux(b);rows=[]
for i in range(2):rows.append({'polarization':i,'common_window_field_relative_l2':float(np.linalg.norm(a[i]-crop[i])/np.linalg.norm(crop[i])),'8mm_flux_W':float(pa[i]),'16mm_flux_W':float(pb[i]),'8mm_fraction_of_16mm_flux':float(pa[i]/pb[i])})
r={'scope':'Same P0 position, sample spacing and fixed optical layout; only new propagation window changed. No physical aperture was applied. This is not a historic upstream convergence rerun. Downstream effects not yet checked.','rows':rows};(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
