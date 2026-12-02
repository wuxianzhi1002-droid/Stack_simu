"""Compare ray OPL to phase at one fixed output plane point."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'scan_phase_audit_01';O.mkdir(parents=True,exist_ok=False)
runs=json.loads((R/'optiland_michelson_02/report.json').read_text(encoding='utf8'))['runs'];rows=[]
for xy in [(0.,0.),(-.25,0.),(.25,0.),(0.,-.25),(0.,.25)]:
 for direction in [(0.,0.),(.002,0.),(0.,.002)]:
  key=lambda m:f'{xy}_{direction}_transmitted_{m:+.3f}mm';zero=runs[key(0.)][-1];pos0=np.array(zero['xyz_mm']);d=np.array(zero['direction']);cos_theta=np.sqrt(1-direction[0]**2-direction[1]**2)
  for move in [-4.,4.]:
   out=runs[key(move)][-1];delta=np.array(out['xyz_mm'])-pos0;ray=out['opd_mm']-zero['opd_mm'];fixed=ray-np.dot(d,delta);expected=2*move*cos_theta
   rows.append({'xy_mm':xy,'input_direction_xy':direction,'mirror_displacement_mm':move,'ray_opl_change_mm':ray,'p1_ray_shift_mm':delta.tolist(),'fixed_point_phase_opd_mm':fixed,'expected_plane_wave_opd_mm':expected,'error_mm':fixed-expected,'shift_length_mm':float(np.linalg.norm(delta)),'expected_shift_length_mm':float(abs(2*move)*np.hypot(*direction)/cos_theta)})
report={'scope':'400 nm ideal Optiland plane-wave ray phase correction; common fixed P1 point, not coherence or actual P0','rows':rows,'max_phase_error_mm':max(abs(q['error_mm']) for q in rows),'max_shear_length_error_mm':max(abs(q['shift_length_mm']-q['expected_shift_length_mm']) for q in rows)}
(O/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2));print(json.dumps(next(q for q in rows if q['input_direction_xy']==(.002,0.) and q['mirror_displacement_mm']==4.),indent=2))
