from pathlib import Path
import numpy as np,json,csv,hashlib
p=Path(__file__).resolve().parent;root=p.parents[3];f=json.loads((p.parent/'frozen_prescription.json').read_text());science=np.genfromtxt(p.parent/'stage1/stage1_source_science_v1.csv',delimiter=',',skip_header=1);source=f['source'];pts=np.asarray(source['pupil_positions_design_mm']);si=np.array(source['incident_direction_design']);ai=np.array(source['slit_main_direction_ai']);ci=np.array(source['slit_cross_direction_ci']);pw=np.array(source['pupil_weights']);angles=np.deg2rad(-15); rows=[]
for j,h in enumerate([0,-15,-7.5,7.5,15]):
 du=0;dv=h/1000;u=du*np.cos(angles)-dv*np.sin(angles);v=du*np.sin(angles)+dv*np.cos(angles);d=si+u/300*ai+v/300*ci;d/=np.linalg.norm(d)
 for k,pt in enumerate(pts):rows.append([j*96+k,*pt,*d,pw[k],h])
cal=np.array(rows);assert cal.shape==(480,9);both=np.vstack([science[:,1:7],cal[:,1:7]])
with (p/'stage2_source_combined_v1.txt').open('w',encoding='utf8') as w:
 w.write('% x y z mm; dx dy dz unit; science first 4704, calibration next 480\n')
 for r in both:w.write(' '.join(format(x,'.17g') for x in r)+'\n')
with (p/'stage2_calibration_source_v1.csv').open('w',encoding='utf8',newline='') as h:
 w=csv.writer(h);w.writerow(['cal_ray_id','x_mm','y_mm','z_mm','dx','dy','dz','pupil_weight','slit_height_um']);w.writerows(cal)
intervals=f['routing']['intervals'];anchor=root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/native_anchors';result=[]
for x in intervals:
 m=int(x['order']);lo=float(x['lambda_min_nm']);hi=float(x['lambda_max_nm']);base=np.linspace(lo,hi,17);path=anchor/f'order_{m:03d}_anchors.npz';z=np.load(path);other=z['base_wavelength_nm'];delta=float(np.max(np.abs(base-other)));
 if delta>1e-10:raise RuntimeError(f'anchor mismatch {m} {delta}')
 result.append({'order':m,'lo_nm':lo,'hi_nm':hi,'base_wavelength_nm':base.tolist(),'holdout_nm':float(lo+.371*(hi-lo)),'anchor_max_delta_nm':delta,'anchor_path':str(path.relative_to(root)).replace('\\','/'),'anchor_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
result.sort(key=lambda x:x['order']);assert len(result)==88
(p/'stage2_case_plan_v1.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({'orders':len(result),'science_rays_per_case':len(science),'calibration_rays_per_case':len(cal),'combined_rays':len(both),'expected_base_ray_conditions':88*17*4704,'max_anchor_wavelength_difference_nm':max(x['anchor_max_delta_nm'] for x in result),'combined_source_sha256':hashlib.sha256((p/'stage2_source_combined_v1.txt').read_bytes()).hexdigest()},indent=2))
