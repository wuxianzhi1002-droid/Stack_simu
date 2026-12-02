from pathlib import Path
import json,hashlib
import numpy as np
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';E=T/'mother/executor';O=T/'review';old=R/'work/01_simulation_models/optiland_five_fiber_entrance40_200mm_20261112_v1/executor/raw/downstream_order_m044_3wl_v1.npz';p=E/'raw/baseline_m044_wl00_v1.npz';cp=E/'checkpoints/baseline_m044_wl00_v1.json';cfg=json.loads((T/'dispatch/baseline_snapshot/candidate_entrance75_v1.json').read_text())['unchanged_downstream']['detector']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=json.loads(cp.read_text(encoding='utf8'));assert c['sha256']==sha(p)
with np.load(p,allow_pickle=False) as a,np.load(old,allow_pickle=False) as b:
 assert str(a['task_id'])=='TASK_OPTILAND_THREE_ROUTES_20261114_01'
 fid=a['fiber_id'];pop=np.column_stack([fid,a['core_id'],a['mirror_id']]);assert len(np.unique(pop,axis=0))==7680
 weights=a['weight_by_surface'];assert weights.shape==(7680,6);assert np.all(np.isfinite(weights));assert np.all(weights>=0);assert np.max(np.diff(weights,axis=1))<1e-12
 li=int(np.argmin(abs(b['wavelength_nm']-float(a['wavelength_nm']))));assert abs(float(b['wavelength_nm'][li])-float(a['wavelength_nm']))<1e-9
 diffs={}
 for key in ['source_position_design_mm','source_direction_design','mirror_hit_design_mm','mirror_output_direction_design','input_weight_full_source','weight_after_oap']:
  diffs[key]=float(np.nanmax(abs(a[key]-b[key])))
 for key in ['position_design_mm','direction_design','weight_by_surface']:
  aa=a[key];bb=b[key][li];finite=np.isfinite(aa)&np.isfinite(bb);diffs[key]=float(np.max(abs(aa[finite]-bb[finite])))
 d=a['direction_design'];alive=weights>0;direction_unit_error=float(np.nanmax(abs(np.linalg.norm(d,axis=-1)[alive]-1)))
 pos=a['position_design_mm'][:,-1];delta=pos-np.array(cfg['center_design_mm']);axes=np.array([cfg['main_axis_design'],cfg['cross_axis_design']]);axes/=np.linalg.norm(axes,axis=1)[:,None];uv=delta@axes.T;err=float(np.nanmax(abs(uv-a['ccd_uv_mm'])))
 inside=np.isfinite(uv).all(1)&(weights[:,-1]>0)&(uv[:,0]>=-24.192/2)&(uv[:,0]<24.192/2)&(uv[:,1]>=-48.384/2)&(uv[:,1]<48.384/2)
 assert np.array_equal(inside,a['ccd_inside']);assert err<1e-10;assert direction_unit_error<1e-10
 rows=[]
 for f in range(1,6):
  s=fid==f;rows.append({'fiber':f,'population':int(s.sum()),'source_ray_quadrature_fraction':float(a['input_weight_full_source'][s].sum()),'mirror_fraction_full_NA':float(a['weight_after_oap'][s].sum()),'final_CCD_fraction_full_NA':float(weights[s,-1].sum()),'alive_final':int((weights[s,-1]>0).sum())})
 report={'task_id':str(a['task_id']),'scope':'Independent m44 first-wavelength population/weight/CCD checks and previous same-input native comparison only; no full-band acceptance claim.','input_new':p.relative_to(R).as_posix(),'new_sha256':sha(p),'previous_native':old.relative_to(R).as_posix(),'previous_native_sha256':sha(old),'wavelength_nm':float(a['wavelength_nm']),'per_field_max_difference_to_previous_native':diffs,'alive_direction_norm_max_error':direction_unit_error,'CCD_uv_reprojection_max_mm':err,'ray_population_and_nonincrease_checks':'pass','per_fiber':rows}
(O/'initial_native_audit_v1.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,ensure_ascii=False))
