"""Summarize 92-node Optiland ray traces; no field or optical qualification."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'optiland_fullband_audit_01';O.mkdir(parents=True,exist_ok=False)
d=json.loads((R/'optiland_michelson_03/report.json').read_text(encoding='utf8'));run=d['runs'];waves=sorted(set(float(k.split('_')[0]) for k in run));rows=[]
for w in waves:
 for direction in [(0.,0.),(.002,0.),(0.,.002)]:
  key=lambda arm,m:f'{w:.6f}_{direction}_{arm}_{m:+.3f}mm'
  a=run[key('reflected',0)][-1];b=run[key('transmitted',0)][-1];plus=run[key('transmitted',4.)][-1];minus=run[key('transmitted',-4.)][-1]
  rows.append({'wavelength_nm':w,'input_direction_xy':direction,'p1_position_difference_mm':float(np.linalg.norm(np.array(a['xyz_mm'])-b['xyz_mm'])),'p1_direction_difference':float(np.linalg.norm(np.array(a['direction'])-b['direction'])),'zero_opl_difference_mm':b['opd_mm']-a['opd_mm'],'plus4_ray_opl_mm':plus['opd_mm']-b['opd_mm'],'minus4_ray_opl_mm':minus['opd_mm']-b['opd_mm']})
r={'scope':'Fixed 3mm ideal plate and compensator; 92 saved wavelengths excluding independently computed 400nm. No coating, field, finite aperture or five-fiber validation. Path lengths are ray OPL and not equal fixed-point phase for oblique rays.','wavelengths':len(waves),'controls':len(rows),'max_position_difference_mm':max(q['p1_position_difference_mm'] for q in rows),'max_direction_difference':max(q['p1_direction_difference'] for q in rows),'max_abs_zero_opl_mm':max(abs(q['zero_opl_difference_mm']) for q in rows),'rows':rows}
(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
