from pathlib import Path
import numpy as np,json,csv
p=Path(__file__).resolve().parent;f=json.loads((p.parent/'frozen_prescription.json').read_text());D=f['detector']['geometry'];c=np.array(D['center_design_mm']);n=np.array(D['normal_design']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);r=[]
for ln in (p/'stage1_full_eval_v2_stdout.log').read_text(errors='replace').splitlines():
 if ln.startswith('RAY,'):
  a=np.array(list(map(float,ln.split(',')[1:])));r.append((int(a[0]),a[1],a[2:].reshape(-1,3)))
assert len(r)==4704;xyz=np.array([x[2][-1] for x in r]);prev=np.array([x[2][-2] for x in r]);initial=np.array([x[2][0] for x in r]);delta=xyz-c;uv=np.stack((delta@u,delta@v),axis=1);hit=(np.linalg.norm(xyz-prev,axis=1)<1e-8)&(abs(delta@n)<1e-5)&(np.max(abs(uv),axis=1)<13.82401);z=np.load(p/'stage1_optiland_400nm_65_native_v1.npz');ref=np.column_stack((z['u_mm'],z['v_mm']));valid=z['inside']&(z['intensity'][-1]>0);e=np.linalg.norm(uv-ref,axis=1);src=np.genfromtxt(p/'stage1_source_science_v1.csv',delimiter=',',skip_header=1);s0=np.linalg.norm(initial-src[:,1:4],axis=1)
with (p/'stage1_400nm_compare_v2.csv').open('w',newline='',encoding='utf8') as h:
 w=csv.writer(h);w.writerow(['ray_id','hit','comsol_u_mm','comsol_v_mm','reference_u_mm','reference_v_mm','reference_valid','position_error_mm','source_position_error_mm']);w.writerows(np.column_stack((np.arange(len(e)),hit,uv,ref,valid,e,s0)))
out={'lambda_nm':400.,'order':65,'count':len(e),'comsol_actual_hit_count':int(hit.sum()),'reference_valid_count':int(valid.sum()),'max_error_mm':float(e.max()),'rms_error_mm':float(np.sqrt(np.mean(e**2))),'worst_ray_id':int(e.argmax()),'source_position_error_max_mm':float(s0.max()),'reference_source':'stage1_optiland_400nm_65_native_v1.npz'};(p/'stage1_400nm_comparison_v2.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
