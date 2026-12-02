"""Independent arm-B slow-power interpolation audit using saved full propagations."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'slow_power_audit_01'
if O.exists():raise FileExistsError(O)
inputs=['fiber_200_folded_mode00_16mm_01','fiber_400_folded_02','fiber_600_folded_mode22_16mm_01'];rows=[]
for name in inputs:
 for pol in (0,1):
  with np.load(R/name/f'pol{pol}_arm_a.npz') as z:pa=z['power'].copy()
  pos=[];power=[]
  for j in range(13):
   with np.load(R/name/f'pol{pol}_point{j:02d}.npz') as z:pos.append(float(z['opd_m']));power.append(z['power'].copy())
  pos=np.array(pos);power=np.array(power)
  for count,idx in [(5,[0,2,4,6,8]),(9,list(range(9)))]:
   pred=CubicSpline(pos[idx],power[idx],axis=0)(pos[9:]);diff=abs(pred-power[9:]);rows.append({'input':name,'polarization':pol,'nodes':count,'max_abs_error_over_arm_a':float(np.max(diff/np.maximum(pa,1e-300))),'max_relative_error_over_arm_b':float(np.max(diff/np.maximum(power[9:],1e-300)))})
O.mkdir();r={'scope':'Saved direct sample-field full-propagation arm-B power at four independent mirror positions; 200nm outer, 400nm central, 600nm central GH5 mode and each polarization. No reference, all-source or all-wavelength validation.','rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
