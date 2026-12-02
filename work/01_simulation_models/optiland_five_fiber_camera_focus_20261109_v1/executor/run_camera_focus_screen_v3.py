from pathlib import Path
import json, hashlib, sys, importlib.util, warnings, math, csv, time
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor'
CAMERA=ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'; sys.path.insert(0,str(CAMERA)); import build_camera_model as cm
OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a'
HELPER=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/review/audit_physical_prism_preflight_v1.py'
spec=importlib.util.spec_from_file_location('prism_helper',HELPER); ph=importlib.util.module_from_spec(spec); spec.loader.exec_module(ph)
def unit(x):
 x=np.asarray(x,float); return x/np.linalg.norm(x,axis=-1,keepdims=True)
def dump(path,obj): Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=False,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x)),encoding='utf8')
def pupil24():
 return np.array([(12.5*math.sqrt((ir+.5)/4)*math.cos(2*math.pi*ia/24),12.5*math.sqrt((ir+.5)/4)*math.sin(2*math.pi*ia/24)) for ir in range(4) for ia in range(24)],float)
def build_inputs():
 P,Dp,mat,mapping,intervals=cm.upstream.load_inputs(); F=cm.upstream.build_frames(mapping,Dp)
 cfg=json.loads((OLD/'effective_config_v2.json').read_text(encoding='utf8')); geom=cfg['actual_native_geometry']['single60']
 faces=[(np.asarray(x['normal_design'],float),np.asarray(x['center_design_mm'],float),bool(x['entry_to_caf2'])) for x in geom['faces']]
 return P,Dp,mat,F,intervals,cfg,faces

def cam_family(P,Dp,mat,F,faces,f,offset,distance):
 cfg=json.loads((OLD/'effective_config_v2.json').read_text(encoding='utf8'))
 actual=cfg['actual_native_geometry']['single60']['camera_detector']
 basecam=actual['OAP']; baseD=actual['D']
 cam={k:(np.asarray(v,float).copy() if isinstance(v,list) else v) for k,v in basecam.items()}
 for k in ['axis','ex','ey','vertex_design_mm','patch_center_design_mm']: cam[k]=np.asarray(basecam[k],float).copy()
 axis=unit(cam['axis']); ex=unit(cam['ex']); basef=float(cam['f_parent_mm'])
 basefocus=cam['vertex_design_mm']-basef*axis
 focus_delta=np.asarray(baseD['center_design_mm'],float)-basefocus
 cam['f_parent_mm']=float(f); cam['radius_mm']=-2*float(f); cam['conic']=-1.0
 cam['offset_mm']=float(offset); cam['clear_radius_mm']=34.0; cam['clear_diameter_mm']=68.0
 cam['sag_at_offset_mm']=-float(offset)**2/(4*float(f))
 cam['patch_center_design_mm']=np.asarray(faces[-1][1],float)+float(distance)*axis
 cam['vertex_design_mm']=cam['patch_center_design_mm']-float(offset)*ex-cam['sag_at_offset_mm']*axis
 D=dict(baseD); D['center_design_mm']=(cam['vertex_design_mm']-float(f)*axis+focus_delta).tolist()
 D['pixels']=[2048,2048];D['pixel_um']=13.5;D['active_side_mm']=2048*.0135
 cam['detector']=D
 return cam,D

def build_model(P,F,mat,m,faces,cam,D):
 model=cm.upstream.build_system(P,F,mat,int(m),'no_prism',np.zeros(3),np.zeros(3),1.)
 glass=cm.upstream.CaF2Sellmeier(mat['A'],mat['B_um2'])
 for h,c,entry in faces:
  _,_,_,e=cm.upstream.face_frame(h,F['main'],F['H']);p=F['H'].T@c
  model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),aperture=cm.upstream.RectangularAperture(-25,25,-20,20),material=glass if entry else 'air')
 H=np.asarray(F['H']);Rloc=np.column_stack([unit(cam['ex']),unit(cam['ey']),unit(cam['axis'])]);p=H.T@cam['vertex_design_mm'];e=Rotation.from_matrix(H.T@Rloc).as_euler('xyz')
 # Critical: keep aperture offset equal to the actual OAP off-axis distance.
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),radius=cam['radius_mm'],conic=-1,material='mirror',aperture=cm.OffsetRadialAperture(cam['clear_radius_mm'],offset_x=cam['offset_mm'],offset_y=0.0))
 # CCD is appended separately after a common plane is fit to training wavelengths.
 return model

def make_bundle(P,F,Dp,m,wl,centers,pupil):
 # fields are scaled isotropic M=.1 and existing -15 degree rotation is applied once in make_rays.
 fields=np.column_stack([centers,np.zeros(len(centers))])
 r=cm.make_rays(F,Dp,P,float(wl),pupil,fields)
 return r

def trace_optics(P,F,mat,intervals,faces,cam,Dp,orders,lambda_per_order):
 pupil=pupil24(); centers=np.array([-1.6,-.8,0,.8,1.6],float)*.1; rows=[]; raw=[]; t0=time.time()
 for m in orders:
  band=next(x for x in intervals if int(x['m'])==int(m)); lams=np.linspace(float(band['lo']),float(band['hi']),lambda_per_order)
  model=build_model(P,F,mat,m,faces,cam,Dp)
  for li,wl in enumerate(lams):
   r=make_bundle(P,F,Dp,m,wl,centers,pupil); n=len(r.i); r.w[:]=float(wl)/1000.; src=np.column_stack([np.asarray(r.L),np.asarray(r.M),np.asarray(r.N)])
   stages=[]
   with warnings.catch_warnings():
    warnings.simplefilter('ignore',RuntimeWarning)
    for surf in model.surfaces:
     surf.trace(r); p,d=cm.positions_dirs(r); pdes=(np.asarray(F['H'])@p.T).T; ddes=unit((np.asarray(F['H'])@d.T).T)
     stages.append((pdes.copy(),ddes.copy(),np.asarray(r.i,float).copy()))
   pos,direc,weight=stages[-1]; live=np.asarray(weight)>0
   # Beam-footprint center uses all positive-weight rays in each group; retain all rays in raw regardless of clipping.
   groups=np.repeat(np.arange(5),len(pupil)); pupil_ids=np.tile(np.arange(len(pupil)),5)
   for fi in range(5):
    sel=(groups==fi)&live
    rows.append({'order':int(m),'lambda_index':li,'lambda_nm':float(wl),'fiber_id':fi+1,'ray_count':int(sel.sum()),'weight_sum':float(weight[sel].sum()),'oap_alive_fraction':float(sel.sum()/len(pupil))})
   raw.append({'m':int(m),'li':li,'wl':float(wl),'pos':pos,'dir':direc,'weight':weight,'alive':live,'fiber':groups,'pupil_id':pupil_ids,'source_lmn':src,'stage_pos':np.stack([x[0] for x in stages],axis=1),'stage_dir':np.stack([x[1] for x in stages],axis=1),'stage_weight':np.stack([x[2] for x in stages],axis=1)})
   print(f'order={m} lambda={wl:.6f} rays={n} alive={live.sum()}',flush=True)
 print('native_trace_seconds',time.time()-t0,flush=True)
 return rows,raw,pupil,centers

def plane_spots(raw,D0,train):
 n0=unit(D0['normal_design']);u0=unit(D0['main_axis_design']);v0=unit(D0['cross_axis_design']);c0=np.asarray(D0['center_design_mm'],float)
 group_idx=[]
 for bi,b in enumerate(raw):
  for fi in range(5):
   sel=(b['fiber']==fi)&b['alive']; group_idx.append((bi,fi,sel))
 def plane(x):
  n=unit(n0+math.tan(math.radians(x[1]))*u0+math.tan(math.radians(x[2]))*v0);u=unit(u0-(u0@n)*n);v=unit(v0-(v0@n)*n-(v0@u)*u);c=c0+x[0]*n0;return c,n,u,v
 def points(x):
  c,n,u,v=plane(x); out=[]; meta=[]
  for bi,fi,sel in group_idx:
   if not np.any(sel): continue
   b=raw[bi]; p=b['pos'][sel];d=b['dir'][sel];den=d@n;t=((c-p)@n)/den;hit=p+t[:,None]*d; uv=np.column_stack([(hit-c)@u,(hit-c)@v]);out.append((bi,fi,sel,uv,t));meta.append((bi,fi))
  return out,meta
 x0=np.zeros(3);sp0,meta=points(x0)
 # Separate alternating wavelength indices for fit and held-out.
 def resid(x):
  sp,_=points(x);rr=[]
  for (bi,fi,sel,uv,t) in sp:
   if raw[bi]['li']%2==0:
    uv=uv-uv.mean(axis=0);rr.extend(uv.ravel())
  return np.asarray(rr)
 fit=least_squares(resid,x0,bounds=([-25,-2,-2],[25,2,2]),max_nfev=80,xtol=1e-10,ftol=1e-10,gtol=1e-10)
 outputs=[]
 for name,x in [('baseline',x0),('bestfit',fit.x)]:
  spots,meta=points(x); groups=[]
  for (bi,fi,sel,uv,t),(_,_) in zip(spots,meta):
   b=raw[bi]; li=b['li']; rms=float(np.sqrt(np.mean(np.sum((uv-uv.mean(axis=0))**2,axis=1)))*1000); widths=np.ptp(uv,axis=0)*1000
   groups.append({'order':b['m'],'lambda_index':li,'lambda_nm':b['wl'],'fiber_id':fi+1,'heldout':bool(li%2==1),'ray_count':len(uv),'point_rms_um':rms,'main_width_um':float(widths[0]),'cross_width_um':float(widths[1]),'min_forward_t_mm':float(np.min(t)),'max_forward_t_mm':float(np.max(t))})
  outputs.append((name,x,groups,spots))
 c,n,u,v=plane(fit.x)
 D=dict(D0);D['center_design_mm']=c.tolist();D['normal_design']=n.tolist();D['main_axis_design']=u.tolist();D['cross_axis_design']=v.tolist()
 return {'fit_x':fit.x.tolist(),'fit_success':bool(fit.success),'fit_message':fit.message,'baseline':outputs[0][2],'bestfit':outputs[1][2],'plane':D,'spot_objects':outputs,'fit_nfev':fit.nfev}

def main():
 P,Dp,mat,F,intervals,cfg,faces=build_inputs(); candidates=[{'id':'f300_o35_d350','f':298.9756691543958,'offset':35,'distance':350},{'id':'f450_o60_d180','f':450,'offset':60,'distance':180},{'id':'f600_o90_d180','f':600,'offset':90,'distance':180},{'id':'f450_o60_d350','f':450,'offset':60,'distance':350}]
 base_hashes={'formal_prompt_sha256':'E2B7011A500F4D8FD69837C8DB771417E2ECF96020BC4F83E1F561CFC608D78E','old_effective_config_sha256':hashlib.sha256((OLD/'effective_config_v2.json').read_bytes()).hexdigest(),'prism_helper_sha256':hashlib.sha256(HELPER.read_bytes()).hexdigest()}
 out=[]
 for cand in candidates:
  cam,D=cam_family(P,Dp,mat,F,faces,cand['f'],cand['offset'],cand['distance'])
  rows,raw,pupil,centers=trace_optics(P,F,mat,intervals,faces,cam,Dp,[44,46,66,90,110,131],3)
  result=plane_spots(raw,D,True)
  np.savez_compressed(OUT/'raw'/f"{cand['id']}_screen_native_v3.npz",order=np.array([x['m'] for x in raw],np.int16),wavelength_nm=np.array([x['wl'] for x in raw],np.float64),fiber_id=np.concatenate([x['fiber']+1 for x in raw]).astype(np.int8),pupil_id=np.concatenate([x['pupil_id'] for x in raw]).astype(np.int16),position_after_oap_mm=np.concatenate([x['pos'] for x in raw]),direction_after_oap=np.concatenate([x['dir'] for x in raw]),stage_positions_design_mm=np.concatenate([x['stage_pos'] for x in raw]),stage_directions_design=np.concatenate([x['stage_dir'] for x in raw]),stage_weights=np.concatenate([x['stage_weight'] for x in raw]),ray_alive=np.concatenate([x['alive'] for x in raw]))
  summary={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','candidate':cand,'trace':{'orders':[44,46,66,90,110,131],'nodes_per_order':3,'fibers':5,'pupil_points':24,'native_rays':len(raw)*5*24,'surface_sequence':'grating, CaF2 entrance, CaF2 exit, native OAP; CCD plane fitted then to be physically added'},'camera':{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items() if k!='detector'},'plane_fit':{'x':result['fit_x'],'success':result['fit_success'],'heldout_rule':'odd wavelength index per order','baseline_stats':summ_stats(result['baseline']),'bestfit_stats':summ_stats(result['bestfit']),'detector':result['plane']},'group_rows':result['bestfit'],'input_hashes':base_hashes}
  dump(OUT/'checkpoints'/f"{cand['id']}_checkpoint_v3.json",summary);out.append(summary)
  print(json.dumps(summary['plane_fit'],indent=2),flush=True)
 dump(OUT/'checkpoints'/'stage2b_checkpoint_index_v3.json',{'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','status':'first native checkpoint saved','candidates':out})

def summ_stats(g):
 if not g:return {}
 return {'groups':len(g),'mean_point_rms_um':float(np.mean([x['point_rms_um'] for x in g])),'max_point_rms_um':float(np.max([x['point_rms_um'] for x in g])),'max_main_width_um':float(np.max([x['main_width_um'] for x in g])),'max_cross_width_um':float(np.max([x['cross_width_um'] for x in g])),'mean_heldout_rms_um':float(np.mean([x['point_rms_um'] for x in g if x['heldout']])),'max_heldout_rms_um':float(np.max([x['point_rms_um'] for x in g if x['heldout']]))}
if __name__=='__main__':main()
