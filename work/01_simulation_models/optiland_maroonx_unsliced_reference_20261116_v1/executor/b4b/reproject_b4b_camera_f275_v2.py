from pathlib import Path
import json,hashlib,importlib.util
ROOT=Path.cwd(); T=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1'; EX=T/'executor'; B4=EX/'b4b';CFG=json.loads((T/'dispatch/stage_B4B_f275_local_refinement_v1.json').read_text(encoding='utf-8')); CAM0=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8')); MASTER=json.loads((EX/'b3b/checkpoints/B3b_master_checkpoint_v1.json').read_text(encoding='utf-8')); AUD=json.loads((T/'review/B4a_main_world_geometry_audit_v1.json').read_text(encoding='utf-8')); SCREEN=json.loads((T/'review/B4a_independent_camera_screen_v1.json').read_text(encoding='utf-8'))
spec=importlib.util.spec_from_file_location('geom',T/'review/B4a_reference_camera_geometry_v1.py'); geom=importlib.util.module_from_spec(spec);spec.loader.exec_module(geom)
F=float(CFG['camera_f_mm']);pix=float(CFG['pixel_um'])/1000.; results=[]; summary={}
for arm in ('blue','red'):
 specarm=next(a for a in CAM0['arms'] if a['name']==arm); scr=next(x for x in SCREEN['arms'] if x['arm']==arm); frame=geom.camera_frame(specarm,F,scr['fixed_CCD_roll_deg'],scr['fixed_image_translation_to_center_mm']); R=float(CFG['lens_clear_radii_mm'][arm]); pixels=CFG['detector_pixels'][arm]; alluv=[]; weights={str(k):{'upstream':0.,'lens':0.,'ccd':0.} for k in range(1,6)};cases=[]
 for m in MASTER['completed']:
  if m['arm']!=arm or int(m['q'])!=-1: continue
  src=ROOT/Path(m['raw_path'].replace('\\','/')); aud=next(x for x in AUD['cases'] if x['arm']==arm and x['case_id']==m['case_id']); old=ROOT/Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1')/Path(aud['raw'].replace('executor\\','executor/').replace('\\','/')); 
  # Use audited v2 B4a mapping to preserve source records and correct grism exits.
  with __import__('numpy').load(old,allow_pickle=False) as z: data={k:z[k] for k in z.files}
  import numpy as np
  mapped=geom.map_rays(data['input_exit_position'],data['input_exit_direction'],data['input_valid'][:,-1],frame,R,pixels,pix)
  assert len(mapped['lens_valid'])==23445 and len(data['ray_id'])==23445
  for f in range(1,6):
   sel=(data['fiber_id']==f)&~data['is_geometry_control'].astype(bool); w=data['source_weight']
   weights[str(f)]['upstream']+=float(w[sel&data['input_valid'][:,0].astype(bool)].sum())
   weights[str(f)]['lens']+=float(w[sel&mapped['lens_valid']].sum());weights[str(f)]['ccd']+=float(w[sel&mapped['ccd_inside']].sum())
  if mapped['ccd_inside'].any(): alluv.append(mapped['ccd_uv_mm'][mapped['ccd_inside']&~data['is_geometry_control'].astype(bool)])
  out=B4/'raw'/f"B4b_base_{arm}_{m['case_id']}_m{int(m['order']):03d}_f275_v2.npz"
  # copy identities/source/grism stages + preserve original loss; append camera statuses.
  np.savez_compressed(out,**data,camera_f_mm=np.array(F),camera_lens_aperture_radius_mm=np.array(R),camera_lens_t_mm=mapped['lens_t_mm'],camera_lens_hit_global_mm=mapped['lens_hit_global_mm'],camera_lens_radial_mm=mapped['lens_radial_mm'],camera_lens_forward=mapped['lens_forward'],camera_lens_valid=mapped['lens_valid'],camera_ccd_global_mm=mapped['ccd_global_mm'],camera_ccd_uv_mm=mapped['ccd_uv_mm'],camera_post_direction=mapped['ideal_post_lens_direction'],camera_post_valid=mapped['ideal_post_lens_valid'],camera_ccd_inside=mapped['ccd_inside'],camera_loss_reason=mapped['loss_reason'])
  cases.append({'arm':arm,'case_id':m['case_id'],'order':int(m['order']),'lambda_nm':float(m['lambda_nm']),'state':'reuse_B4a_q-1_raw_reprojected_f275','upstream_raw':m['raw_path'],'upstream_sha256':m['raw_sha256'],'b4a_raw':aud['raw'],'b4a_raw_sha256':aud['sha256'],'camera_raw':str(out.relative_to(ROOT)).replace('\\','/'),'camera_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'records':len(data['ray_id']),'lens_forward':int(mapped['lens_forward'].sum()),'lens_valid':int(mapped['lens_valid'].sum()),'ccd_inside':int(mapped['ccd_inside'].sum()),'ccd_science_weight':float(data['source_weight'][mapped['ccd_inside']&~data['is_geometry_control'].astype(bool)].sum()),'control_ccd_count':int((mapped['ccd_inside']&data['is_geometry_control'].astype(bool)).sum())})
 n=len(cases); uv=np.concatenate(alluv);span=(uv.max(0)-uv.min(0)).tolist();summary[arm]={'case_count':n,'lens_radius_mm':R,'sampled_ccd_uv_bbox_mm':[uv.min(0).tolist(),uv.max(0).tolist()],'sampled_ccd_span_mm':span,'active_ccd_mm':[x*pix for x in pixels],'all_fiber_mean_weights':{k:{kk:v[kk]/n for kk in v} for k,v in weights.items()},'cases':cases}
(Path(B4/'results/B4b_base39_camera_f275_v2.json')).write_text(json.dumps({'task_id':CFG['task_id'],'f_mm':F,'arms':summary},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({a:{'cases':v['case_count'],'span_mm':v['sampled_ccd_span_mm'],'active_mm':v['active_ccd_mm'],'fibers':v['all_fiber_mean_weights']} for a,v in summary.items()},ensure_ascii=False),flush=True)
