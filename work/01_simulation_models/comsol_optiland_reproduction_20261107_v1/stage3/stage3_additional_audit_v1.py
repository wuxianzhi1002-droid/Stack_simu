from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import numpy as np,json,csv,sys
P=Path(__file__).resolve().parent;root=P.parents[3];sys.path.insert(0,str(root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1'));from extract_spectrum_v7 import extract_spectrum
settings=json.loads((P/'settings_v1.json').read_text());z=np.load(P/'comsol_pixel_transfer_v1.npz');cal={k:z[k] for k in z.files};z=np.load(P/'flat_response_v1.npz');flat={k:z[k] for k in z.files};z=np.load(P/'science_frame_coarse_v1.npz');adu=z['expected_ADU'];read=(adu-100)*2-.002;coarse=extract_spectrum(read,cal,flat,settings)
with (P/'recovered_uniform_v1.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
lam=np.array([float(r['lambda_nm']) for r in rows]);fine=np.array([float(r['power_W_per_nm']) for r in rows]);valid=np.array([bool(int(r['valid'])) for r in rows]);S0=1.2018309886183792e-12;rel=fine/S0-1;inside=valid&(lam>200.1)&(lam<599.9);edges=valid&~inside;delta=(fine-coarse['power_W_per_nm'])/S0;i=np.flatnonzero(inside)[np.argmax(abs(rel[inside]))]
with (P/'recovered_uniform_coarse_v1.csv').open('w',encoding='utf8',newline='') as f:
 w=csv.writer(f);w.writerow(['lambda_nm','power_W_per_nm','bin_power_W','valid']);w.writerows(zip(lam,coarse['power_W_per_nm'],coarse['power_bin_W'],coarse['valid'].astype(int)))
d={'worst_interior_lambda_nm':float(lam[i]),'worst_interior_relative_error':float(rel[i]),'edge_valid_bins':int(edges.sum()),'edge_max_abs_relative_error':float(np.max(abs(rel[edges]))),'fine_minus_coarse_interior_relative_rms':float(np.sqrt(np.mean(delta[inside]**2))),'fine_minus_coarse_interior_relative_max':float(np.max(abs(delta[inside]))),'flat_underflow_e':float(flat['underflow_e']),'flat_overflow_e':float(flat['overflow_e']),'coarse_valid_bins':int(coarse['valid'].sum()),'note':'Comparison is after blind extraction; 0.005 nm same-grid flat is algebraic control, 0.0025 nm science is main result.'}
(P/'stage3_additional_audit_v1.json').write_text(json.dumps(d,indent=2));print(json.dumps(d,indent=2))
