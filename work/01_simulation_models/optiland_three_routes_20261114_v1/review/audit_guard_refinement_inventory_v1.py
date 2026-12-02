from pathlib import Path
import json,hashlib,time,csv
import numpy as np
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';E=T/'mother/executor';O=T/'review';manifest=json.loads((E/'checkpoints/edge_guard_manifest_v1.json').read_text(encoding='utf8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();scene=E/'raw'/manifest['scene_raw_file'];assert sha(scene)==manifest['scene_sha256'];cfg=json.loads((T/'dispatch/baseline_snapshot/optiland_entrance75_model_v1.json').read_text(encoding='utf8'))['entrance']
with np.load(scene,allow_pickle=False) as z:
 B=np.array(cfg['parent_axes_design_columns']).T;v=np.array(cfg['vertex_design_mm']);q=(z['mirror_hit_design_mm']-v)@B;rad=np.linalg.norm(q[:,:2]-[25,0],axis=1);core=np.linalg.norm(z['core_uv_mm'],axis=1);native=z['native_OAP_accept'];k=z['source_direction_design'];ex=np.array(cfg['source_ex_design']);ey=np.array(cfg['source_ey_design']);NA=np.sqrt((k@ex)**2+(k@ey)**2)
 scene_info={'count':len(core),'core_ring_max_error_mm':float(np.max(abs(core-.1))),'mirror_target_ring_max_error_mm':float(np.max(abs(np.linalg.norm(z['mirror_xy_projected_mm']-[25,0],axis=1)-12.5))),'native_actual_hit_radius_error_minmax_mm':[float(np.min(rad-12.5)),float(np.max(rad-12.5))],'native_mirror_rejected_count':int((~native).sum()),'rejected_inside_geometrical_radius_with_1e_8mm_tolerance':int(np.sum((~native)&(rad<=12.5+1e-8))),'max_source_NA':float(NA.max()),'all_statistical_weights_zero':bool(np.all(z['zero_weight_guard_statistical_weight']==0))};assert scene_info['all_statistical_weights_zero']
checks=[];t0=time.time()
for row in manifest['condition_raw']:
 p=E/'raw'/row['raw_file'];assert sha(p)==row['sha256']
 with np.load(p,allow_pickle=False) as z:
  assert str(z['task_id'])=='TASK_OPTILAND_THREE_ROUTES_20261114_01';assert z['guard_statistical_weight'].shape==(7680,) and np.all(z['guard_statistical_weight']==0);assert z['alive_by_surface'].shape==(7680,6);assert np.array_equal(z['trace_indicator_weight']>0,z['alive_by_surface'][:,0]);checks.append((int(z['order']),int(z['wavelength_index'])))
assert len(checks)==264 and len(set(checks))==264
ref=json.loads((E/'results_refinement_v1.json').read_text(encoding='utf8'));levels={k:{'ray_count':v['scene']['ray_count'],'runs':len(v['runs'])} for k,v in ref['levels'].items()}
report={'task_id':manifest['task_id'],'guard_scene':scene_info,'condition_hash_and_zero_statistical_weight_checks':'pass','native_guard_conditions':264,'guard_histories':264*7680,'refinement_levels_present':levels,'scope':'Guard hash/identity/zero-power bookkeeping and source/boundary geometry only. Statistical zero weights are distinct from native alive indicator; not physical efficiency or resolution validation.','edge_caution':'Exact rim aperture classification may be floating-point sensitive; if reject_count is nonzero despite geometric hit within radius tolerance and NA<.22, inspect just-inside guard before claiming complete boundary support.','seconds':time.time()-t0}
(O/'guard_refinement_inventory_audit_v1.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report),flush=True)
