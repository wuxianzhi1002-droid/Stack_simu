from pathlib import Path
import numpy as np,json,csv
p=Path(__file__).resolve().parent;f=json.loads((p.parent/'frozen_prescription.json').read_text());D=f['detector']['geometry'];c=np.array(D['center_design_mm']);n=np.array(D['normal_design']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);data={}
for ln in (p/'stage1_corner_cases_v1_stdout.log').read_text(errors='replace').splitlines():
 if ln.startswith('CORNER_RAY,'):
  a=np.array(list(map(float,ln.split(',')[1:])));data.setdefault(int(a[0]),[]).append(a)
lam=[205.123,253.652,400.,546.079,588.2417337702772,588.389,599.271,600.];ms=[128,103,65,48,44,44,44,44];res=[]
for i in range(8):
 A=np.array(data[i]);assert A.shape==(480,13);xyz=A[:,10:13];pr=A[:,7:10];dp=xyz-c;uv=np.stack((dp@u,dp@v),axis=1);hit=(np.linalg.norm(xyz-pr,axis=1)<1e-8)&(abs(dp@n)<1e-5)&(np.max(abs(uv),axis=1)<13.82401);z=np.load(p/f'stage1_optiland_{lam[i]:.9f}nm_{ms[i]}_corners_v1.npz');ref=np.column_stack((z['u_mm'],z['v_mm']));valid=z['inside']&(z['intensity'][-1]>0);e=np.linalg.norm(uv-ref,axis=1);item={'lambda_nm':lam[i],'order':ms[i],'hits':int(hit.sum()),'ref_valid':int(valid.sum()),'max_error_mm':float(e.max()),'rms_error_mm':float(np.sqrt(np.mean(e**2))),'worst_ray_id':int(e.argmax())};res.append(item)
 with (p/f'stage1_corner_case{i}_comparison_v1.csv').open('w',encoding='utf8',newline='') as h:
  w=csv.writer(h);w.writerow(['ray_id','actual_hit','u_comsol','v_comsol','u_ref','v_ref','ref_valid','error_mm']);w.writerows(np.column_stack((A[:,2],hit,uv,ref,valid,e)))
(p/'stage1_corner_comparison_v1.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
