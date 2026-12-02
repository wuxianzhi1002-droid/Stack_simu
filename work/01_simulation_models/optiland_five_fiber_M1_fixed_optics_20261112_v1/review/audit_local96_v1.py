from pathlib import Path
import numpy as np,json,sys,hashlib
ROOT=Path.cwd();R=Path(__file__).resolve().parent;P=R.parent;E=P/'executor';B=json.loads((P/'dispatch/baseline_M1_fixed_v1.json').read_text());C=B['camera'];D=B['detector'];sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
pp,dp,mat,mapping,ints=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,dp);H=F['H'];Q=np.column_stack([C['ex'],C['ey'],C['axis']]);panels=[]
for f in B['spectral_system']['prism_pose']:
 fu,fv,*_=cm.upstream.face_frame(np.array(f['normal_design']),F['main'],H);panels.append((np.array(f['center_design_mm']),fu,fv))
def local(pos,k):
 if k==1:return ((pos@H)@F['R'])[...,:2]
 if k in [2,3]:c,u,v=panels[k-2];return np.stack([(pos-c)@u,(pos-c)@v],-1)
 if k==4:return ((pos-C['vertex_design_mm'])@Q)[...,:2]-[C['offset_mm'],0]
 dd=pos-D['center_design_mm'];return np.stack([dd@np.array(D['main_axis_design']),dd@np.array(D['cross_axis_design'])],-1)
names=['grating','prism_entry','prism_exit','oap','ccd'];rows=[]
co=np.array([(.1*np.sqrt((i+.5)/3)*np.cos(2*np.pi*j/32),.1*np.sqrt((i+.5)/3)*np.sin(2*np.pi*j/32)) for i in range(3) for j in range(32)]);fields=np.vstack([co+[x,0] for x in [-1.6,-.8,0,.8,1.6]]);angle=np.deg2rad(-15);u=fields[:,0]*np.cos(angle)-fields[:,1]*np.sin(angle);v=fields[:,0]*np.sin(angle)+fields[:,1]*np.cos(angle);si=np.array(F['si']);ai=np.array([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]);ci=np.cross(si,ai);ci/=np.linalg.norm(ci);sd=si+u[:,None]/300*ai+v[:,None]/300*ci;sd/=np.linalg.norm(sd,axis=1,keepdims=True);expected=np.repeat(sd,96,axis=0)
for p in sorted((E/'raw').glob('M1_local96_*_v1.npz')):
 z=np.load(p);q=json.loads(str(z['condition_json']));mode='virtual' if '_virtual_' in p.name else 'formal';wt=z['interior_population_weight'];fid=z['interior_fiber_id'];assert len(fid)==46080;assert np.max(abs(wt-1/9216))<1e-15;assert all(abs(wt[fid==f].sum()-1)<1e-12 for f in range(1,6));assert np.max(abs(z['interior_source_direction_design']-expected))<2e-12;assert np.count_nonzero(z['joint_boundary_power_weight'])==0
 for pop in ['interior','joint_boundary']:
  pos=z[pop+'_position_design_mm'];I=z[pop+'_trace_intensity'];ff=z[pop+'_fiber_id'];assert pos.shape==(46080,6,3) and I.shape==(46080,6);assert np.max(np.diff(I,axis=1))<1e-14;assert np.min(I)>=0;dims={}
  for k,name in enumerate(names,1):
   xy=local(pos[:,k],k);valid=(I[:,k-1]>0)&np.isfinite(xy).all(1);x=xy[valid];lo=x.min(0);hi=x.max(0);req=2*np.maximum(abs(lo),abs(hi));diam=2*np.linalg.norm(x,axis=1).max() if name=='oap' else None;dims[name]=dict(lo_mm=lo.tolist(),hi_mm=hi.tolist(),span_mm=(hi-lo).tolist(),fixed_center_required_rect_mm=req.tolist(),fixed_offset_OAP_diameter_mm=float(diam) if diam is not None else None)
  fractions=[float((I[:,-1]*wt)[ff==f].sum()) for f in range(1,6)] if pop=='interior' else []
  rows.append(dict(case=q['tag'],order=q['order'],lambda_nm=q['actual_lambda_nm'],mode=mode,population=pop,raw_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),positive_trace_counts=(I>0).sum(0).tolist(),sequential_CCD_fraction_if_positive_population=fractions,footprints=dims))
 z.close()
assert len(rows)==20
base=json.loads((R/'native_virtual_independent_audit_v1.json').read_text())['footprints'];marg=json.loads((R/'baseline_and_marginal_boundary_audit_v3.json').read_text())['footprints']['M1_formal_boundary_arriving'];union={}
for name in names:
 lo=np.minimum(base[name]['lo'],marg[name]['lo']);hi=np.maximum(base[name]['hi'],marg[name]['hi']);rad=max(base[name]['radius'],marg[name]['rmax']) if name=='oap' else None
 for row in rows:
  if row['mode']!='virtual':continue
  f=row['footprints'][name]
  if name!='oap':lo=np.minimum(lo,f['lo_mm']);hi=np.maximum(hi,f['hi_mm'])
  else:rad=max(rad,f['fixed_offset_OAP_diameter_mm']/2)
 union[name]=dict(fixed_center_required_rect_mm=(2*np.maximum(abs(lo),abs(hi))).tolist() if name!='oap' else None,span_mm=(hi-lo).tolist() if name!='oap' else None,fixed_offset_OAP_diameter_mm=float(2*rad) if name=='oap' else None)
res=dict(task_id=B['task_id'],scope='Cached independent five-case 96x96 interior/joint-edge audit. Grids nonnested. Boundary zero power. Union is sampled zero-margin geometric lower bound, not continuous support convergence or manufacturing dimensions.',local_native_histories_in_saved_files=10*2*46080,union_sampled_requirements=union,rows=rows);(R/'local96_independent_audit_v1.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in res.items() if k!='rows'},indent=2))
