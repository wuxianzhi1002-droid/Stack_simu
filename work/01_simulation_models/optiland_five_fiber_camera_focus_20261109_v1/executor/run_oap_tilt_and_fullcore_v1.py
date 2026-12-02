from pathlib import Path
import importlib.util,sys,json,hashlib,numpy as np,math,csv,warnings
from scipy.spatial.transform import Rotation
ROOT=Path.cwd();OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor';BASE=OUT/'run_camera_focus_screen_v5.py'
spec=importlib.util.spec_from_file_location('screen',BASE);screen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=screen;spec.loader.exec_module(screen)
P,Dp,mat,F,intervals,cfg,faces=screen.build_inputs()
def dump(path,obj):Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=False,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x)),encoding='utf8')
def tilt_family(deg):
 cam,D=screen.cam_family(P,Dp,mat,F,faces,450,50,350)
 ax=screen.unit(cam['ex']);rot=Rotation.from_rotvec(ax*np.radians(deg)).as_matrix()
 for k in ['axis','ex','ey']:cam[k]=rot@np.asarray(cam[k],float)
 cfg2=json.loads((screen.OLD/'effective_config_v2.json').read_text(encoding='utf8'));old=cfg2['actual_native_geometry']['single60']['camera_detector']['OAP'];baseD=cfg2['actual_native_geometry']['single60']['camera_detector']['D'];basefocus=np.asarray(old['vertex_design_mm'])-old['f_parent_mm']*np.asarray(old['axis']);fd=np.asarray(baseD['center_design_mm'])-basefocus
 cam['patch_center_design_mm']=np.asarray(faces[-1][1])+350*screen.unit(cam['axis']);cam['vertex_design_mm']=cam['patch_center_design_mm']-50*screen.unit(cam['ex'])+50**2/(4*450)*screen.unit(cam['axis']);D['center_design_mm']=(cam['vertex_design_mm']-450*screen.unit(cam['axis'])+fd).tolist();cam['detector']=D
 return cam,D
def return_masks(raw,D):
 c=np.asarray(D['center_design_mm']);n=screen.unit(D['normal_design']);ret_count=0;alive_count=0;byface=np.zeros(len(faces),int)
 for b in raw:
  p=b['pos'];d=b['dir'];w=b['weight'];live=b['alive'];alive_count+=int(live.sum());den=d@n;tccd=np.divide((c-p)@n,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);union=np.zeros(len(den),bool)
  for i,(h,fc,_) in enumerate(faces):
   hh=screen.unit(h);fu,fv,_,_=screen.cm.upstream.face_frame(hh,F['main'],F['H']);tf=np.divide((fc-p)@hh,d@hh,out=np.full(len(den),np.inf),where=np.abs(d@hh)>1e-12);hit=p+tf[:,None]*d;x=(hit-fc)@fu;y=(hit-fc)@fv;mask=live&(tf>1e-8)&(tf<tccd-1e-8)&(abs(x)<=25)&(abs(y)<=20);byface[i]+=int(mask.sum());union|=mask
  ret_count+=int(union.sum())
 return {'alive_rays':alive_count,'unique_return_rays':ret_count,'return_fraction':ret_count/max(1,alive_count),'face_hits':byface.tolist()}
def save_center_raw(path,raw):
 nr=5*len(raw[0]['pupil_id']);out={}
 for key,fn in [('order',lambda x:x['m']),('lambda_index',lambda x:x['li']),('wavelength_nm',lambda x:x['wl'])]:out[key]=np.concatenate([np.full(nr,fn(x),dtype=np.float64 if key=='wavelength_nm' else np.int16) for x in raw])
 for name,key,dtype in [('fiber_id','fiber',np.int8),('pupil_id','pupil_id',np.int16),('position_design_mm','stage_pos',np.float64),('direction_design','stage_dir',np.float64),('weight_by_surface','stage_weight',np.float64),('alive_by_surface','alive',bool)]:
  if name=='alive_by_surface':out[name]=np.concatenate([np.stack([q>0 for q in x['stage_weight']],axis=1) for x in raw])
  else:out[name]=np.concatenate([x[key] for x in raw]).astype(dtype)
 np.savez_compressed(path,**out)
def main():
 orders=[44,46,66,90,110,131];screen_results=[]
 for ang in [-1.0,1.0]:
  cam,D=tilt_family(ang);rows,raw,pupil,centers=screen.trace_optics(P,F,mat,intervals,faces,cam,Dp,orders,3);fit=screen.plane_spots(raw,D,True);plane=fit['plane'];ret=return_masks(raw,plane)
  groups=fit['bestfit'];missing=[x for x in groups if not x['complete_pupil']];summary={'tilt_about_OAP_ex_deg':ang,'camera':{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items() if k!='detector'},'screen_orders':orders,'nodes_per_order':3,'fiber_centers':5,'pupil_points_per_fiber':len(pupil),'new_native_rays':len(raw)*5*len(pupil),'fit':{'plane_shift_tilt':fit['fit_x'],'success':fit['fit_success'],'all':screen.summ_stats(groups),'train':screen.summ_stats([x for x in groups if not x['heldout']]),'heldout':screen.summ_stats([x for x in groups if x['heldout']]),'incomplete_pupil_groups':len(missing)},'return_to_prism':ret,'scope':'6-order sparse screen, point-source fiber centers only; preliminary selection'}
  path=OUT/'raw'/f'oap_tilt_{ang:+.0f}deg_sparse_native_v1.npz';save_center_raw(path,raw);summary['raw']=str(path.relative_to(ROOT));summary['raw_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();screen_results.append(summary);dump(OUT/'checkpoints'/f'oap_tilt_{ang:+.0f}deg_sparse_v1.json',summary);print(json.dumps({'tilt':ang,'all':summary['fit']['all'],'heldout':summary['fit']['heldout'],'return':ret},indent=2),flush=True)
 # Select tilt by held-out maximum RMS, requiring no sampled return-to-prism hits.
 elig=[x for x in screen_results if x['return_to_prism']['unique_return_rays']==0]
 chosen=min(elig,key=lambda x:x['fit']['heldout']['max_point_rms_um']) if elig else min(screen_results,key=lambda x:x['fit']['heldout']['max_point_rms_um'])
 ang=chosen['tilt_about_OAP_ex_deg'];cam,D0=tilt_family(ang);allorders=[int(x['m']) for x in intervals];rows,raw,pupil,centers=screen.trace_optics(P,F,mat,intervals,faces,cam,Dp,allorders,3);fit=screen.plane_spots(raw,D0,True);D=screen.detector_metrics([g[3] for g in fit['spot_objects'][1][3]],fit['plane']);ccdrows,ccdraw,rawpath,early,ret=screen.trace_with_ccd(P,Dp,mat,F,intervals,faces,cam,D,allorders,3,OUT,'oap_tilt_'+str(int(ang))+'deg')
 full={'tilt':ang,'camera':{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items() if k!='detector'},'detector':D,'training_fit':{'plane_shift_tilt':fit['fit_x'],'success':fit['fit_success'],'all':screen.summ_stats(fit['bestfit']),'train':screen.summ_stats([x for x in fit['bestfit'] if not x['heldout']]),'heldout':screen.summ_stats([x for x in fit['bestfit'] if x['heldout']])},'full_band_sparse':{'orders':88,'wavelengths_per_order':3,'nodes':['lo','mid','nextafter(hi,lo)'],'rays_per_trace':len(raw)*5*len(pupil),'ccd_retrace_rays':len(ccdraw)*5*len(pupil),'inside_detector':sum(x['inside_ccd'] for x in ccdrows),'input_rays':sum(x['rays'] for x in ccdrows),'early_obstructions':int(sum(early)),'return_face_intersections':[int(sum(x[i] for x in ret)) for i in range(len(faces))],'raw':str(rawpath.relative_to(ROOT))},'scope':'88-order sparse endpoints/midpoint center-fiber geometry, physical CCD, not full-core acceptance'}
 dump(OUT/'checkpoints'/'tilted_oap_fullband_checkpoint_v1.json',full)
 # Full-core local independent native check at adjacent order witnesses and shortwave endpoint; 96 core nodes x 48 pupil nodes.
 core=screen.nodes(4,24,.01);pupil48=screen.nodes(2,24,12.5);fiber_centers=np.array([-1.6,-.8,0,.8,1.6])*.1;cases=[]
 for m,wl in [(44,589.4175603932495),(45,576.6061829924035),(131,200.29408870795913)]:
  model=screen.build_model(P,F,mat,m,faces,cam,Dp,D);screen.add_detector(model,F,D);fields=np.vstack([np.column_stack([cx+core[:,0],core[:,1]]) for cx in fiber_centers]);r=screen.make_bundle(P,F,Dp,m,wl,fields,pupil48);r.w[:]=wl/1000.;r.i[:]=1/(len(fields)*len(pupil48));st=[]
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',RuntimeWarning)
   for surf in model.surfaces:
    surf.trace(r);pp,dd=screen.cm.positions_dirs(r);st.append(((np.asarray(F['H'])@pp.T).T,screen.unit((np.asarray(F['H'])@dd.T).T),np.asarray(r.i,float).copy()))
  pos=np.stack([x[0] for x in st],axis=1);dire=np.stack([x[1] for x in st],axis=1);weights=np.stack([x[2] for x in st],axis=1);uv=(pos[:,-1]-np.asarray(D['center_design_mm']))@screen.unit(D['main_axis_design']), (pos[:,-1]-np.asarray(D['center_design_mm']))@screen.unit(D['cross_axis_design']);uv=np.column_stack(uv);ng=96*len(pupil48);fids=np.repeat(np.arange(1,6),ng);cid=np.tile(np.repeat(np.arange(96),len(pupil48)),5);pid=np.tile(np.arange(len(pupil48)),5*96);live=weights[:,-1]>0;pix=float(D['pixel_um'])/1000;nx,ny=D['pixels'];ix=np.floor(uv[:,0]/pix+nx/2).astype(int);iy=np.floor(uv[:,1]/pix+ny/2).astype(int);inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
  # collision same pixel across different order/fiber groups among these selected conditions
  groups=np.column_stack([np.full(len(live),m),np.full(len(live),wl),fids,ix,iy]);valid=live&inside;tab=groups[valid];witness=[]
  if len(tab):
   uniq,cnt=np.unique(tab,axis=0,return_counts=True); # detect shared pixels among distinct fiber/order groups
   pixkeys=np.column_stack([tab[:,0],tab[:,1],tab[:,4]])
   del pixkeys
   # direct pairs grouped by CCD pixel across wave/order/fiber
   px=np.column_stack([ix[valid],iy[valid]]);pu,inv,cntp=np.unique(px,axis=0,return_inverse=True,return_counts=True)
   for j in np.where(cntp>1)[0]:
    ids=np.where(inv==j)[0];sub=tab[ids];different={(int(a[0]),int(a[2])) for a in sub}
    if len(different)>1:witness.append({'pixel':pu[j].tolist(),'groups':sorted([list(x) for x in different])})
  # prism returns after OAP before detector
  op=pos[:,-2];od=dire[:,-2];nD=screen.unit(D['normal_design']);tccd=np.divide((np.asarray(D['center_design_mm'])-op)@nD,od@nD,out=np.full(len(op),np.inf),where=np.abs(od@nD)>1e-12);union=np.zeros(len(op),bool)
  for h,fc,en in faces:
   hh=screen.unit(h);fu,fv,_,_=screen.cm.upstream.face_frame(hh,F['main'],F['H']);tf=np.divide((fc-op)@hh,od@hh,out=np.full(len(op),np.inf),where=np.abs(od@hh)>1e-12);hit=op+tf[:,None]*od;x=(hit-fc)@fu;y=(hit-fc)@fv;union|=(weights[:,-2]>0)&(tf>1e-8)&(tf<tccd-1e-8)&(abs(x)<=25)&(abs(y)<=20)
  cases.append({'order':m,'lambda_nm':wl,'native_rays':len(live),'alive_at_CCD':int(live.sum()),'inside_CCD':int((live&inside).sum()),'outside_CCD':int((live&~inside).sum()),'return_prism_rays':int(union.sum()),'unique_core_samples_per_fiber':96,'pupil_points':48,'same_pixel_cross_fiber_or_order_witnesses':witness[:100],'collision_pixel_count':len(witness)})
  np.savez_compressed(OUT/'raw'/f"oap_tilt_{int(ang)}deg_fullcore_m{m:03d}_v1.npz",order=np.full(len(live),m,np.int16),wavelength_nm=np.full(len(live),wl,np.float64),ray_id=np.arange(len(live)),fiber_id=fids,core_unique_index=cid,pupil_id=pid,position_design_mm=pos,direction_design=dire,weight_by_surface=weights,alive_by_surface=weights>0,ccd_uv_mm=uv,pixel_index=np.column_stack([ix,iy]),ccd_inside=inside,boundary_only=np.zeros(len(live),bool))
  print(json.dumps(cases[-1],indent=2),flush=True)
 dump(OUT/'checkpoints'/'tilted_oap_fullcore_checkpoint_v1.json',{'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','candidate':ang,'local_full_core_cases':cases,'limits':'96 area core nodes x 48 pupil samples, three sparse monochromatic conditions; no continuous-band or diffraction/PSF claim'})
 dump(OUT/'checkpoints'/'stage2b_tilted_candidate_index_v1.json',{'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','screen_candidates':screen_results,'chosen_for_fullband_and_local_core':ang,'selection_rule':'lowest held-out max point RMS among point-sampled zero-return candidates','scope':'bounded single OAP pose screen; stop after final archive'})
if __name__=='__main__':main()
