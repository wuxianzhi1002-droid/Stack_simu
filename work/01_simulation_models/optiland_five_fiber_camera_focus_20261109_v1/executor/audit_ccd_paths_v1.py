from pathlib import Path
import json, hashlib, importlib.util, sys, numpy as np
ROOT=Path.cwd();OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor'; RAW=OUT/'raw'; CP=OUT/'checkpoints'
SCRIPT=OUT/'run_camera_focus_screen_v5.py';spec=importlib.util.spec_from_file_location('screen',SCRIPT);screen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=screen;spec.loader.exec_module(screen)
P,Dp,mat,F,intervals,cfg,faces=screen.build_inputs()
def unit(a):a=np.asarray(a,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def readD(fname):return json.loads((CP/fname).read_text(encoding='utf8'))['physical_ccd']
def get_baseD(rawpath):
 cam,D0=screen.cam_family(P,Dp,mat,F,faces,298.9756691543958,35,350)
 z=np.load(rawpath);raw=[]
 for m in np.unique(z['order']):
  maskm=z['order']==m
  for li in np.unique(z['lambda_index'][maskm]):
   q=maskm&(z['lambda_index']==li);raw.append({'m':int(m),'li':int(li),'wl':float(z['wavelength_nm'][q][0]),'pos':z['position_design_mm'][q,-2],'dir':z['direction_design'][q,-2],'weight':z['weight_by_surface'][q,-2],'alive':z['alive_by_surface'][q,-2]>0,'fiber':z['fiber_id'][q]-1,'pupil_id':z['pupil_id'][q]})
 return screen.plane_spots(raw,D0,True)['plane']
def audit(candidate,path,det):
 z=np.load(path); n=len(z['order']);assert all(len(z[k])==n for k in ['wavelength_nm','ray_id','lambda_index','fiber_id','pupil_id','ccd_inside'])
 assert len(set(zip(z['order'].tolist(),z['wavelength_nm'].tolist(),z['fiber_id'].tolist(),z['pupil_id'].tolist())))==n
 pix=float(det['pixel_um'])/1000.;nx,ny=map(int,det['pixels']);c=np.asarray(det['center_design_mm']);u=unit(det['main_axis_design']);v=unit(det['cross_axis_design']);nn=unit(det['normal_design'])
 pos=z['position_design_mm'];dire=z['direction_design'];alive=z['alive_by_surface'];wp=z['weight_by_surface'];oapp=pos[:,-2,:];oapd=dire[:,-2,:]
 delta=pos[:,-1,:]-c;uv=np.column_stack([delta@u,delta@v]);ix=np.floor(uv[:,0]/pix+nx/2).astype(int);iy=np.floor(uv[:,1]/pix+ny/2).astype(int);inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
 plane_err=np.abs(delta@nn);maxplane=float(plane_err.max());uv_err=float(np.max(np.abs(uv-z['ccd_uv_mm'])));idx_match=bool(np.array_equal(np.column_stack([ix,iy]),z['pixel_index']));inside_match=bool(np.array_equal(inside,z['ccd_inside']))
 early=[]
 for k in range(1,pos.shape[1]-1):
  p0=pos[:,k-1,:];d0=dire[:,k-1,:];p1=pos[:,k,:];den=d0@nn;t=np.divide((c-p0)@nn,den,out=np.full(n,np.inf),where=np.abs(den)>1e-12);ts=np.sum((p1-p0)*d0,axis=1);hit=p0+t[:,None]*d0;du=(hit-c)@u;dv=(hit-c)@v;mask=(wp[:,k-1]>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(np.abs(du)<=nx*pix/2)&(np.abs(dv)<=ny*pix/2);early.append(mask)
 early_union=np.logical_or.reduce(early) if early else np.zeros(n,bool)
 ret=[];tccd=np.divide((c-oapp)@nn,oapd@nn,out=np.full(n,np.inf),where=np.abs(oapd@nn)>1e-12)
 for h,fc,entry in faces:
  hh=unit(h);fu,fv,_,_=screen.cm.upstream.face_frame(hh,F['main'],F['H']);tf=np.divide((fc-oapp)@hh,oapd@hh,out=np.full(n,np.inf),where=np.abs(oapd@hh)>1e-12);phit=oapp+tf[:,None]*oapd;x=(phit-fc)@fu;y=(phit-fc)@fv;mask=(wp[:,-2]>0)&(tf>1e-8)&(tf<tccd-1e-8)&(np.abs(x)<=25)&(np.abs(y)<=20);ret.append(mask)
 ret_union=np.logical_or.reduce(ret);valid=alive[:,-1]&(wp[:,-1]>0);on_detector=valid&inside;physically_clear=on_detector&~ret_union&~early_union
 # Spot-group and adjacent-fiber centroids; same 96 pupil points per each fiber center.
 group=[]
 for m in np.unique(z['order']):
  for li in np.unique(z['lambda_index'][z['order']==m]):
   q=(z['order']==m)&(z['lambda_index']==li)
   for fi in range(1,6):
    s=q&(z['fiber_id']==fi);a=uv[s&valid];rms=float(np.sqrt(np.mean(np.sum((a-a.mean(0))**2,axis=1)))*1000) if len(a) else float('nan');width=np.ptp(a,axis=0)*1000 if len(a) else [np.nan,np.nan]
    group.append({'order':int(m),'lambda_index':int(li),'fiber_id':fi,'rays':int(len(a)),'complete_pupil':bool(len(a)==96),'rms_um':rms,'width_u_um':float(width[0]),'width_v_um':float(width[1]),'centroid_uv_um':(a.mean(0)*1000).tolist() if len(a) else None})
 # All groups have valid full pupils? conditional spread stats and group counts
 means=[];rat=[];minsep=1e9
 for m in np.unique(z['order']):
  for li in np.unique(z['lambda_index'][z['order']==m]):
   g=sorted([a for a in group if a['order']==m and a['lambda_index']==li],key=lambda x:x['fiber_id'])
   for a,b in zip(g,g[1:]):
    sep=float(np.linalg.norm(np.asarray(a['centroid_uv_um'])-np.asarray(b['centroid_uv_um'])));minsep=min(minsep,sep);rat.append(sep/(2*max(a['rms_um'],b['rms_um'])))
 stats={}
 for label,sel in [('all',lambda x:True),('train_even',lambda x:x['lambda_index']%2==0),('heldout_odd',lambda x:x['lambda_index']%2==1)]:
  gg=[x for x in group if sel(x)]; stats[label]={'groups':len(gg),'complete_groups':sum(x['complete_pupil'] for x in gg),'mean_point_rms_um':float(np.mean([x['rms_um'] for x in gg])),'max_point_rms_um':float(np.max([x['rms_um'] for x in gg])),'max_width_u_um':float(max(x['width_u_um'] for x in gg)),'max_width_v_um':float(max(x['width_v_um'] for x in gg))}
 return {'candidate':candidate,'path':str(path.relative_to(ROOT)),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rays':n,'orders':int(len(np.unique(z['order']))),'wavelength_bundles':int(len(set(zip(z['order'].tolist(),z['wavelength_nm'].tolist())))),'pupil_points_per_fiber':int(len(np.unique(z['pupil_id']))),'unique_fiber_pupil_rows':n,'geometry_recompute':{'max_CCD_plane_residual_mm':maxplane,'max_uv_difference_mm':uv_err,'pixel_index_match':idx_match,'inside_mask_match':inside_match},'CCD':{'physical_size_pixels':[nx,ny],'physical_extent_mm':[nx*pix,ny*pix],'alive_at_CCD':int(valid.sum()),'inside_CCD':int(on_detector.sum()),'outside_CCD':int((valid&~inside).sum()),'coverage_before_return_filter':float(on_detector.sum()/max(1,valid.sum())),'early_CCD_obstruction_rays':int(early_union.sum()),'return_prism_face_hits':[int(x.sum()) for x in ret],'unique_return_prism_rays':int(ret_union.sum()),'after_return_and_early_obstruction_covered':int(physically_clear.sum()),'coverage_after_return_filter':float(physically_clear.sum()/max(1,valid.sum()))},'spot_stats':stats,'interfiber_diagnostic':{'adjacent_pairs':len(rat),'min_center_spacing_um':minsep,'min_spacing_over_2xmax_point_RMS':float(min(rat)),'scope':'point-source and sampled pupil only; no core blur/diffraction'} ,'group_rows':group}
results=[]
for name,rawfile,cpfile,cand in [('f450_o45_d180','f450_o45_d180_fullband_native_ccd_v2.npz','f450_o45_d180_fullband_ccd_checkpoint_v2.json',{'f':450,'offset':45,'distance':180}),('f600_o60_d180','f600_o60_d180_fullband_native_ccd_v2.npz','f600_o60_d180_fullband_ccd_checkpoint_v2.json',{'f':600,'offset':60,'distance':180})]:
 path=RAW/rawfile;D=readD(cpfile);results.append(audit(name,path,D))
path=RAW/'f300_o35_d350_fullband_native_ccd_v1.npz';D=get_baseD(path);results.append(audit('f300_o35_d350',path,D))
out={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','recomputed_from_saved_native_data':True,'return_prism_exclusion_applied':True,'results':results}
(OUT/'checkpoints'/'stage2b_native_ccd_path_audit_v1.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps([{k:v for k,v in r.items() if k!='group_rows'} for r in results],indent=2))
