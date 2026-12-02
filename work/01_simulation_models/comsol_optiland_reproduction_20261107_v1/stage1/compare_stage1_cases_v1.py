from pathlib import Path
import numpy as np,json,csv
p=Path(__file__).resolve().parent;f=json.loads((p.parent/'frozen_prescription.json').read_text());D=f['detector']['geometry'];c=np.array(D['center_design_mm']);n=np.array(D['normal_design']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);data={}
for line in (p/'stage1_full_cases_v1_stdout.log').read_text(errors='replace').splitlines():
 if line.startswith('CASE_RAY,'):
  a=np.array(list(map(float,line.split(',')[1:])));data.setdefault(int(a[0]),[]).append(a)
lam=[205.123,253.652,546.079,588.2417337702772,588.389,599.271,600.];ms=[128,103,48,44,44,44,44];anchors=p.parents[1]/'optiland_spectrum_closed_loop_20261106_v1/native_anchors';results=[]
for i in range(7):
 A=np.array(data.get(i,[]));assert A.shape==(4704,13),(i,A.shape)
 P=A[:,10:13];prev=A[:,7:10];dp=P-c;uv=np.stack((dp@u,dp@v),axis=1);dist=dp@n;hit=(np.linalg.norm(P-prev,axis=1)<1e-8)&(abs(dist)<1e-5)&(np.max(abs(uv),axis=1)<=13.82401)
 if i in (3,6):
  path=anchors/f'order_{ms[i]:03d}_anchors.npz';z=np.load(path);ix=int(np.argmin(abs(z['wavelength_nm']-lam[i])));assert abs(z['wavelength_nm'][ix]-lam[i])<1e-10;ref=np.asarray(z['coords_mm'][ix]);valid=z['valid'][ix];source=str(path)
 else:
  path=p/f'stage1_optiland_{lam[i]:.9f}nm_{ms[i]}_native_v1.npz';z=np.load(path);ref=np.column_stack((z['u_mm'],z['v_mm']));valid=z['inside']&(z['intensity'][-1]>0);source=str(path)
 e=np.linalg.norm(uv-ref,axis=1);common=hit&valid;r={'lambda_nm':lam[i],'order':ms[i],'count':len(A),'comsol_actual_hit_count':int(hit.sum()),'reference_valid_count':int(valid.sum()),'max_error_mm':float(e[common].max()) if common.any() else None,'rms_error_mm':float(np.sqrt(np.mean(e[common]**2))) if common.any() else None,'worst_ray_id':int(np.flatnonzero(common)[np.argmax(e[common])]) if common.any() else None,'comparison_is_valid_only_if_all_hit':bool(hit.all() and valid.all()),'reference_source':source};results.append(r)
 with (p/f'stage1_case{i}_compare_v1.csv').open('w',newline='',encoding='utf8') as f0:
  w=csv.writer(f0);w.writerow(['ray_id','source_x_mm','source_y_mm','source_z_mm','comsol_x_mm','comsol_y_mm','comsol_z_mm','comsol_u_mm','comsol_v_mm','ccd_plane_residual_mm','comsol_hit','optiland_u_mm','optiland_v_mm','optiland_valid','error_mm']);w.writerows(np.column_stack((A[:,2],A[:,4:7],P,uv,dist,hit,ref,valid,e)))
print(json.dumps(results,indent=2));(p/'stage1_cases_comparison_v1.json').write_text(json.dumps(results,indent=2),encoding='utf8')
