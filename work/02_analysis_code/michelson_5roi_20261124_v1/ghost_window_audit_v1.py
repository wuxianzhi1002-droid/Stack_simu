"""P0 window comparison and fiber-scale absolute ghost sensitivity, not convergence proof."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'ghost_window_audit_01'
if O.exists():raise FileExistsError(O)
with np.load(R/'p0_ghost_zoom_pad16_01/p0_ghost_400.npz') as z:a=z['fields'][:,:2].copy()
with np.load(R/'p0_ghost_400_16mm_01/p0_ghost_400.npz') as z:b=z['fields'][:,:2].copy()
rel=[float(np.linalg.norm(a[i]-b[i,:,256:768,256:768])/np.linalg.norm(a[i])) for i in range(2)]
a8=json.loads((R/'ghost_fiber_partial_400_01/report.json').read_text())['rows'];a16=json.loads((R/'ghost_fiber_window16_400_01/report.json').read_text())['rows'];rows=[]
for x,y in zip(a8,a16):
 if (x['pol'],x['opd_m'])!=(y['pol'],y['opd_m']):raise ValueError('row mismatch')
 p8=np.array(x['main_arm_a']);p16=np.array(y['main_arm_a']);g8=np.array(x['ghost_fragment_arm_a']);g16=np.array(y['ghost_fragment_arm_a']);bound=np.array(x['complex_cross_change_abs_over_main_arm_a'])*p8+np.array(y['complex_cross_change_abs_over_main_arm_a'])*p16;rows.append({'pol':x['pol'],'opd_m':x['opd_m'],'max_main_power_change_relative_to_16':float(np.max(abs(p8-p16)/p16)),'max_ghost_power_difference_over_16_main':float(np.max(abs(g8-g16)/p16)),'triangle_bound_for_absolute_difference_of_complex_ghost_effects_over_16_main':float(np.max(bound/p16))})
O.mkdir();r={'scope':'400nm central mode only, same q sampling but 8mm zero-extended vs 16mm P0; compare same coordinates and fiber-scale absolute effects. Triangle bound compares these two numerical windows only, not unmodeled exterior or all-spectrum ghost bound.','common_8mm_E_relative_L2':rel,'rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
