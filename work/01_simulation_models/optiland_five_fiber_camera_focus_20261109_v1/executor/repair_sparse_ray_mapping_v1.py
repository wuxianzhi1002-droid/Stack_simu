from pathlib import Path
import json,hashlib,numpy as np
ROOT=Path.cwd();OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor';RAW=OUT/'raw';sys_path=ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv'
zpath=RAW/'oap_tilt_-1deg_sparse_native_v1.npz';z=np.load(zpath);orders=[44,46,66,90,110,131];from pathlib import Path
import csv
with open(sys_path,encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
intervals={int(r.get('m',r.get('order_m',r.get('order')))):r for r in rows}
# Robustly resolve the order field from source table.
ordkey=next(k for k in rows[0] if k.lower() in ['m','order','order_m']);lokey=next(k for k in rows[0] if k.lower() in ['lo','lambda_lo_nm','lambda_min_nm']);hikey=next(k for k in rows[0] if k.lower() in ['hi','lambda_hi_nm','lambda_max_nm'])
order_ray=[];li_ray=[];wl_ray=[];bundle_ray=[];rayid=[];source=[];core=[];boundary=[]
centers=np.array([-1.6,-.8,0,.8,1.6])*.1
for bi,m in enumerate(orders):
 row=next(r for r in rows if int(r[ordkey])==m);lo=float(row[lokey]);hi=float(row[hikey]);lams=np.linspace(lo,hi,3);lams[-1]=np.nextafter(hi,lo)
 for li,wl in enumerate(lams):
  for fi in range(5):
   for pi in range(96):
    order_ray.append(m);li_ray.append(li);wl_ray.append(float(wl));bundle_ray.append(bi*3+li);rayid.append(fi*96+pi);source.append([centers[fi],0]);core.append(0);boundary.append(False)
assert len(order_ray)==len(z['position_design_mm'])==8640
np.savez_compressed(RAW/'oap_tilt_m1_sparse_ray_map_v1.npz',flat_ray_index=np.arange(len(order_ray),dtype=np.int32),bundle_index=np.asarray(bundle_ray,np.int16),order=np.asarray(order_ray,np.int16),lambda_index=np.asarray(li_ray,np.int8),wavelength_nm=np.asarray(wl_ray,np.float64),ray_id=np.asarray(rayid,np.int32),fiber_id=np.tile(np.repeat(np.arange(1,6),96),len(orders)*3).astype(np.int8),core_unique_index=np.asarray(core,np.int16),source_field_scaled_duv_mm=np.asarray(source,np.float64),pupil_id=np.tile(np.arange(96),len(orders)*3*5).astype(np.int16),boundary_only=np.asarray(boundary,bool))
rep={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','source_raw':str(zpath.relative_to(ROOT)),'source_sha256':hashlib.sha256(zpath.read_bytes()).hexdigest(),'repair_type':'metadata-only flat-ray mapping sidecar; no native retrace','raw_array_ray_count':len(z['position_design_mm']),'raw_order_array_length_malformed':len(z['order']),'correct_ray_mapping_rows':len(order_ray),'unique_ray_keys':len(set(zip(order_ray,wl_ray,rayid))),'orders':orders,'nodes_per_order':3,'wavelength_convention':'lo, midpoint, nextafter(hi,lo)','fibers':5,'pupil_samples_per_fiber':96,'source_magnification':0.1,'fiber_pitch_physical_mm':0.8,'minus15deg_applied_once_in_make_rays':True,'raw_never_modified':True}
(OUT/'checkpoints'/'oap_tilt_m1_sparse_ray_map_repair_v1.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps(rep,indent=2))
