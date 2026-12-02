"""Independent native -> CCD recomputation using local scalar plane equations.
Does not import the shared producer world-plane or envelope kernels.
"""
from pathlib import Path
import json,numpy as np,hashlib,importlib.util,argparse
from scipy.spatial.distance import pdist
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
B=load('bodies',T/'review/B3_global_body_controls_v1.py');G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));cfg=json.loads((T/'dispatch/stage_B4C_global_CCD_pose_v1.json').read_text(encoding='utf-8'));index=json.loads((T/'executor/c1b_post/results/C1b_post_case_index_v1.json').read_text(encoding='utf-8'));pose=json.loads((T/'executor/b4c/results/B4c_final_pose_v3.json').read_text(encoding='utf-8'));rows=[];frames={};functions=[('primary',lambda x,y:B.B.shell_hit(x,y,np.zeros(3),np.eye(3),B.f,[B.off,0],300,30)),('echelle',lambda x,y:B.B.slab_hit(x,y,B.G,B.GB,250,100,30)),('fold',lambda x,y:B.B.slab_hit(x,y,B.C,B.FB,180,10,30)),('relay',lambda x,y:B.B.shell_hit(x,y,B.RV,B.RB,B.f,[B.off,0],300,30))]+[(name+'_glass',lambda x,y,eq=g['eq']:B.poly_hit(x,y,eq)) for name,g in B.GL.items()]
ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=50);args=ap.parse_args();report=T/'review/C1b_camera_stream_audit_v1.json';previous=json.loads(report.read_text(encoding='utf-8'))['cases'] if report.exists() else [];done={r['case_id']:r for r in previous};rows=list(done.values());newchecked=0
prior={}
for rel in ['review/B4c_camera109_local_scalar_audit_v1.json','review/C1a_camera255_local_scalar_audit_v1.json','review/C1a_uv121_camera17_scalar_audit_v1.json']:
 old=json.loads((T/rel).read_text(encoding='utf-8'));assert old['passed']
 for r in old['cases']:prior[r['sha256']]=r
frozen=json.loads((T/'executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json').read_text(encoding='utf-8'))['fixed_per_arm_camera_frames']
for r in index['cases']:
 tid=r['target_case_id']
 if tid in done:
  assert done[tid]['sha256']==r['mapped_sha256'];continue
 if r['status']=='reuse_validated':
  old=prior[r['mapped_sha256']];assert hashlib.sha256((ROOT/r['mapped_raw']).read_bytes()).hexdigest()==old['sha256']
  rows.append(dict(old,case_id=tid,review_mode='exact inherited prior independent scalar audit'));done[tid]=rows[-1];continue
 if newchecked>=args.limit:continue
 newchecked+=1
 r=dict(r);r['case_id']=r['target_case_id'];r['native_raw']=r['native_B3_raw'];r['native_sha256']=r['native_B3_sha256'];r['lambda_nm']=r.get('actual_lambda_nm',r.get('lambda_nm'))
 arm=r['arm'];a=next(x for x in G['arms'] if x['name']==arm);z=np.array(a['nominal_axis_global']);x=np.array(a['x_axis_global']);y=np.cross(z,x);U=np.column_stack([x,y]);C=np.array(a['lens_center_mm']);F=275.;pr=pose[arm+'_pose'];delta,tx,ty=[pr[k] for k in ('delta_mm','dz_dx','dz_dy')];native=ROOT/r['native_raw'];mapped=ROOT/r['mapped_raw'];tests=dict(native_hash=hashlib.sha256(native.read_bytes()).hexdigest()==r['native_sha256'],mapped_hash=hashlib.sha256(mapped.read_bytes()).hexdigest()==r['mapped_sha256']);res={}
 with np.load(native) as d,np.load(mapped) as q:
  active=d['valid'][:,-1].astype(bool);p=d['positions'][:,-1];di=d['directions'][:,-1];den=di@z;t=((C-p)@z)/den;lens=p+t[:,None]*di;P=(lens-C)@U;V=(di@U)/den[:,None]-P/F;Z=(F+delta+tx*P[:,0]+ty*P[:,1])/(1-tx*V[:,0]-ty*V[:,1]);XY=P+Z[:,None]*V;expected=C+XY@U.T+Z[:,None]*z;post=(V@U.T+z);post/=np.linalg.norm(post,axis=1)[:,None];rad=np.linalg.norm(lens-C,axis=1);lv=active&(t>0)&(den>1e-12)&np.isfinite(lens).all(1)&(rad<=cfg['finite_lens_radii_mm'][arm]+1e-9);pv=lv&np.isfinite(post).all(1)&((post@z)>0);geom=pv&(Z>0)&np.isfinite(expected).all(1)
  normal=q['camera_plane_normal_global'];pu=q['camera_pixel_u_axis_global'];vv=q['camera_pixel_v_axis_global'];center=q['camera_ccd_center_global_mm'];N=z-tx*x-ty*y;N/=np.linalg.norm(N);tests['physical_plane_normal']=np.max(np.abs(N-normal))<1e-12;tests['orthonormal_pixel_basis']=np.max(np.abs(np.column_stack([pu,vv,normal]).T@np.column_stack([pu,vv,normal])-np.eye(3)))<1e-12;tests['center_on_same_plane']=abs(np.dot(center-(C+(F+delta)*z),N))<1e-8;ex=x+tx*z;ex/=np.linalg.norm(ex);ey=np.cross(N,ex);theta=np.deg2rad(frozen[arm]['roll_deg']);eu=np.cos(theta)*ex+np.sin(theta)*ey;ev=-np.sin(theta)*ex+np.cos(theta)*ey;expected_center=C+(F+delta)*z+frozen[arm]['translation_uv_mm'][0]*eu+frozen[arm]['translation_uv_mm'][1]*ev;tests['frozen_expected_basis_center']=bool(np.max(np.abs(center-expected_center))<1e-9 and np.max(np.abs(pu-eu))<1e-12 and np.max(np.abs(vv-ev))<1e-12)
  frame=np.concatenate([center,normal,pu,vv]);tests['same_arm_fixed_CCD']=arm not in frames or np.max(np.abs(frame-frames[arm]))<1e-12;frames[arm]=frame
  uv=(expected-center)@np.column_stack([pu,vv]);inside=geom&(np.abs(uv)<=np.array(cfg['detector_pixels'][arm])*.015/2+1e-9).all(1)
  for name,exp in [('camera_lens_hit_global_mm',lens),('camera_post_direction',post),('camera_plane_hit_global_mm',expected),('camera_plane_uv_mm',uv)]:res[name]=float(np.max(np.abs(q[name][active]-exp[active])))
  tests['coordinates_and_direction']=all(np.isfinite(v) and v<1e-8 for v in res.values());tests['finite_unit_valid_post']=np.isfinite(q['camera_post_direction'][active]).all() and np.max(np.abs(np.linalg.norm(q['camera_post_direction'][active],axis=1)-1))<1e-12;tests['finite_masks']=np.array_equal(q['camera_lens_valid'],lv) and np.array_equal(q['camera_post_valid'],pv) and np.array_equal(q['camera_plane_geom_valid'],geom) and np.array_equal(q['camera_ccd_inside'],inside);tests['no_revival']=not inside[~active].any();tests['all_active_detected']=np.array_equal(inside,active);tests['source_identity']=all(np.array_equal(q[k],d[k]) for k in ['ray_id','fiber_id','core_id','angle_id','source_weight','is_geometry_control','accepted_branch']);tests['records']=len(q['ray_id'])==23445;weights=[float(d['source_weight'][(d['fiber_id']==fi)&inside].sum()) for fi in range(1,6)];tests['full_source_weights']=np.max(np.abs(np.array(weights)-.4))<1e-12
  Ds=[];group_ok=True
  for fi in range(1,6):
   for ct in (False,True):
    base=(d['fiber_id']==fi)&(d['is_geometry_control'].astype(bool)==ct)
    for ci in np.unique(d['core_id'][base]):
     sample=P[base&active&(d['core_id']==ci)];group_ok=group_ok and len(sample)==(49 if ct else 48);Ds.append(float(pdist(sample).max()))
  fmin=275./max(Ds);tests['point_pupil_F2']=group_ok and len(Ds)==325 and fmin>=2 and abs(fmin-r['pupil']['working_F_min'])<1e-10
  findings=[]
  for j,(aa,bb) in enumerate([(p,lens),(lens,expected)]):
   for name,fn in functions:
    h=fn(aa[active],bb[active]);
    if h.any():findings.append(dict(segment=j,body=name,count=int(h.sum())))
  tests['declared_bodies_clear']=not findings;rows.append(dict(arm=arm,case_id=r['case_id'],order=r['order'],lambda_nm=r['lambda_nm'],mapped_raw=r['mapped_raw'],sha256=r['mapped_sha256'],tests={k:bool(v) for k,v in tests.items()},max_residuals=res,weights_per_fiber=weights,CCD_min_uv_mm=uv[active].min(0).tolist(),CCD_max_uv_mm=uv[active].max(0).tolist(),body_findings=findings,working_F_min=fmin,review_mode='new independent local scalar recomputation'))
out=dict(task_id=cfg['task_id'],cases=rows,observed_case_count=len(index['cases']),audited_targets=len(rows),new_maps_checked=sum(r['review_mode']=='new independent local scalar recomputation' for r in rows),inherited_prior=sum(r['review_mode'].startswith('exact inherited') for r in rows),complete=len(rows)==1445,subset_passed=all(all(r['tests'].values()) for r in rows),passed=len(rows)==1445 and all(all(r['tests'].values()) for r in rows),scope='C1b incremental independent local-scalar world/CCD basis/finite masks/source/body/point-pupil checks.339 unchanged maps inherited by exact prior independently checked hash. No diffraction PSF or source/angle convergence qualification.')
report.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ['cases','scope']},ensure_ascii=False));print('bad',[r['case_id'] for r in rows if not all(r['tests'].values())])
