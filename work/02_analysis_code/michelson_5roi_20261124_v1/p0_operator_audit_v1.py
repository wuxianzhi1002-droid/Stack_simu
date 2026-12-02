"""Validate reusable RF->P0 operator against two saved adaptive runs."""
import json,time
from pathlib import Path
import numpy as np
from p0_operator_v1 import P0Operator
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'p0_operator_audit_01';O.mkdir(parents=True,exist_ok=False);rows=[]
for wav,rf,ref in [(200,'rf_200_mode00_01','p0_200_mode00_adaptive_01'),(600,'rf_600_mode22_01','p0_600_mode22_adaptive_01')]:
 meta=json.loads((D/f'field_{wav:.6f}.json').read_text(encoding='utf8'));start=time.perf_counter();op=P0Operator(meta)
 with np.load(R/rf/'rf_return_central_400nm.npz') as z:field=z['field'].copy()
 with np.load(R/ref/'p0_main_field.npz') as z:old=z['fields'][:,:2].copy()
 for pol in range(2):
  new=op.apply(field[pol]);rows.append({'wavelength_nm':wav,'polarization':pol,'relative_l2':float(np.linalg.norm(new-old[pol])/np.linalg.norm(old[pol]))})
 print('completed',wav,'seconds',time.perf_counter()-start,flush=True);del op
r={'scope':'Refactored reusable P0 operator vs saved adaptive code, same numerical model, two cases. No independent physical qualification.','rows':rows};(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
