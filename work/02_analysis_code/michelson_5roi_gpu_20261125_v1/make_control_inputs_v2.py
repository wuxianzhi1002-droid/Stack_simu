"""Extract saved 200nm off-axis CPU control arrays; no propagation."""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/control_inputs_200_01'
if O.exists():raise FileExistsError(O)
with np.load(R/'rf_200_mode00_01/rf_return_central_400nm.npz') as z:rf=z['field'].copy()
with np.load(R/'p0_200_mode00_16mm_01/p0_main_field.npz') as z:p0=z['fields'][:,:2].copy()
with np.load(R/'fast_200_mode00_16mm_01/mode_data.npz') as z:ref={k:z[k].copy() for k in ('slow_opd_m','arm_a_W_pol0','arm_a_W_pol1','arm_b_slow_W_pol0','arm_b_slow_W_pol1','cross_slow_pol0','cross_slow_pol1','fiber_field_a_pol0','fiber_field_a_pol1')}
O.mkdir(parents=True)
with (O/'controls.npz').open('xb') as f:np.savez_compressed(f,rf=rf,p0=p0,**ref)
h=hashlib.sha256((O/'controls.npz').read_bytes()).hexdigest();r={'scope':'Saved CPU 200nm off-axis arrays only, same 16mm P0 and fast relay; no propagation or historical convergence rerun.','inputs':['rf_200_mode00_01','p0_200_mode00_16mm_01','fast_200_mode00_16mm_01'],'file_sha256':h};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
