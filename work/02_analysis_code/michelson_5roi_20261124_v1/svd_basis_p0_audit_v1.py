"""Independent propagation of first RF singular field vs combination of P0 paths."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'svd_basis_p0_audit_01';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'rf_svd_400_01/basis_coefficients.npz') as z:U=z['U'].copy()
with np.load(R/'p0_svd_basis0_01/p0_main_field.npz') as z:ref=z['fields'][:,:2].copy()
rows=[]
for pol in range(2):
 s=np.zeros_like(ref[pol])
 for j in range(13):
  with np.load(R/'p0_path_basis_400_01'/f'pol{pol}_path{j:02d}.npz') as z:s+=U[pol,j,0].conj()*z['field']
 rows.append({'polarization':pol,'relative_l2':float(np.linalg.norm(s-ref[pol])/np.linalg.norm(ref[pol]))})
r={'scope':'Actual first RF singular basis propagated to P0 vs linear combination of separately propagated paths. Only first basis, 400nm one source mode. The generated p0_svd_basis0 report generically says GH5 mode; its input is in fact a mathematical basis vector, not a physical mode.','rows':rows};(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
