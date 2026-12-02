"""C1b frozen1445 CCD/pupil/body postprocessing. NO native solve.
Run only in correct task cwd. Uses explicit shared audited kernels; parent independently reviews output.
"""
from pathlib import Path
import json,hashlib,importlib.util,numpy as np,os,time
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):
 tmp=p.with_name(p.name+'.partial');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 for attempt in range(80):
  try:os.replace(tmp,p);return
  except PermissionError:
   if attempt==79:raise
   time.sleep(min(.05+.01*attempt,.25))
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
cfg=read(T/'dispatch/stage_C1B_post_only_v2.json');indexpath=T/cfg['source_index'];assert sha(indexpath)==cfg['source_index_sha256'];assert sha(T/cfg['native_review'])==cfg['native_review_sha256'];assert read(T/cfg['native_review'])['passed']
for p,h in cfg['frozen_inputs'].items():assert sha(T/p)==h,p
legacy=read(T/'dispatch/validated_native350_catalog_v1.json')['cases'];legacy_by_mapped={r['mapped_sha256']:r for r in legacy};assert read(T/'review/C1a_uv121_camera17_scalar_audit_v1.json')['passed']
rows=read(indexpath)['cases'];assert len(rows)==1445;OUT=T/cfg['output'];RAW=OUT/'raw';RES=OUT/'results'
for p in [OUT,RAW,RES]:p.mkdir(parents=True,exist_ok=True)
W=load('world_plane',T/'review/B4c_independent_world_plane_v1.py');P=load('pupil',T/'review/frozen_pupil_point_stats_v1.py');E=load('envelope',T/'review/frozen_spectral_envelope_kernel_v3.py');B=load('bodies',T/'review/B3_global_body_controls_v1.py');G=read(T/'dispatch/stage_B4A_nominal_camera_v1.json');FROZEN=read(T/'executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json');POSE=read(T/'executor/b4c/results/B4c_final_pose_v3.json');frames={}
for arm in ('blue','red'):
 a=next(a for a in G['arms'] if a['name']==arm);f=FROZEN['fixed_per_arm_camera_frames'][arm];p=POSE[arm+'_pose'];frames[arm]=W.plane_basis(a['x_axis_global'],a['y_axis_global'],a['nominal_axis_global'],p['delta_mm'],p['dz_dx'],p['dz_dy'],275.,a['lens_center_mm'],f['roll_deg'],f['translation_uv_mm'])
functions=[('primary',lambda x,y:B.B.shell_hit(x,y,np.zeros(3),np.eye(3),B.f,[B.off,0],300,30)),('echelle',lambda x,y:B.B.slab_hit(x,y,B.G,B.GB,250,100,30)),('fold',lambda x,y:B.B.slab_hit(x,y,B.C,B.FB,180,10,30)),('relay',lambda x,y:B.B.shell_hit(x,y,B.RV,B.RB,B.f,[B.off,0],300,30))]+[(name+'_glass',lambda x,y,eq=g['eq']:B.poly_hit(x,y,eq)) for name,g in B.GL.items()]
path=RES/'C1b_post_case_index_v1.json';done=read(path)['cases'] if path.exists() else [];byid={r['target_case_id']:r for r in done}
for row in rows:
 tid=row['target_case_id'];arm=row['arm'];native=ROOT/row['native_B3_raw'];assert sha(native)==row['native_B3_sha256'];a=next(a for a in G['arms'] if a['name']==arm);f=FROZEN['fixed_per_arm_camera_frames'][arm];fr=frames[arm]
 if tid in byid:
  q=byid[tid];assert q['native_B3_sha256']==row['native_B3_sha256'] and sha(ROOT/q['mapped_raw'])==q['mapped_sha256'];continue
 with np.load(native) as d:
  ids={k:d[k].copy() for k in ['ray_id','source_row_id','fiber_id','core_id','angle_id','source_weight','is_geometry_control','accepted_branch','source_lambda_nm','echelle_order']};p=d['positions'][:,-1];di=d['directions'][:,-1];active=d['valid'][:,-1].astype(bool);nv=d['valid'].copy();native_reason=d['loss_reason'].copy();m=W.map_native(p,di,active,a,275.,f['lens_radius_mm'],fr,f['pixels'],.015)
 blocked=np.zeros(len(active),bool);body=[];axis=np.asarray(a['nominal_axis_global']);front=active&np.isfinite(m['lens_t_mm'])&(m['lens_t_mm']>0)&((di@axis)>1e-12)
 for j,(aa,bb,mask) in enumerate([(p,m['lens_hit'],front),(m['lens_hit'],m['hit'],m['valid'])]):
  ix=np.flatnonzero(mask)
  for name,fn in functions:
   hit=fn(aa[mask],bb[mask])
   if hit.any():blocked[ix[hit]]=True;body.append(dict(segment=j,body=name,count=int(hit.sum())))
 inside=m['inside']&~blocked;postvalid=m['lens_valid']&np.isfinite(m['post']).all(1)&((m['post']@axis)>0);reason=np.full(len(active),'detected',dtype='U40');reason[~ids['accepted_branch'].astype(bool)]='entrance_rejected';reason[ids['accepted_branch'].astype(bool)&~active]='native_invalid';reason[active&~front]='camera_nonforward';reason[front&~m['lens_valid']]='camera_aperture';reason[m['lens_valid']&~m['valid']]='CCD_plane_nonforward';reason[m['valid']&~m['inside']]='outside_CCD';reason[blocked]='declared_body_blocked';out=(ROOT/row['mapped_raw']) if row['status']=='reuse_validated' else RAW/f"C1b_post_{tid}_v1.npz"
 if row['status']=='reuse_validated':assert out.exists() and sha(out)==row['mapped_sha256']
 if not out.exists():
  np.savez_compressed(out,**ids,input_valid_by_surface=nv,native_valid=active,native_loss_reason=native_reason,native_raw_path=np.array(row['native_B3_raw']),native_raw_sha256=np.array(row['native_B3_sha256']),camera_lens_hit_global_mm=m['lens_hit'],camera_lens_t_mm=m['lens_t_mm'],camera_lens_radial_mm=m['lens_radial_mm'],camera_lens_forward=front,camera_lens_valid=m['lens_valid'],camera_original_focal_point_global_mm=m['qf'],camera_post_direction=m['post'],camera_post_valid=postvalid,camera_plane_hit_global_mm=m['hit'],camera_plane_uv_mm=m['uv'],camera_plane_normal_global=fr['normal'],camera_pixel_u_axis_global=fr['u'],camera_pixel_v_axis_global=fr['v'],camera_ccd_center_global_mm=fr['center'],camera_plane_residual_mm=(m['hit']-fr['center'])@fr['normal'],camera_plane_geom_valid=m['valid'],camera_geometrical_ccd_inside=m['inside'],declared_body_blocked=blocked,camera_ccd_inside=inside,camera_loss_reason=reason)
 else:
  with np.load(out) as z:
   if 'native_raw_sha256' in z:assert str(z['native_raw_sha256'])==row['native_B3_sha256']
   else:
    assert row['status']=='reuse_validated';prior=legacy_by_mapped[row['mapped_sha256']];assert prior['native_B3_sha256']==row['native_B3_sha256'] and sha(out)==prior['mapped_sha256']
   assert np.array_equal(z['ray_id'],ids['ray_id']) and np.max(np.abs(z['camera_plane_uv_mm'][active]-m['uv'][active]))<1e-8 and np.array_equal(z['camera_ccd_inside'],inside)
 pupil=P.stats(native,arm);fid=ids['fiber_id'];w=ids['source_weight'];ctrl=ids['is_geometry_control'].astype(bool);accounts=[]
 for fi in range(1,6):
  pick=fid==fi;accounts.append(dict(fiber=fi,source_weight=float(w[pick].sum()),native_weight=float(w[pick&active].sum()),lens_weight=float(w[pick&m['lens_valid']].sum()),CCD_weight=float(w[pick&inside].sum()),source_controls=int((pick&ctrl).sum()),native_controls=int((pick&ctrl&active).sum()),CCD_controls=int((pick&ctrl&inside).sum())))
 passed=bool(np.array_equal(inside,active) and pupil['pass_F2'] and not body);r={**row,'mapped_raw':str(out.relative_to(ROOT)).replace('\\','/'),'mapped_sha256':sha(out),'accounts':accounts,'pupil':pupil,'body_findings':body,'camera_finite_sample_passed':passed,'CCD_min_uv_mm':m['uv'][active].min(0).tolist(),'CCD_max_uv_mm':m['uv'][active].max(0).tolist()};byid[tid]=r;write(path,dict(task_id=cfg['task_id'],source_index_sha256=cfg['source_index_sha256'],cases=list(byid.values()),stage='C1b 17-node native CCD postprocessing'))
 if len(byid)%25==0:print(json.dumps(dict(mapped=len(byid),of=1445,last=tid,F_min=pupil['working_F_min'],passed=passed)),flush=True)
assert len(byid)==1445
allrows=list(byid.values());summary=dict(task_id=cfg['task_id'],cases=1445,unique_echelle_orders=len({r['order'] for r in rows}),native_geometry_CCD_pupil_passed=all(r['camera_finite_sample_passed'] for r in allrows),bad_camera_cases=[r['target_case_id'] for r in allrows if not r['camera_finite_sample_passed']],new_mapped=sum(r['status']=='new_native' for r in allrows),reused_mapped=sum(r['status']=='reuse_validated' for r in allrows),frames={k:{n:v.tolist() for n,v in fr.items()} for k,fr in frames.items()},scope='C1b1445 fixed17-node camera geometry only. Full envelopes and source/angle convergence/linewidth are separate. No new native solve.');write(RES/'C1b_post_summary_v1.json',summary)
files=[Path(__file__),T/'dispatch/stage_C1B_post_only_v2.json',path,RES/'C1b_post_summary_v1.json']+[ROOT/r['mapped_raw'] for r in allrows];write(RES/'C1b_post_manifest_v2.json',dict(task_id=cfg['task_id'],files=[dict(path=str(p.relative_to(T)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in files]));print(json.dumps(summary,ensure_ascii=False),flush=True)
