"""Reconstruct saved P0 complex field from 13 independently propagated paths."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'p0_path_sum_audit_01';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'rf_path_basis_400_01/rf_path_basis.npz') as z:phi=z['phi'].copy()
with np.load(R/'p0_main_zoom2_pad16_01/p0_main_400.npz') as z:ref=z['fields'][:,:2].copy()
rows=[]
for pol in range(2):
 total=np.zeros_like(ref[pol]);
 for j in range(13):
  with np.load(R/'p0_path_basis_400_01'/f'pol{pol}_path{j:02d}.npz') as z:total+=z['field']*np.exp(1j*j*phi[pol])
 rows.append({'polarization':pol,'relative_l2':float(np.linalg.norm(total-ref[pol])/np.linalg.norm(ref[pol]))})
r={'scope':'400nm central source paths recombination at P0; linearity only, not source or historical convergence.','rows':rows};(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
