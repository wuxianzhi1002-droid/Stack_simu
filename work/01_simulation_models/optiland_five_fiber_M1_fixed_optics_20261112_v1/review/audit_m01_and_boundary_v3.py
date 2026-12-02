from pathlib import Path
import json,sys,hashlib,numpy as np
ROOT=Path.cwd();R=Path(__file__).resolve().parent;P=R.parent;E=P/'executor';OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor';b=json.loads((P/'dispatch/baseline_M1_fixed_v1.json').read_text());C=b['camera'];D=b['detector'];sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
pp,dp,mat,mapping,ints=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,dp);H=F['H'];Q=np.column_stack([C['ex'],C['ey'],C['axis']]);pc=np.array(C['vertex_design_mm']);dc=np.array(D['center_design_mm']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);faces=b['spectral_system']['prism_pose'];pr=[]
for f in faces:
 fu,fv,*_=cm.upstream.face_frame(np.array(f['normal_design']),F['main'],H);pr.append((np.array(f['center_design_mm']),fu,fv))
def xy_for(pos,k):
 if k==1:return ((pos@H)@F['R'])[...,:2]
 if k in [2,3]:c,fu,fv=pr[k-2];return np.stack([(pos-c)@fu,(pos-c)@fv],-1)
 if k==4:return ((pos-pc)@Q)[...,:2]-[C['offset_mm'],0]
 return np.stack([(pos-dc)@u,(pos-dc)@v],-1)
names=['grating','prism_entry','prism_exit','oap','ccd'];out={};guardrows=[]
for mode in ['M01_transmitted','M1_formal_boundary_arriving']:
 foot={name:dict(lo=np.full(2,np.inf),hi=np.full(2,-np.inf),rmax=0.,sample_extreme_witness=None) for name in names}
 for m in range(44,132):
  if mode=='M01_transmitted':z=np.load(OLD/'raw'/f'native_kernel_m{m:03d}_v2.npz');pos=z['positions_design_mm'].astype(float);wt=z['weight_by_surface'];wl=z['wavelength_nm'];group=z['fiber_id']
  else:
   path=E/'raw'/f'M1_m{m:03d}_boundary_guard_v1.npz';z=np.load(path);pos=z['position_design_mm'];wt=z['trace_intensity'];wl=z['wavelength_nm'];group=z['fiber_id'];assert pos.shape==(17,2,480,6,3);assert np.count_nonzero(z['power_weight'])==0;guardrows.append(dict(order=m,stored_guard_conditions=17*2*480,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),positive_trace_count_by_surface=(wt>0).sum(axis=(0,1,2)).tolist()))
  for k,name in enumerate(names,1):
   hit=pos[...,k,:];q=xy_for(hit,k);alive=wt[...,k if mode=='M01_transmitted' else k-1]>0;good=alive&np.isfinite(q).all(-1)
   if not good.any():continue
   f=foot[name];f['lo']=np.minimum(f['lo'],q[good].min(0));f['hi']=np.maximum(f['hi'],q[good].max(0))
   if name=='oap':
    rr=np.linalg.norm(q,axis=-1);rr=np.where(good,rr,-np.inf);ii=np.unravel_index(rr.argmax(),rr.shape)
    if float(rr[ii])>f['rmax']:f['rmax']=float(rr[ii]);f['sample_extreme_witness']=dict(order=m,lambda_nm=float(wl[ii[0]]),array_index=list(ii))
  z.close()
 for name,f in foot.items():f['fixed_center_required_mm']=(2*np.maximum(abs(f['lo']),abs(f['hi']))).tolist();f['span_mm']=(f['hi']-f['lo']).tolist();f['lo']=f['lo'].tolist();f['hi']=f['hi'].tolist();f['required_circle_diameter_mm']=2*f['rmax'] if name=='oap' else None
 out[mode]=foot
res=dict(task_id=b['task_id'],scope='M0.1 footprints are actual transmitted sampled rays. M1 boundary coordinates include arriving finite-model rays; upstream-clipped branches do not reach later surfaces. Two marginal guard sets are not joint core-pupil support and not an unvignetted full-size proof. Physical power weights of guards all zero.',footprints=out,stored_boundary_conditions=88*17*2*480,additional_metadata_guard_retraces_from_inspected_script=88*6*480,guard_rows=guardrows);(R/'baseline_and_marginal_boundary_audit_v3.json').write_text(json.dumps(res,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist()),encoding='utf8');print(json.dumps({k:v for k,v in res.items() if k!='guard_rows'},indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist()))
