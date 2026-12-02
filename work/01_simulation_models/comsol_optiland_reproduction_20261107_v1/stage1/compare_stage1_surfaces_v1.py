from pathlib import Path
import numpy as np,json,csv,hashlib
p=Path(__file__).resolve().parent;f=json.loads((p.parent/'frozen_prescription.json').read_text());cam=f['camera']['native_geometry'];vertex=np.array(cam['vertex_design_mm']);ex=np.array(cam['ex']);ey=np.array(cam['ey']);axis=np.array(cam['axis']);focus=cam['f_parent_mm'];source=np.genfromtxt(p/'stage1_source_science_v1.csv',delimiter=',',skip_header=1);lam=[205.123,253.652,400.,546.079,588.2417337702772,588.389,599.271,600.];orders=[128,103,65,48,44,44,44,44];stops={}
for ln in (p/'stage1_surface_stops_v1_stdout.log').read_text(errors='replace').splitlines():
 if ln.startswith('STOP_RAY,'):
  a=np.array(list(map(float,ln.split(',')[1:])));stops.setdefault((int(a[0]),int(a[1])),[]).append(a)
base={}
for ln in (p/'stage1_full_cases_v2_stdout.log').read_text(errors='replace').splitlines():
 if ln.startswith('CASE_RAY,'):
  a=np.array(list(map(float,ln.split(',')[1:])));i=int(a[0]);i=i if i<2 else i+1;base.setdefault(i,[]).append(a[10:13])
for ln in (p/'stage1_full_eval_v2_stdout.log').read_text(errors='replace').splitlines():
 if ln.startswith('RAY,'):
  a=np.array(list(map(float,ln.split(',')[1:])));base.setdefault(2,[]).append(a[2:].reshape(-1,3)[-1])
res=[]
for i in range(8):
 raw=[np.array(stops[(i,j)]) for j in range(4)];assert all(x.shape==(4704,9) for x in raw);hit=[x[:,6:9] for x in raw];freeze=np.logical_and.reduce([np.linalg.norm(x[:,6:9]-x[:,3:6],axis=1)<1e-8 for x in raw]);ccd=np.array(base[i]);positions=np.stack([source[:,1:4],*hit,ccd]);disp=np.diff(positions,axis=0);length=np.linalg.norm(disp,axis=2);directions=disp/length[:,:,None]
 if i==2: refpath=p/'stage1_optiland_400nm_65_native_v1.npz'
 elif i in (4,7):refpath=p/f'stage1_optiland_{lam[i]:.12f}nm_{orders[i]}_surface_native_v1.npz'
 else:refpath=p/f'stage1_optiland_{lam[i]:.9f}nm_{orders[i]}_native_v1.npz'
 z=np.load(refpath);rp=z['positions'];rd=z['directions'];position_errors=np.linalg.norm(positions[1:]-rp[1:],axis=2);direction_errors=np.linalg.norm(directions[1:]-rd[1:-1],axis=2)
 # Surface normal inferred from incident/outgoing rays, compared to analytic parabola normal.
 local=hit[3]-vertex;x=local@ex;y=local@ey;zz=local@axis;sagerr=zz+(x*x+y*y)/(4*focus);radius=np.sqrt((x-35)**2+y*y);analytic=axis+np.outer(x/(2*focus),ex)+np.outer(y/(2*focus),ey);analytic/=np.linalg.norm(analytic,axis=1)[:,None];inferred=directions[3]-directions[4];inferred/=np.linalg.norm(inferred,axis=1)[:,None];normalerr=np.minimum(np.linalg.norm(analytic-inferred,axis=1),np.linalg.norm(analytic+inferred,axis=1));
 item={'lambda_nm':lam[i],'order':orders[i],'rays':4704,'all_four_surface_freezes':int(freeze.sum()),'min_distance_between_successive_events_mm':float(length.min()),'mirror_rmax_mm':float(radius.max()),'mirror_outside_clear_count':int((radius>34+1e-7).sum()),'mirror_max_abs_sag_residual_mm':float(np.max(abs(sagerr))),'mirror_max_inferred_normal_error':float(normalerr.max()),'max_position_error_by_surface_mm':dict(zip(['grating','prism_entry','prism_exit','oap','ccd'],map(float,position_errors.max(axis=1)))),'rms_position_error_by_surface_mm':dict(zip(['grating','prism_entry','prism_exit','oap','ccd'],map(float,np.sqrt(np.mean(position_errors**2,axis=1))))),'max_direction_error_after_surface':dict(zip(['grating','prism_entry','prism_exit','oap'],map(float,direction_errors.max(axis=1)))),'worst_mirror_ray_id':int(position_errors[3].argmax()),'reference_path':str(refpath),'reference_sha256':hashlib.sha256(refpath.read_bytes()).hexdigest()};res.append(item)
 headers=['ray_id','all_stop_freezes','mirror_radius_mm','mirror_sag_residual_mm','mirror_normal_error']
 columns=[np.arange(4704),freeze,radius,sagerr,normalerr]
 for j,name in enumerate(['grating','prism_entry','prism_exit','oap','ccd']):
  for k in range(3):headers.append(name+'_xyz'[0:0]+'_'+['x','y','z'][k]+'_mm');columns.append(positions[j+1,:,k])
  headers.append(name+'_position_error_mm');columns.append(position_errors[j])
  if j<4:
   for k in range(3):headers.append(name+'_out_'+['x','y','z'][k]);columns.append(directions[j+1,:,k])
   headers.append(name+'_direction_error');columns.append(direction_errors[j])
 with (p/f'stage1_surface_case{i}_v1.csv').open('w',encoding='utf8',newline='') as h:
  w=csv.writer(h);w.writerow(headers);w.writerows(np.column_stack(columns))
(p/'stage1_surface_comparison_v1.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
