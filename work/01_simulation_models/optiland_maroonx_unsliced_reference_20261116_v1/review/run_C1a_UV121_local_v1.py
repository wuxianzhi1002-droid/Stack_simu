"""Bounded native refinement: blue m12117 nested nodes,14new+3exactreuse; fixed CCD.
No change to source, physical optics, aperture, camera plane or pixel geometry.
"""
from pathlib import Path
import json,hashlib,importlib.util,sys,numpy as np
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
cfg=read(T/'dispatch/stage_C1A_UV121_refine_v1.json')
for p,h in cfg['frozen_inputs'].items():assert sha(T/p)==h,p
O=T/cfg['output']
for p in [O,O/'raw',O/'results',O/'logs',O/'models',O/'checkpoints']:p.mkdir(parents=True,exist_ok=True)
b2=load('uv121_b2',T/'executor/c1a/run_b2_c1a_v1.py');b3=load('uv121_b3',T/'executor/c1a/run_b3b_c1a_v1.py');N=load('native_audit',T/'review/frozen_native_case_audit_v2.py');P=load('pupil',T/'review/frozen_pupil_point_stats_v1.py');W=load('world',T/'review/B4c_independent_world_plane_v1.py')
b2.OUT=O/'raw';b2.LOG=O/'logs';b2.CHECK=O/'checkpoints';b3.RAW=O/'raw';b3.RES=O/'results';b3.LOG=O/'logs';b3.MODELS=O/'models'
G=read(T/'dispatch/stage_B4A_nominal_camera_v1.json');a=next(a for a in G['arms'] if a['name']=='blue');f=read(T/'executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json')['fixed_per_arm_camera_frames']['blue'];pose=read(T/'executor/b4c/results/B4c_final_pose_v3.json')['blue_pose'];fr=W.plane_basis(a['x_axis_global'],a['y_axis_global'],a['nominal_axis_global'],pose['delta_mm'],pose['dz_dx'],pose['dz_dy'],275.,a['lens_center_mm'],f['roll_deg'],f['translation_uv_mm']);path=O/'results/C1a_uv121_case_index_v1.json';done={r['target_case_id']:r for r in read(path)['cases']} if path.exists() else {}
for x in cfg['targets']:
 tid=x['target_case_id'];lam=x['lambda_nm'];m=x['order']
 if tid in done:
  r=done[tid];assert sha(ROOT/r['native_B3_raw'])==r['native_B3_sha256'] and sha(ROOT/r['mapped_raw'])==r['mapped_sha256'];continue
 if x['status']=='reuse_current_C1a':
  r=dict(x)
  for pk,hk in [('native_B2_raw','native_B2_sha256'),('native_B3_raw','native_B3_sha256'),('mapped_raw','mapped_sha256')]:assert sha(ROOT/r[pk])==r[hk],tid
  done[tid]=r;write(path,dict(task_id=cfg['task_id'],cases=list(done.values())));continue
 p2=O/'raw'/f'B2_{tid}_m{m:03d}_l{lam:.9f}nm_v5.npz';p3=O/'raw'/f'B3b_selected_blue_q-1_{tid}_v1.npz'
 if not p2.exists():s2,p2,j2=b2.run_case(tid,lam,m)
 if not p3.exists():
  b3.locate_input=lambda c,_p=p2:_p;p3,j3,s3=b3.run(dict(case_id=tid,wavelength_nm=lam,order=m),next(a for a in b3.GEOM['arms'] if a['name']=='blue'),-1,'selected')
 aud=N.audit_case(p2,p3,'blue',m,lam);assert aud['passed'],aud['tests'];pup=P.stats(p3,'blue')
 with np.load(p3) as d:
  ids={k:d[k].copy() for k in ['ray_id','source_row_id','fiber_id','core_id','angle_id','source_weight','is_geometry_control','accepted_branch','source_lambda_nm','echelle_order']};di=d['directions'][:,-1];act=d['valid'][:,-1].astype(bool);v=d['valid'].copy();nr=d['loss_reason'].copy();q=W.map_native(d['positions'][:,-1],di,act,a,275.,f['lens_radius_mm'],fr,f['pixels'],.015)
 dest=O/'raw'/f'C1a_uv121_mapped_{tid}_v1.npz';forward=act&(q['lens_t_mm']>0)&((di@np.array(a['nominal_axis_global']))>1e-12)&np.isfinite(q['lens_hit']).all(1);pv=q['lens_valid']&np.isfinite(q['post']).all(1)&((q['post']@np.array(a['nominal_axis_global']))>0)
 if not dest.exists():np.savez_compressed(dest,**ids,input_valid_by_surface=v,native_valid=act,native_loss_reason=nr,camera_lens_hit_global_mm=q['lens_hit'],camera_lens_t_mm=q['lens_t_mm'],camera_lens_radial_mm=q['lens_radial_mm'],camera_lens_forward=forward,camera_lens_valid=q['lens_valid'],camera_original_focal_point_global_mm=q['qf'],camera_post_direction=q['post'],camera_post_valid=pv,camera_plane_hit_global_mm=q['hit'],camera_plane_uv_mm=q['uv'],camera_plane_normal_global=fr['normal'],camera_pixel_u_axis_global=fr['u'],camera_pixel_v_axis_global=fr['v'],camera_ccd_center_global_mm=fr['center'],camera_plane_residual_mm=(q['hit']-fr['center'])@fr['normal'],camera_plane_geom_valid=q['valid'],camera_ccd_inside=q['inside'])
 else:
  with np.load(dest) as z:assert np.array_equal(z['ray_id'],ids['ray_id']) and np.max(np.abs(z['camera_plane_uv_mm'][act]-q['uv'][act]))<1e-8
 weights=[float(ids['source_weight'][(ids['fiber_id']==fi)&q['inside']].sum()) for fi in range(1,6)];passed=pup['pass_F2'] and np.array_equal(q['inside'],act)
 r=dict(x,native_B2_raw=str(Path(p2).relative_to(ROOT)).replace('\\','/'),native_B2_sha256=sha(p2),native_B3_raw=str(Path(p3).relative_to(ROOT)).replace('\\','/'),native_B3_sha256=sha(p3),mapped_raw=str(dest.relative_to(ROOT)).replace('\\','/'),mapped_sha256=sha(dest),native_audit=aud,pupil=pup,camera_finite_sample_passed=bool(passed),CCD_weight_by_fiber=weights,downstream_body_audit='pending independent root scalar camera/body audit; not claimed passed');done[tid]=r;write(path,dict(task_id=cfg['task_id'],cases=list(done.values())));print(json.dumps(dict(done=len(done),of=17,target=tid,F_min=pup['working_F_min'],passed=bool(passed))),flush=True);assert passed,tid
assert len(done)==17
summary=dict(task_id=cfg['task_id'],status='C1a_UV121_FINITE_DATA_READY_FOR_REVIEW',targets=17,new_native=14,reuse_native=3,scope='m121 only, unchanged full source and fixedblue camera. Global mixed spectrum gap and downstream body root review pending. No full17 across83 orders/source-convergence orPSF qualification.');write(O/'results/C1a_uv121_summary_v1.json',summary);print(json.dumps(summary),flush=True)
