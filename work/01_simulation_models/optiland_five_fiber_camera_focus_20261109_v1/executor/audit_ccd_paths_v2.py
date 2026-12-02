from pathlib import Path
import json,hashlib,importlib.util,sys,numpy as np
ROOT=Path.cwd();OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor';RAW=OUT/'raw';CP=OUT/'checkpoints'
spec=importlib.util.spec_from_file_location('screen',OUT/'run_camera_focus_screen_v5.py');screen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=screen;spec.loader.exec_module(screen)
P,Dp,mat,F,intervals,cfg,faces=screen.build_inputs()
def unit(a):a=np.asarray(a,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def derive_base_detector(z):
 cam,D0=screen.cam_family(P,Dp,mat,F,faces,298.9756691543958,35,350);raw=[]
 keys=np.unique(np.column_stack([z['order'],z['lambda_index']]),axis=0)
 for m,li in keys:
  q=(z['order']==m)&(z['lambda_index']==li);raw.append({'m':int(m),'li':int(li),'wl':float(z['wavelength_nm'][np.flatnonzero(q)[0]]),'pos':z['position_design_mm'][q,-2],'dir':z['direction_design'][q,-2],'weight':z['weight_by_surface'][q,-2],'alive':z['alive_by_surface'][q,-2],'fiber':z['fiber_id'][q]-1,'pupil_id':z['pupil_id'][q]})
 plane=screen.plane_spots(raw,D0,True)['plane'];points=[g[3] for g in screen.plane_spots(raw,D0,True)['spot_objects'][1][3]]
 return screen.detector_metrics(points,plane)
def audit(name,path,D):
 z=np.load(path); n=len(z['order']); p=z['position_design_mm'];d=z['direction_design'];wp=z['weight_by_surface'];live=z['alive_by_surface'];uv0=z['ccd_uv_mm'];pix=float(D['pixel_um'])/1000.;nx,ny=map(int,D['pixels']);c=np.asarray(D['center_design_mm']);u=unit(D['main_axis_design']);v=unit(D['cross_axis_design']);nn=unit(D['normal_design'])
 delta=p[:,-1]-c;uv=np.column_stack([delta@u,delta@v]);ix=np.floor(uv[:,0]/pix+nx/2).astype(int);iy=np.floor(uv[:,1]/pix+ny/2).astype(int);inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
 # Same-checkpoint recomputation of earlier finite CCD intersections from every segment before the intended CCD segment.
 early=np.zeros(n,bool)
 for k in range(1,p.shape[1]-1):
  p0=p[:,k-1];d0=d[:,k-1];p1=p[:,k];den=d0@nn;t=np.divide((c-p0)@nn,den,out=np.full(n,np.inf),where=np.abs(den)>1e-12);ts=np.sum((p1-p0)*d0,axis=1);hit=p0+t[:,None]*d0;du=(hit-c)@u;dv=(hit-c)@v;early|=(wp[:,k-1]>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(abs(du)<=nx*pix/2)&(abs(dv)<=ny*pix/2)
 oapp=p[:,-2];oapd=d[:,-2];tccd=np.divide((c-oapp)@nn,oapd@nn,out=np.full(n,np.inf),where=np.abs(oapd@nn)>1e-12);ret=[]
 for h,fc,_ in faces:
  hh=unit(h);fu,fv,_,_=screen.cm.upstream.face_frame(hh,F['main'],F['H']);den=oapd@hh;tf=np.divide((fc-oapp)@hh,den,out=np.full(n,np.inf),where=np.abs(den)>1e-12);hit=oapp+tf[:,None]*oapd;x=(hit-fc)@fu;y=(hit-fc)@fv;ret.append((wp[:,-2]>0)&(tf>1e-8)&(tf<tccd-1e-8)&(abs(x)<=25)&(abs(y)<=20))
 retarr=np.stack(ret);retunion=retarr.any(0);valid=(wp[:,-1]>0)&live[:,-1];validccd=valid&inside;clear=validccd&~retunion&~early
 combos=np.column_stack([z['order'],z['lambda_index'],z['fiber_id']]);uniq,inv,cnts=np.unique(combos,axis=0,return_inverse=True,return_counts=True);sort=np.argsort(inv,kind='stable');bounds=np.r_[0,np.cumsum(cnts)]
 groups=[]
 for gi,(m,li,fi) in enumerate(uniq):
  ids=sort[bounds[gi]:bounds[gi+1]];sel=ids[valid[ids]];a=uv[sel];rms=float(np.sqrt(np.mean(np.sum((a-a.mean(0))**2,axis=1)))*1000) if len(a) else float('nan');width=np.ptp(a,axis=0)*1000 if len(a) else [float('nan')]*2
  groups.append({'order':int(m),'lambda_index':int(li),'fiber_id':int(fi),'rays':int(len(sel)),'complete_pupil':bool(len(sel)==96),'point_rms_um':rms,'width_main_um':float(width[0]),'width_cross_um':float(width[1]),'centroid_uv_um':(a.mean(0)*1000).tolist() if len(a) else None})
 spacings=[]
 for m,li in np.unique(uniq[:,:2],axis=0):
  g=sorted((x for x in groups if x['order']==m and x['lambda_index']==li),key=lambda x:x['fiber_id'])
  for a,b in zip(g,g[1:]):
   dist=float(np.linalg.norm(np.array(a['centroid_uv_um'])-np.array(b['centroid_uv_um'])));spacings.append(dist/(2*max(a['point_rms_um'],b['point_rms_um'])))
 by={}
 for key,select in [('all',np.ones(len(groups),bool)),('train_even',np.array([x['lambda_index']%2==0 for x in groups])),('heldout_odd',np.array([x['lambda_index']%2==1 for x in groups]))]:
  gg=[x for x,b in zip(groups,select) if b];by[key]={'groups':len(gg),'complete_pupil_groups':sum(x['complete_pupil'] for x in gg),'mean_point_rms_um':float(np.mean([x['point_rms_um'] for x in gg])),'max_point_rms_um':float(max(x['point_rms_um'] for x in gg)),'max_main_width_um':float(max(x['width_main_um'] for x in gg)),'max_cross_width_um':float(max(x['width_cross_um'] for x in gg))}
 ids_unique=len(set(zip(z['order'].tolist(),z['wavelength_nm'].tolist(),z['fiber_id'].tolist(),z['pupil_id'].tolist())))==n
 return {'candidate':name,'raw_path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rays':n,'orders':int(len(np.unique(z['order']))),'wavelengths':int(len(np.unique(z['wavelength_nm']))),'rays_per_fiber_sample_group':int(len(np.unique(z['pupil_id']))),'identity_unique':ids_unique,'ccd_recompute':{'pixel_index_matches':bool(np.array_equal(np.column_stack([ix,iy]),z['pixel_index'])),'inside_mask_matches':bool(np.array_equal(inside,z['ccd_inside'])),'max_plane_residual_mm':float(np.max(np.abs(delta@nn))),'max_uv_diff_mm':float(np.max(np.abs(uv-uv0))),'rectangle_pixels':[nx,ny],'rectangle_size_mm':[nx*pix,ny*pix]},'ccd_path':{'live_at_ccd':int(valid.sum()),'inside':int(validccd.sum()),'outside':int((valid&~inside).sum()),'early_segment_obstructions':int(early.sum()),'prism_face_intersections':[int(x.sum()) for x in ret],'unique_return_prism_intersections':int(retunion.sum()),'after_obstruction_and_return':int(clear.sum()),'coverage_after_physical_path_exclusions':float(clear.sum()/max(1,valid.sum()))},'spot_stats':by,'spacing_over_2x_point_rms_min':float(min(spacings)),'group_rows':groups}
paths=[('f450_o45_d180',RAW/'f450_o45_d180_fullband_native_ccd_v2.npz',readD if False else None),('f600_o60_d180',RAW/'f600_o60_d180_fullband_native_ccd_v2.npz',None),('f300_o35_d350',RAW/'f300_o35_d350_fullband_native_ccd_v1.npz',None)]
results=[]
for name,path,_ in paths:
 z=np.load(path)
 if name=='f300_o35_d350':D=derive_base_detector(z)
 else:D=json.loads((CP/f'{name}_fullband_ccd_checkpoint_v2.json').read_text(encoding='utf8'))['physical_ccd']
 results.append(audit(name,path,D))
out={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','status':'recomputed finite detector and return paths from native raw; stats keep every pupil sample, no survivorship normalization','results':results}
(OUT/'checkpoints'/'stage2b_native_ccd_path_audit_v2.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps([{k:v for k,v in r.items() if k!='group_rows'} for r in results],indent=2))
