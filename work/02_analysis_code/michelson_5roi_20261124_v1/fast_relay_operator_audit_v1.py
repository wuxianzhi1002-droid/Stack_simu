"""Refactored relay vs saved single-mode fast outputs."""
import json,time
from pathlib import Path
import numpy as np
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'fast_relay_operator_audit_01';O.mkdir(parents=True,exist_ok=False);rows=[]
for w,p0,jones,reference,file,N,side in [(400,'p0_main_zoom2_pad16_01','vector_fts_transfer_01','fast_sample_400_mode22_01','p0_main_400.npz',512,.008),(200,'p0_200_mode00_16mm_01','vector_fts_200_16mm_01','fast_200_mode00_16mm_01','p0_main_field.npz',1024,.016)]:
 meta=json.loads((D/f'field_{w:.6f}.json').read_text(encoding='utf8'));start=time.perf_counter();op=FastRelay(meta,R/jones/'transfer.npz',N,side)
 with np.load(R/p0/file) as z:E=z['fields'][:,:2].copy()
 with np.load(R/reference/'mode_data.npz') as z:ref=[z[f'fiber_field_a_pol{i}'].copy() for i in range(2)]
 for i in range(2):
  Fa,Fb=op.spectral(E[i]);A=op.apply(Fa);rows.append({'wavelength_nm':w,'polarization':i,'field_relative_l2':float(np.linalg.norm(A-ref[i])/np.linalg.norm(ref[i]))})
 print('completed',w,'seconds',time.perf_counter()-start,flush=True)
r={'scope':'Implementation refactor equality to saved fast relay only; not full propagation qualification.','rows':rows};(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
