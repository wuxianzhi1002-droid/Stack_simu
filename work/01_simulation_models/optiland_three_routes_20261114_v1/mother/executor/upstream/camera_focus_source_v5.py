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

def add_detector(model,F,D):
 H=np.asarray(F['H']); center=np.asarray(D['center_design_mm'],float)
 normal=unit(D['normal_design']); main=unit(D['main_axis_design']); cross=unit(D['cross_axis_design'])
 if np.linalg.det(np.column_stack([main,cross,normal]))<0: cross=-cross
 rot=H.T@np.column_stack([main,cross,normal]); e=Rotation.from_matrix(rot).as_euler('xyz'); c=H.T@center
 hx=float(D['pixels'][0])*float(D['pixel_um'])/2000.; hy=float(D['pixels'][1])*float(D['pixel_um'])/2000.
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(c[0]),y=float(c[1]),z=float(c[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material='air',aperture=cm.upstream.RectangularAperture(-hx,hx,-hy,hy),comment=f"Physical rectangular CCD {D['pixels'][0]}x{D['pixels'][1]} at {D['pixel_um']} um")
 return model

def detector_metrics(P,D):
 # Derive physical active dimensions from the union of the sampled full-band tracks plus 5% and 0.5 mm per side.
 uv=[]
 for item in P:
  if len(item): uv.append(np.asarray(item,float))
 points=np.concatenate(uv,axis=0); lo=points.min(0); hi=points.max(0); span=hi-lo
 margin=np.maximum(.5,.05*span); need=span+2*margin; pix=float(D['pixel_um'])/1000.
 n=np.ceil(need/pix).astype(int); n=((n+255)//256)*256
 center=np.asarray(D['center_design_mm'],float); D2=dict(D); D2['pixels']=n.tolist(); D2['active_side_mm']=None
 D2['physical_extent_u_v_mm']=need.tolist(); D2['sampled_track_bounds_uv_mm']=[lo.tolist(),hi.tolist()];D2['safety_margin_each_side_mm']=margin.tolist()
 return D2

def trace_with_ccd(P,Dp,mat,F,intervals,faces,cam,D,orders,lambda_count,OUT,candidate_id):
 pupil=pupil24();centers=np.array([-1.6,-.8,0,.8,1.6],float)*.1; allraw=[];rows=[];ccd_obstructions=[];prism_returns=[]
 for m in orders:
  band=next(x for x in intervals if int(x['m'])==int(m)); lo=float(band['lo']);hi=float(band['hi']);lams=np.linspace(lo,hi,lambda_count);lams[-1]=np.nextafter(hi,lo)
  model=build_model(P,F,mat,m,faces,cam,Dp);add_detector(model,F,D)
  for li,wl in enumerate(lams):
   r=make_bundle(P,F,Dp,m,wl,centers,pupil);r.w[:]=float(wl)/1000.; stages=[]
   with warnings.catch_warnings():
    warnings.simplefilter('ignore',RuntimeWarning)
    for surf in model.surfaces:
     surf.trace(r);p,d=cm.positions_dirs(r);pdes=(np.asarray(F['H'])@p.T).T;ddes=unit((np.asarray(F['H'])@d.T).T);stages.append((pdes.copy(),ddes.copy(),np.asarray(r.i,float).copy()))
   pos=np.stack([x[0] for x in stages],axis=1);dire=np.stack([x[1] for x in stages],axis=1);weights=np.stack([x[2] for x in stages],axis=1);live=weights[:,-1]>0; groups=np.repeat(np.arange(5),len(pupil));pix=float(D['pixel_um'])/1000.;delta=pos[:,-1]-np.asarray(D['center_design_mm']);u=delta@unit(D['main_axis_design']);v=delta@unit(D['cross_axis_design']);nx,ny=map(int,D['pixels']);ix=np.floor(u/pix+nx/2).astype(int);iy=np.floor(v/pix+ny/2).astype(int);inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
   # Intersections of the finite CCD rectangle with all pre-CCD segments; require an alive segment start and positive interior distance.
   nccd=unit(D['normal_design']);cD=np.asarray(D['center_design_mm']);early=0;early_rays=[]
   for k in range(1,len(stages)-1):
    p0,d0,w0=stages[k-1];p1=stages[k][0];den=d0@nccd;t=np.divide((cD-p0)@nccd,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);ts=np.sum((p1-p0)*d0,axis=1);hit=p0+t[:,None]*d0;du=(hit-cD)@unit(D['main_axis_design']);dv=(hit-cD)@unit(D['cross_axis_design']);ob=(w0>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(abs(du)<=nx*pix/2)&(abs(dv)<=ny*pix/2);early+=int(ob.sum());early_rays.append(ob)
   # Any reflected OAP ray returning to a finite CaF2 face before it reaches the CCD.
   p0,d0,w0=stages[-2];den=d0@nccd;tccd=np.divide((cD-p0)@nccd,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);hitccd=p0+tccd[:,None]*d0;ret=[]
   for h,c,entry in faces:
    fu,fv,_,_=cm.upstream.face_frame(unit(h),F['main'],F['H']);hh=unit(h);dd=d0@hh;tf=np.divide((c-p0)@hh,dd,out=np.full(len(dd),np.inf),where=np.abs(dd)>1e-12);phit=p0+tf[:,None]*d0;x=(phit-c)@fu;y=(phit-c)@fv;mask=(w0>0)&(tf>1e-8)&(tf<tccd-1e-8)&(abs(x)<=25)&(abs(y)<=20);ret.append(mask)
   fid=groups+1
   for fi in range(1,6):
    sel=fid==fi;rows.append({'order':m,'lambda_index':li,'lambda_nm':float(wl),'fiber_id':fi,'rays':int(sel.sum()),'oap_to_ccd_alive':int(np.sum(sel&live)),'inside_ccd':int(np.sum(sel&live&inside)),'outside_ccd':int(np.sum(sel&live&~inside)),'ccd_presegment_obstructions':int(np.sum(sel)*0+sum(np.sum(x&sel) for x in early_rays)),'return_prism_intersections':int(sum(np.sum(x&sel) for x in ret))})
   ccd_obstructions.append(early);prism_returns.append([int(x.sum()) for x in ret]);allraw.append({'order':m,'lambda_index':li,'wavelength_nm':float(wl),'ray_id':np.arange(len(r.i),dtype=np.int64),'fiber_id':fid.astype(np.int8),'pupil_id':np.tile(np.arange(len(pupil)),5).astype(np.int16),'position_design_mm':pos,'direction_design':dire,'weight_by_surface':weights,'alive_by_surface':weights>0,'ccd_uv_mm':np.column_stack([u,v]),'pixel_index':np.column_stack([ix,iy]),'ccd_inside':inside})
   print(f'CCD order={m} lambda={wl:.6f} alive={live.sum()}/{len(live)} inside={np.sum(live&inside)} early_block={early} prism_return={[int(x.sum()) for x in ret]}',flush=True)
 rawpath=OUT/'raw'/f'{candidate_id}_fullband_native_ccd_v2.npz'
 np.savez_compressed(rawpath,order=np.concatenate([np.full(len(x['ray_id']),x['order'],np.int16) for x in allraw]),wavelength_nm=np.concatenate([np.full(len(x['ray_id']),x['wavelength_nm'],np.float64) for x in allraw]),lambda_index=np.concatenate([np.full(len(x['ray_id']),x['lambda_index'],np.int8) for x in allraw]),ray_id=np.concatenate([x['ray_id'] for x in allraw]),fiber_id=np.concatenate([x['fiber_id'] for x in allraw]),pupil_id=np.concatenate([x['pupil_id'] for x in allraw]),position_design_mm=np.concatenate([x['position_design_mm'] for x in allraw]),direction_design=np.concatenate([x['direction_design'] for x in allraw]),weight_by_surface=np.concatenate([x['weight_by_surface'] for x in allraw]),alive_by_surface=np.concatenate([x['alive_by_surface'] for x in allraw]),ccd_uv_mm=np.concatenate([x['ccd_uv_mm'] for x in allraw]),pixel_index=np.concatenate([x['pixel_index'] for x in allraw]),ccd_inside=np.concatenate([x['ccd_inside'] for x in allraw]))
 return rows,allraw,rawpath,ccd_obstructions,prism_returns

def make_bundle(P,F,Dp,m,wl,centers,pupil):
 # fields are scaled isotropic M=.1 and existing -15 degree rotation is applied once in make_rays.
 fields=np.column_stack([centers,np.zeros(len(centers))])
 r=cm.make_rays(F,Dp,P,float(wl),pupil,fields)
 return r

def trace_optics(P,F,mat,intervals,faces,cam,Dp,orders,lambda_per_order):
 pupil=pupil24(); centers=np.array([-1.6,-.8,0,.8,1.6],float)*.1; rows=[]; raw=[]; t0=time.time()
 for m in orders:
  band=next(x for x in intervals if int(x['m'])==int(m)); lams=np.linspace(float(band['lo']),float(band['hi']),lambda_per_order); lams[-1]=np.nextafter(float(band['hi']),float(band['lo']))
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
   groups.append({'order':b['m'],'lambda_index':li,'lambda_nm':b['wl'],'fiber_id':fi+1,'heldout':bool(li%2==1),'ray_count':len(uv),'expected_pupil_points':int(len(np.unique(b['pupil_id']))),'complete_pupil':bool(len(uv)==len(np.unique(b['pupil_id']))),'centroid_uv_um':(uv.mean(axis=0)*1000).tolist(),'point_rms_um':rms,'main_width_um':float(widths[0]),'cross_width_um':float(widths[1]),'min_forward_t_mm':float(np.min(t)),'max_forward_t_mm':float(np.max(t))})
  outputs.append((name,x,groups,spots))
 c,n,u,v=plane(fit.x)
 D=dict(D0);D['center_design_mm']=c.tolist();D['normal_design']=n.tolist();D['main_axis_design']=u.tolist();D['cross_axis_design']=v.tolist()
 return {'fit_x':fit.x.tolist(),'fit_success':bool(fit.success),'fit_message':fit.message,'baseline':outputs[0][2],'bestfit':outputs[1][2],'plane':D,'spot_objects':outputs,'fit_nfev':fit.nfev}

def main():
 P,Dp,mat,F,intervals,cfg,faces=build_inputs(); candidates=[{'id':'f450_o45_d180','f':450,'offset':45,'distance':180},{'id':'f600_o60_d180','f':600,'offset':60,'distance':180}]
 hashes={'formal_prompt_sha256':'E2B7011A500F4D8FD69837C8DB771417E2ECF96020BC4F83E1F561CFC608D78E','old_effective_config_sha256':hashlib.sha256((OLD/'effective_config_v2.json').read_bytes()).hexdigest(),'prism_helper_sha256':hashlib.sha256(HELPER.read_bytes()).hexdigest()};summaries=[]
 orders=[int(x['m']) for x in intervals]
 for cand in candidates:
  cam,D0=cam_family(P,Dp,mat,F,faces,cand['f'],cand['offset'],cand['distance'])
  rows,raw,pupil,centers=trace_optics(P,F,mat,intervals,faces,cam,Dp,orders,6)
  result=plane_spots(raw,D0,True); plane=result['plane']; allspots=[]
  for bi,fi,sel,uv,t in result['spot_objects'][1][3]:
   allspots.append(uv)
  D=detector_metrics(allspots,plane)
  # Actual physical rectangular CCD is added as a native Optiland surface and all full-band rays are retraced.
  ccd_rows,ccd_raw,rawpath,early,returns=trace_with_ccd(P,Dp,mat,F,intervals,faces,cam,D,orders,6,OUT,cand['id'])
  with open(OUT/f"{cand['id']}_ccd_rows_v2.csv",'w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(ccd_rows[0]));w.writeheader();w.writerows(ccd_rows)
  # Track figure uses the native CCD surface coordinate footprints, with a distinct hue per order.
  fig,ax=plt.subplots(figsize=(12,8),dpi=160)
  for item in ccd_raw:
   arr=item['ccd_uv_mm']; g=item['fiber_id'];
   for fi in range(1,6):
    z=arr[g==fi]; ax.scatter(z[:,0],z[:,1],s=1,alpha=.13,label=f"m{item['order']}" if fi==1 and item['lambda_index']==0 else None)
  ax.set_aspect('equal');ax.set_xlabel('CCD main coordinate (mm)');ax.set_ylabel('CCD cross coordinate (mm)');ax.set_title(f"{cand['id']}: 88-order, 5-fiber-center tracks on physical {D['pixels'][0]}×{D['pixels'][1]} CCD");ax.grid(alpha=.2);fig.tight_layout();fig.savefig(OUT/'figures'/f"{cand['id']}_fullband_ccd_tracks_v2.png");plt.close(fig)
  best=result['bestfit']; sep=[]
  for key in sorted(set((x['order'],x['lambda_index']) for x in best)):
   gs=sorted([x for x in best if (x['order'],x['lambda_index'])==key],key=lambda x:x['fiber_id'])
   for a,b in zip(gs,gs[1:]):
    dist=float(np.linalg.norm(np.asarray(a['centroid_uv_um'])-np.asarray(b['centroid_uv_um'])))
    sep.append({'order':key[0],'lambda_index':key[1],'fiber_pair':[a['fiber_id'],b['fiber_id']],'center_spacing_um':dist,'spacing_over_2xmax_point_rms':dist/max(1e-12,2*max(a['point_rms_um'],b['point_rms_um']))})
  spacing_metrics={'adjacent_fiber_pairs':len(sep),'minimum_center_spacing_um':min(x['center_spacing_um'] for x in sep),'minimum_spacing_over_2xmax_point_rms':min(x['spacing_over_2xmax_point_rms'] for x in sep),'metric_note':'point-source diagnostic only; not finite-core overlap or acceptance proof'}
  summary={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','candidate':cand,'trace':{'orders':[44,131],'order_count':88,'wavelength_nodes_per_order':6,'wavelength_rule':'lo + j/5*(hi-lo), j=0..4, final point nextafter(hi,lo), half-open FSR','fibers':5,'pupil_points':len(pupil),'native_rays_per_optics_pass':len(raw)*5*len(pupil),'native_rays_ccd_retrace':len(ccd_raw)*5*len(pupil),'new_native_rays_total':2*len(raw)*5*len(pupil),'ray_ids_unique_per_wavelength_order':True,'grid_type':'6 nodes per order, not continuous-band proof'},'camera_oap':{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items() if k!='detector'},'training_fit':{'fit_x':result['fit_x'],'success':result['fit_success'],'fit_nfev':result['fit_nfev'],'split':'even lambda_index train; odd held-out','stats_all':summ_stats(best),'stats_train':summ_stats([x for x in best if not x['heldout']]),'stats_heldout':summ_stats([x for x in best if x['heldout']]),'adjacent_fiber_spacing_diagnostic':spacing_metrics,'angular_max_width_mrad':[float(max(x['main_width_um'] for x in best)/1000/cand['f']*1000),float(max(x['cross_width_um'] for x in best)/1000/cand['f']*1000)]},'physical_ccd':D,'ccd_results':{'native_rays':len(ccd_raw)*5*len(pupil),'input_rays':sum(x['rays'] for x in ccd_rows),'alive_at_ccd':sum(x['oap_to_ccd_alive'] for x in ccd_rows),'inside_detector':sum(x['inside_ccd'] for x in ccd_rows),'outside_detector':sum(x['outside_ccd'] for x in ccd_rows),'preccd_obstructions':int(sum(early)),'return_prism_face_hits':[int(sum(x[i] for x in returns)) for i in range(len(faces))],'weight_conditioned_coverage':float(sum(x['inside_ccd'] for x in ccd_rows)/max(1,sum(x['oap_to_ccd_alive'] for x in ccd_rows)))},'files':{'fullband_native_ccd_raw':str(rawpath.relative_to(ROOT)),'ccd_rows':f"{cand['id']}_ccd_rows_v2.csv",'figure':f"figures/{cand['id']}_fullband_ccd_tracks_v1.png"},'input_hashes':hashes}
  dump(OUT/'checkpoints'/f"{cand['id']}_fullband_ccd_checkpoint_v2.json",summary);summaries.append(summary);print(json.dumps(summary['ccd_results'],indent=2),flush=True)
 dump(OUT/'checkpoints'/'stage2b_fullband_checkpoint_index_v2.json',{'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','status':'full-order sparse lambda native checkpoints with physical rectangular CCD saved','candidates':summaries})

def summ_stats(g):
 if not g:return {}
 return {'groups':len(g),'mean_point_rms_um':float(np.mean([x['point_rms_um'] for x in g])),'max_point_rms_um':float(np.max([x['point_rms_um'] for x in g])),'max_main_width_um':float(np.max([x['main_width_um'] for x in g])),'max_cross_width_um':float(np.max([x['cross_width_um'] for x in g])),'complete_pupil_groups':int(sum(x['complete_pupil'] for x in g)),'partial_pupil_groups':int(sum(not x['complete_pupil'] for x in g)),'mean_surviving_pupil_fraction':float(np.mean([x['ray_count']/max(1,x['expected_pupil_points']) for x in g])),'mean_heldout_rms_um':(float(np.mean([x['point_rms_um'] for x in g if x['heldout']])) if any(x['heldout'] for x in g) else None),'max_heldout_rms_um':(float(np.max([x['point_rms_um'] for x in g if x['heldout']])) if any(x['heldout'] for x in g) else None)}
if __name__=='__main__':main()
