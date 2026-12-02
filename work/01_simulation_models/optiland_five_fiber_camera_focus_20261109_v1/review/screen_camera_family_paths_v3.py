from pathlib import Path
import sys,json,numpy as np
R=Path(__file__).resolve().parent;ROOT=R.parents[3];sys.path.insert(0,str(R));import screen_native_camera_family_v1 as s
cfg=json.loads((s.OLD/'stage2a/effective_config_v2.json').read_text());faces=[(np.array(q['normal_design']),np.array(q['center_design_mm'])) for q in cfg['actual_native_geometry']['single60']['faces']];P,Dp,mat,mapping,iv=s.up.load_inputs();F=s.up.build_frames(mapping,Dp);rows=[]
for filename in ['native_camera_family_screen_v1.json','native_camera_family_screen_v2.json','native_camera_family_screen_v3.json','native_camera_family_screen_v4.json']:
 j=json.loads((R/filename).read_text())
 for q in j['results']:
  z=np.load(R/q['raw']);p=z['native_surface_position_design_mm'];d=z['native_surface_direction_design'];alive=z['native_surface_alive'];D=q['config']['detector'];n=np.array(D['normal_design']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);c0=np.array(D['center_design_mm']);uv=z['diagnostic_plane_uv_mm'];lo=uv.min(0);hi=uv.max(0);shift=(hi+lo)/2;nx=max(2048,int(np.ceil((hi[0]-lo[0]+.6)/(.0135*64))*64));ny=int(np.ceil((hi[1]-lo[1]+.6)/(.0135*64))*64);c=c0+shift[0]*u+shift[1]*v;den=d[:,-1]@n;t=((c-p[:,-1])@n)/den;hit=p[:,-1]+t[:,None]*d[:,-1];p=np.concatenate([p,hit[:,None,:]],axis=1);d=np.concatenate([d,d[:,-1:,:]],axis=1);alive=np.concatenate([alive,alive[:,-1:]],axis=1);ns=p.shape[1];planes=[]
  for si,(h,fc) in enumerate(faces,2):
   fu,fv,_,_=s.up.face_frame(h,F['main'],F['H']);planes.append((si,h,fc,fu,fv,25.,20.,'prism'))
  planes.append((ns-1,n,c,u,v,nx*.0135/2,ny*.0135/2,'CCD'));allflags=np.zeros(len(p),bool);ev=[]
  for seg in range(ns-1):
   length=np.sum((p[:,seg+1]-p[:,seg])*d[:,seg],axis=1)
   for si,h,fc,fu,fv,hx,hy,label in planes:
    if si in [seg,seg+1]:continue
    den=d[:,seg]@h;tt=np.divide((fc-p[:,seg])@h,den,out=np.full(len(p),np.inf),where=abs(den)>1e-12);xy=p[:,seg]+tt[:,None]*d[:,seg]-fc;flag=alive[:,seg]&(tt>1e-6)&(tt<length-1e-6)&(abs(xy@fu)<=hx)&(abs(xy@fv)<=hy)
    if np.any(flag):ev.append({'segment':seg,'face':si,'label':label,'count':int(flag.sum()),'fraction_of_all_samples':float(flag.mean())});allflags|=flag
  rows.append({'candidate':q['candidate'],'suggested_rect_pixels':[nx,ny],'suggested_rect_size_mm':[nx*.0135,ny*.0135],'center_shift_uv_mm':shift.tolist(),'physical_plane':{'center_design_mm':c.tolist(),'normal_design':n.tolist(),'main_axis_design':u.tolist(),'cross_axis_design':v.tolist(),'pixels':[nx,ny],'pixel_um':13.5},'unexpected_finite_plane_sample_fraction':float(allflags.mean()),'events':ev})
x={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','scope':'Independent geometric finite-plane sequence check from native source-through-OAP states plus analytic outgoing intersection with a proposed rectangular plane. No new native CCD trace or nonsequential ray after unexpected encounter; no mounts/sidewall test. Point sources, finite24pupil sampling.','rows':rows};(R/'camera_family_rect_path_screen_v3.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
