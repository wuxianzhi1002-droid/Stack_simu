import json,sys,importlib.util,csv
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';p=R/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py';sp=importlib.util.spec_from_file_location('mm',p);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m);g=m.read(R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json');gg=json.loads((O/'geometry_alignment.json').read_text())['cases'];samp={name:tuple(np.array(v[k]) for k in ['outer_vertex_mm','mouth_vertex_mm','rear_vertex_mm','outer_normal','mouth_normal','rear_normal','basis']) for name,v in gg.items()};tmp=list(samp['parallel_unaligned_control']);tmp[0]=samp['wedge'][0].copy();samp['parallel_unaligned_control']=tuple(tmp);relay=m.Relay(m.read(m.G_PATH),m.read(m.F_PATH),m.read(m.M_PATH));rows=[]
for w in [200,204,206,207,209,224,400,600]:
 rel=relay.optic(w,g['new_primary_radius_mm'],g['new_fold_to_fiber_mm'],g['new_corrector_slopes']);base=m.arm('prompt',w,sample=samp['wedge']);ref=m.arm('reference',w)
 for roi,field in enumerate(g['object_roi_uv_mm']):
  start,vec=m.launch_at(base,samp['wedge'],field,[0.,0.],w);a=m.trace(ref,start,vec,w);aa,refxy,_,rb=relay.continue_trace(rel,a,w)
  for name in samp:
   b=m.trace(m.arm('prompt',w,sample=samp[name]),start,vec,w);bb,xy,clear,blocked=relay.continue_trace(rel,b,w);dd=np.array(bb[-1]['direction'])@relay.basis;dr=np.array(aa[-1]['direction'])@relay.basis;distance=np.linalg.norm(xy-np.array(g['fiber_centers_mm'][roi]));rows.append(dict(wavelength_nm=w,roi=roi,core=[0,1,2,4,3][roi],case=name,xy_x_mm=xy[0],xy_y_mm=xy[1],reference_x_mm=refxy[0],reference_y_mm=refxy[1],shear_um=1000*np.linalg.norm(xy-refxy),angular_mismatch_mrad=1000*np.linalg.norm(dd[:2]-dr[:2]),offset_from_core_um=1000*distance,chief_inside_core=distance<=.1,valid=not blocked and not rb and all(t['native_alive'] for t in b+bb)))
 print('geometry',w,flush=True)
with (O/'five_roi_ray_geometry_outerpivot.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
