from pathlib import Path
import numpy as np,json,hashlib,sys,argparse
ROOT=Path.cwd();R=Path(__file__).resolve().parent;P=R.parent;E=P/'executor';B=json.loads((P/'dispatch/baseline_M1_fixed_v1.json').read_text());OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1';O=json.loads((OLD/'dispatch/frozen_baseline_v1.json').read_text())
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'));import build_camera_model as cm
pp,dp,mat,mapping,intervals=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,dp)
def unit(x):return np.asarray(x)/np.linalg.norm(x,axis=-1,keepdims=True)
D=B['detector'];C=B['camera'];H=np.array(F['H']);Q=np.column_stack([C['ex'],C['ey'],C['axis']]);dc=np.array(D['center_design_mm']);du=unit(D['main_axis_design']);dv=unit(D['cross_axis_design']);dn=unit(D['normal_design']);nx,ny=D['pixels'];pitch=D['pixel_um']/1000;faces=B['spectral_system']['prism_pose'];panels=[(np.array(x['center_design_mm']),np.array(x['normal_design']),cm.upstream.face_frame(np.array(x['normal_design']),F['main'],F['H'])[:2]) for x in faces]
core=np.array([(.1*np.sqrt((i+.5)/4)*np.cos(2*np.pi*j/8),.1*np.sqrt((i+.5)/4)*np.sin(2*np.pi*j/8)) for i in range(4) for j in range(8)]);pupil=np.array([(12.5*np.sqrt((i+.5)/2)*np.cos(2*np.pi*j/24),12.5*np.sqrt((i+.5)/2)*np.sin(2*np.pi*j/24)) for i in range(2) for j in range(24)]);fields=np.vstack([core+[c,0] for c in [-1.6,-.8,0,.8,1.6]]);a=np.deg2rad(-15);u=fields[:,0]*np.cos(a)-fields[:,1]*np.sin(a);v=fields[:,0]*np.sin(a)+fields[:,1]*np.cos(a);si=np.array(F['si']);ai=unit([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]);ci=unit(np.cross(si,ai));expected_dir=np.repeat(unit(si+u[:,None]/300*ai+v[:,None]/300*ci),48,axis=0);expected_pos=np.column_stack([np.tile(pupil,(160,1)),np.full(7680,-20)])@H.T;fid=np.repeat(np.arange(1,6),1536)
def masks(pos,dire,weight):
 early=np.zeros(pos.shape[:2],bool);ret=np.zeros_like(early)
 for k in range(1,5):
  p0=pos[:,:,k-1];v0=dire[:,:,k-1];ts=np.sum((pos[:,:,k]-p0)*v0,-1);den=v0@dn;t=np.divide((dc-p0)@dn,den,out=np.full_like(den,np.inf),where=abs(den)>1e-12);hit=p0+t[:,:,None]*v0;xy=hit-dc;early|=(weight[:,:,k-1]>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(abs(xy@du)<=nx*pitch/2)&(abs(xy@dv)<=ny*pitch/2)
 p0=pos[:,:,-2];v0=dire[:,:,-2];den=v0@dn;tc=np.divide((dc-p0)@dn,den,out=np.full_like(den,np.inf),where=abs(den)>1e-12)
 for pc,pn,(fu,fv) in panels:
  den=v0@pn;t=np.divide((pc-p0)@pn,den,out=np.full_like(den,np.inf),where=abs(den)>1e-12);hit=p0+t[:,:,None]*v0;xy=hit-pc;ret|=(weight[:,:,-2]>0)&(t>1e-8)&(t<tc-1e-8)&(abs(xy@fu)<=25)&(abs(xy@fv)<=20)
 return early,ret
ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['formal','virtual'],required=True);args=ap.parse_args();mode=args.mode
assert B['spectral_system']==O['spectral_system'] and B['camera']==O['camera'] and B['detector']==O['detector']
assert {k:v for k,v in B['source'].items() if k!='isotropic_M'}=={k:v for k,v in O['source'].items() if k!='isotropic_M'}
assert B['source']['isotropic_M']==1 and O['source']['isotropic_M']==.1
rows=[];foot={k:dict(lo=[float('inf')]*2,hi=[float('-inf')]*2,radius=0,witness=None) for k in ['grating','prism_entry','prism_exit','oap','ccd']};bandpower=np.zeros(5);stage_integrals=np.zeros((5,6));worst=[0]*5
for m in range(44,132):
 path=E/'raw'/f'M1_m{m:03d}_{mode}_v1.npz';z=np.load(path);wl=z['wavelength_nm'];pos=z['position'];di=z['direction'];wt=z['weight'];uv=z['ccd_uv'];assert wt.shape==(17,7680,6);assert np.array_equal(z['fiber'],fid);assert np.array_equal(z['core_id'],np.tile(np.repeat(np.arange(32),48),5));assert np.array_equal(z['pupil_id'],np.tile(np.arange(48),160));assert np.max(abs(wt[:,:,0]-1/1536))<1e-14;assert np.min(wt)>-1e-15 and np.max(np.diff(wt,axis=2))<1e-14
 old=np.load(OLD/'executor/raw'/f'native_kernel_m{m:03d}_v2.npz');assert np.array_equal(wl,old['wavelength_nm']);old.close();ser=float(np.max(np.linalg.norm(z['source_direction']-expected_dir,axis=-1)));per=float(np.max(np.linalg.norm(z['source_position']-expected_pos,axis=-1)));assert ser<2e-12 and per<2e-12
 uv2=np.stack([(pos[:,:,-1]-dc)@du,(pos[:,:,-1]-dc)@dv],axis=-1);uver=float(np.max(abs(uv-uv2)));assert uver<1e-10
 local=(pos[:,:,-2]-C['vertex_design_mm'])@Q;mm=wt[:,:,-2]>0;sg=float(np.max(abs(local[:,:,2][mm]-(local[:,:,0][mm]**2+local[:,:,1][mm]**2)/(2*C['radius_mm'])),initial=0));nl=unit(np.stack([-local[:,:,0]/C['radius_mm'],-local[:,:,1]/C['radius_mm'],np.ones_like(local[:,:,0])],axis=-1));nw=nl@Q.T;pred=di[:,:,3]-2*np.sum(di[:,:,3]*nw,axis=-1)[:,:,None]*nw;rr=float(np.max(np.linalg.norm(pred[mm]-di[:,:,4][mm],axis=-1),initial=0));assert sg<2e-8 and rr<2e-10
 early,ret=masks(pos,di,wt);physical=wt[:,:,-1]*(~early)*(~ret);stage=np.stack([np.stack([wt[:,fid==f,k].sum(1) for k in range(6)],axis=1) for f in range(1,6)],axis=1);byfiber=np.stack([physical[:,fid==f].sum(1) for f in range(1,6)],axis=1)
 for f in range(5):stage_integrals[f]+=np.trapz(stage[:,f,:],wl,axis=0);bandpower[f]+=np.trapz(byfiber[:,f],wl);worst[f]=min(worst[f],float(byfiber[:,f].min())-1)
 coords=[(pos[:,:,1]@H)@F['R'],np.stack([(pos[:,:,2]-panels[0][0])@panels[0][2][0],(pos[:,:,2]-panels[0][0])@panels[0][2][1]],axis=-1),np.stack([(pos[:,:,3]-panels[1][0])@panels[1][2][0],(pos[:,:,3]-panels[1][0])@panels[1][2][1]],axis=-1),local,uv]
 for k,key in enumerate(foot,1):
  xy=coords[k-1][...,:2];valid=wt[:,:,k]>0
  if not valid.any():continue
  lo=np.min(xy[valid],axis=0);hi=np.max(xy[valid],axis=0);foot[key]['lo']=np.minimum(foot[key]['lo'],lo).tolist();foot[key]['hi']=np.maximum(foot[key]['hi'],hi).tolist()
  if key=='oap':
   rad=np.hypot(xy[:,:,0]-C['offset_mm'],xy[:,:,1]);q=np.where(valid,rad,-np.inf);li,ri=np.unravel_index(np.argmax(q),q.shape)
   if float(q[li,ri])>foot[key]['radius']:foot[key]['radius']=float(q[li,ri]);foot[key]['witness']=dict(order=m,lambda_nm=float(wl[li]),ray_id=int(ri),fiber=int(fid[ri]))
 rows.append(dict(order=m,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source_direction_max_error=ser,source_position_max_error_mm=per,CCD_uv_max_error_mm=uver,OAP_sag_max_error_mm=sg,OAP_reflection_max_error=rr,alive_count_by_surface=(wt>0).sum(axis=(0,1)).tolist(),early_CCD_raynode_count=int(early.sum()),return_prism_raynode_count=int(ret.sum()),sampled_min_physical_CCD_fraction_per_fiber=byfiber.min(0).tolist(),sequential_CCD_weight_mean=float(wt[:,:,-1].sum(1).mean()/5)))
 z.close()
 if m%20==0:print(json.dumps(dict(progress=m,mode=mode)),flush=True)
for key,x in foot.items():x['span_mm']=(np.array(x['hi'])-x['lo']).tolist();x['required_fixed_center_rect_mm']=(2*np.maximum(abs(np.array(x['lo'])),abs(np.array(x['hi'])))).tolist()
res=dict(task_id=B['task_id'],mode=mode,native_histories_audited=88*17*7680,scope='Independent all88 native/source/labels/wavelength/weight/CCD/OAP check; footprints use post-surface alive rays. Virtual only gives unclipped sampled geometric demand; formal physical CCD additionally masks early/return collisions. No new native rays.',geometry_frozen_pass=True,band_integrated_stage_conditional_weights_nm=stage_integrals.tolist(),band_integrated_physical_CCD_conditional_weights_nm=bandpower.tolist(),band_mean_physical_CCD_fraction=(bandpower/400).tolist(),complete_fiber_to_CCD_geometric_fraction_estimate=(bandpower/400*B['source_power']['entrance_acceptance_factor_estimate']).tolist(),footprints=foot,rows=rows);(R/f'native_{mode}_independent_audit_v1.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in res.items() if k!='rows'},indent=2))
