"""Extract saved 400nm complex CPU controls for GPU equivalence; no propagation."""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/control_inputs_01'
if O.exists():raise FileExistsError(O)
with np.load(R/'rf_control_01/rf_return_central_400nm.npz') as z:rf=z['field'].copy()
with np.load(R/'p0_400_mode22_16mm_01/p0_main_field.npz') as z:p0=z['fields'][:,:2].copy()
with np.load(R/'fiber_400_folded_02/fiber_data.npz') as z:ref={k:z[k].copy() for k in ('slow_opd_m','arm_a_W_pol0','arm_a_W_pol1','arm_b_slow_W_pol0','arm_b_slow_W_pol1','cross_slow_pol0','cross_slow_pol1')}
O.mkdir(parents=True)
with (O/'controls.npz').open('xb') as f:np.savez_compressed(f,rf=rf,p0=p0,**ref)
h=hashlib.sha256((O/'controls.npz').read_bytes()).hexdigest();r={'scope':'Copied array subsets from saved CPU controls only; no new propagation. CPU fiber baseline uses 8mm P0, while saved P0 baseline is 16mm; downstream comparisons must acknowledge that difference.','inputs':['rf_control_01/rf_return_central_400nm.npz','p0_400_mode22_16mm_01/p0_main_field.npz','fiber_400_folded_02/fiber_data.npz'],'file_sha256':h};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
