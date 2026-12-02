"""Read preserved native chief arrays into the single detector coordinate system."""
import json,csv,hashlib
from pathlib import Path
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];O=ROOT/'work/04_results_and_datasets'/C.name
S=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v13';r=json.loads((S/'native_p1_seed_report.json').read_text(encoding='utf-8'));tab=json.loads((S/'surface_table.json').read_text(encoding='utf-8'))
det=next(q for q in tab if q['name']=='Fixed_8192_detector');cam=next(q for q in tab if q['name']=='Camera_OAP');R=np.array(det['R']);p=np.array(det['P']);Rc=np.array(cam['R']);pc=np.array(cam['P'])
rows=[];work=[]
for c in r['cases']:
 for j,ray in enumerate(c['rays']['Fixed_8192_detector'],1):
  ray=np.array(ray);local=R.T@(ray[3:6]-p);cr=np.array(c['rays']['Camera_OAP'][j-1]);cl=Rc.T@(cr[3:6]-pc)
  row={'wavelength_nm':1000*c['wavelength_um'],'order':c['order'],'j':j,'error':int(ray[1]),'vignette':int(ray[2]),'detector_x_mm':float(local[0]),'detector_y_mm':float(local[1]),'camera_local_x_mm':float(cl[0]),'camera_local_y_mm':float(cl[1])}
  rows.append(row)
  nominal_order=int(round(2*np.sin(np.deg2rad(63.435))/(c['wavelength_um']*.079)))
  if c['order']==nominal_order and ray[1]==0:work.append(row)
xy=np.array([[q['detector_x_mm'],q['detector_y_mm']] for q in work]);lo=xy.min(0);hi=xy.max(0);shift=(lo+hi)/2
summary={'task_id':r['task_id'],'report_id':r['report_id'],'phase':'P1 seed diagnostic','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'input_report_sha256':hashlib.sha256((S/'native_p1_seed_report.json').read_bytes()).hexdigest(),'working_order_chief_bounds_mm':[lo.tolist(),hi.tolist()],'suggested_single_detector_shift_mm':shift.tolist(),
 'working_order_chief_span_mm':(hi-lo).tolist(),'working_order_camera_chief_max_radius_about_x100_mm':max(np.hypot(q['camera_local_x_mm']-100,q['camera_local_y_mm']) for q in work),
 'limits':'Chief calibration only; all-channel core/pupil/PSF and all reachable orders still required.'}
O.mkdir(parents=True,exist_ok=True)
with (O/'native_chief_detector_coordinates.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(O/'seed_analysis.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))
