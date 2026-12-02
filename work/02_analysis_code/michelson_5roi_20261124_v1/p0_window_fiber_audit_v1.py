"""Compare P0 window effects at fixed five fibre cores with fast operator."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'p0_window_fiber_audit_01';O.mkdir(parents=True,exist_ok=False)
def read(p):
 with np.load(R/p/'mode_data.npz') as z:return {k:z[k].copy() for k in z.files if k.startswith(('arm_a','arm_b','cross_slow'))}
a=read('fast_200_mode00_8mm_01');b=read('fast_200_mode00_16mm_01');rows=[]
for pol in range(2):
 pa=a[f'arm_a_W_pol{pol}'];pb=b[f'arm_a_W_pol{pol}'];ca=a[f'cross_slow_pol{pol}'];cb=b[f'cross_slow_pol{pol}'];rows.append({'polarization':pol,'arm_a_8_over_16_minus1':(pa/pb-1).tolist(),'max_slow_cross_difference_over_16_arm_a':float(np.max(abs(ca-cb)/pb[None,:])),'cross_zpd_8_over_16_minus1':(abs(ca[4])/abs(cb[4])-1).tolist()})
r={'scope':'200nm off-axis mode, two fixed P0 numerical windows same center and sampling, same working fast FTS/relay; not physical aperture loss or independently validated full propagation.','rows':rows};(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
