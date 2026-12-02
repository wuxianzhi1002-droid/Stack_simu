from pathlib import Path
import sys,json,hashlib,itertools,numpy as np
R=Path(__file__).resolve().parent;E=R.parent/'executor';sys.path.insert(0,str(R));import check_full_core_camera_local as c
cfgpath=E/'actual_config_oap_tilt_m1_v2.json';cfg=json.loads(cfgpath.read_text());cam=cfg['camera'];D=cfg['detector']
for k in ['axis','ex','ey','vertex_design_mm','patch_center_design_mm']:cam[k]=np.array(cam[k])
faces=[(np.array(q['normal_design']),np.array(q['center_design_mm']),q['entry_to_caf2']) for q in cfg['prism_faces']]
P,Dp,mat,mapping,iv=c.s.up.load_inputs();F=c.s.up.build_frames(mapping,Dp)
def check(pos,dire,alive):
 loc=(pos[:,4]-cam['vertex_design_mm'])@np.column_stack([cam['ex'],cam['ey'],cam['axis']]);nl=np.column_stack([-loc[:,0]/cam['radius_mm'],-loc[:,1]/cam['radius_mm'],np.ones(len(loc))]);normal=nl@np.column_stack([cam['ex'],cam['ey'],cam['axis']]).T;normal/=np.linalg.norm(normal,axis=1,keepdims=True);di=dire[:,3];pred=di-2*np.sum(di*normal,axis=1)[:,None]*normal;valid=alive[:,3]&alive[:,4];blocked,events=c.unexpected(pos,dire,alive,F,faces,D);u,v,ix,iy,inside=c.s.cm.pixel_indices(pos[:,-1],D,F)
 return dict(mirror_reflection_max_residual=float(np.linalg.norm(pred[valid]-dire[valid,4],axis=1).max()),mirror_sag_max_residual_mm=float(abs(loc[valid,2]-(loc[valid,0]**2+loc[valid,1]**2)/(2*cam['radius_mm'])).max()),inside_all_positions=int(inside.sum()),alive_at_OAP=int(alive[:,4].sum()),alive_at_CCD=int(alive[:,-1].sum()),alive_inside_unblocked=int((alive[:,-1]&inside&~blocked).sum()),unexpected_plane_events=events),np.column_stack([ix,iy]),np.column_stack([u,v])
rows=[]
# Full-band point data: native upstream trace, exact analytical replacement of only CCD intersection.
pth=E/'raw/oap_tilt_-1deg_fullband_native_ccd_v2.npz';z=np.load(pth);pos=z['position_design_mm'].copy();dire=z['direction_design'];alive=z['alive_by_surface'].copy();p=pos[:,-2];d=dire[:,-2];n=np.array(D['normal_design']);t=((np.array(D['center_design_mm'])-p)@n)/(d@n);pos[:,-1]=p+t[:,None]*d;alive[:,-1]=alive[:,-2]
a,pix,uv=check(pos,dire,alive);rows.append(dict(raw=str(pth.relative_to(R.parent)),sha256=hashlib.sha256(pth.read_bytes()).hexdigest(),scope='saved native upstream states plus newly centered CCD plane analytically; not new native CCD tracing',rays=len(pos),**a))
point_groups=[]
for m in np.unique(z['order']):
 for li in np.unique(z['lambda_index']):
  for fi in range(1,6):
   q=(z['order']==m)&(z['lambda_index']==li)&(z['fiber_id']==fi);assert q.sum()==96;point_groups.append(bool(alive[q,4].all()))
pointstats=dict(groups=len(point_groups),incomplete_groups=int(len(point_groups)-sum(point_groups)),OAP_lost_rays=int((~alive[:,4]).sum()))
# Executor 3 actual native CCD full-core files and root 5 denser full-core files.
for pth in sorted((E/'raw').glob('oap_tilt_m1_fullcore_m*_v2.npz')):
 z=np.load(pth);a,pix,uv=check(z['position_design_mm'],z['direction_design'],z['alive_by_surface']);assert np.array_equal(pix,z['pixel_index']);assert np.max(abs(uv-z['ccd_uv_mm']))<1e-10;rows.append(dict(raw=str(pth.relative_to(R.parent)),sha256=hashlib.sha256(pth.read_bytes()).hexdigest(),scope='executor actual native centered CCD, 96core x48pupil x5fibers',rays=len(pix),**a))
report=json.loads((R/'tilted_camera_full_core_independent_v1.json').read_text());guard=[]
for q in report['reports'][0]['rows']:
 pth=R/q['raw'];assert hashlib.sha256(pth.read_bytes()).hexdigest()==q['sha256'];z=np.load(pth);a,pix,uv=check(z['native_position_design_mm'],z['native_direction_design'],z['native_alive']);assert np.array_equal(pix[:,0],z['ccd_ix']) and np.array_equal(pix[:,1],z['ccd_iy']);guard.append(dict(raw=pth.name,positive_weight_detected_fraction=q['conditional_detected_fraction'],guard_lost_count=int(((z['conditional_weight']==0)&~z['native_alive'][:,-1]).sum())));rows.append(dict(raw=str(pth.relative_to(R.parent)),sha256=q['sha256'],scope='root native centered CCD, 96core+16rim x96pupil+16rim x5fibers',rays=len(pix),**a))
# Independent native rebuild of executor exact old-collision replay, using root builder.
ref=json.loads((E/'checkpoints/oap_tilt_m1_exact_collision_witness_replay_v1.json').read_text());fresh=[]
for q in ref['witnesses']:
 model=c.s.build(q['order'],P,F,mat,faces,cam);c.append_CCD(model,F,D);r=c.s.cm.make_rays(F,D,P,q['lambda_nm'],np.array([q['pupil_xy_mm']]),np.array([q['source_field_duv_mm']]));pp=[];dd=[];aa=[]
 for surf in model.surfaces:
  surf.trace(r);p,d=c.s.cm.positions_dirs(r);pp.append((F['H']@p.T).T);dd.append((F['H']@d.T).T);aa.append(np.asarray(r.i)>0)
 a,pix,uv=check(np.stack(pp,1),np.stack(dd,1),np.stack(aa,1));assert pix[0].tolist()==q['pixel'];fresh.append(dict(order=q['order'],fiber_id=q['fiber_id'],pixel=pix[0].tolist(),ccd_uv_mm=uv[0].tolist(),executor_uv_max_abs_error_mm=float(np.max(abs(uv[0]-q['ccd_uv_mm']))),**a))
NA_image=np.sin(np.arctan(12.5/300));accepted_source_NA=.1*NA_image
out=dict(task_id=cfg['task_id'],status='PASS_SCOPED_GEOMETRY_AND_METADATA_AUDIT_NOT_FULLBAND_SEPARATION',actual_config_sha256=hashlib.sha256(cfgpath.read_bytes()).hexdigest(),actual_CCD_dimensions_mm=(np.array(D['pixels'])*D['pixel_um']/1000).tolist(),metadata_warning='v2 physical_extent_u_v_mm is pre-rounding requested extent, not actual pixel_count x pitch',point_stats=pointstats,rows=rows,independent_full_core_cases=guard,collision_group_pairs_in_five_sampled_monochromatic_conditions=report['reports'][0]['sampled_full_core_collision_group_pairs'],fresh_native_witness_count=len(fresh),fresh_native_witnesses=fresh,source_acceptance=dict(input_NA=.22,M=.1,image_NA_paraxial_cone=NA_image,accepted_source_NA_paraxial_invariant=accepted_source_NA,estimated_fraction_for_uniform_radiance_cone=(accepted_source_NA/.22)**2,scope='ideal relay etendue approximation; entrance relay and collimator have no physical prescription; weights in raw files conditional on accepted pupil, not full NA.22 power'))
(R/'selected_tilted_camera_independent_audit_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
