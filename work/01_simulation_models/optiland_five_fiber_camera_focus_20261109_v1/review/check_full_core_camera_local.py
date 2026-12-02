from pathlib import Path
import json,sys,itertools,hashlib,warnings,numpy as np
from scipy.spatial.transform import Rotation
R=Path(__file__).resolve().parent;ROOT=R.parents[3];sys.path.insert(0,str(R));import screen_native_camera_family_v1 as s

def append_CCD(model,F,D):
 axes=np.column_stack([D['main_axis_design'],D['cross_axis_design'],D['normal_design']]);axes[:,1]*=1 if np.linalg.det(axes)>0 else -1;rot=F['H'].T@axes;e=Rotation.from_matrix(rot).as_euler('xyz');c=F['H'].T@D['center_design_mm'];nx,ny=D['pixels'];hx=nx*D['pixel_um']/2000;hy=ny*D['pixel_um']/2000
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(c[0]),y=float(c[1]),z=float(c[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material='air',aperture=s.up.RectangularAperture(-hx,hx,-hy,hy))

def unexpected(p,d,a,F,faces,D):
 ns=p.shape[1];planes=[]
 for si,(h,c,en) in enumerate(faces,2):
  u,v,_,_=s.up.face_frame(h,F['main'],F['H']);planes.append((si,h,c,u,v,25.,20.,'prism'))
 nx,ny=D['pixels'];planes.append((ns-1,np.array(D['normal_design']),np.array(D['center_design_mm']),np.array(D['main_axis_design']),np.array(D['cross_axis_design']),nx*.0135/2,ny*.0135/2,'CCD'));blocked=np.zeros(len(p),bool);events=[]
 for seg in range(ns-1):
  length=np.sum((p[:,seg+1]-p[:,seg])*d[:,seg],axis=1)
  for si,h,c,u,v,hx,hy,label in planes:
   if si in [seg,seg+1]:continue
   den=d[:,seg]@h;tt=np.divide((c-p[:,seg])@h,den,out=np.full(len(p),np.inf),where=abs(den)>1e-12);xy=p[:,seg]+tt[:,None]*d[:,seg]-c;flag=a[:,seg]&(tt>1e-6)&(tt<length-1e-6)&(abs(xy@u)<=hx)&(abs(xy@v)<=hy)
   if np.any(flag):events.append({'segment':seg,'face':si,'label':label,'count':int(flag.sum())});blocked|=flag
 return blocked,events

def main():
 cfg=json.loads((s.OLD/'stage2a/effective_config_v2.json').read_text());faces=[(np.array(q['normal_design']),np.array(q['center_design_mm']),q['entry_to_caf2']) for q in cfg['actual_native_geometry']['single60']['faces']];family=json.loads((R/'native_camera_family_screen_v4.json').read_text());cam=next(q['config'] for q in family['results'] if q['candidate']=='f450_off50_d350');cam={k:(np.array(v,float) if k in ['axis','ex','ey','vertex_design_mm','patch_center_design_mm'] else v) for k,v in cam.items()};D=next(q['physical_plane'] for q in json.loads((R/'camera_family_rect_path_screen_v3.json').read_text())['rows'] if q['candidate']=='f450_off50_d350');cam['detector']=D;P,Dp,mat,mapping,iv=s.up.load_inputs();F=s.up.build_frames(mapping,Dp);az=np.arange(16)*2*np.pi/16;core=np.vstack([s.shared.s.nodes(4,24,.1),.1*np.column_stack([np.cos(az),np.sin(az)])]);pupil=np.vstack([s.shared.s.nodes(4,24,12.5),12.5*np.column_stack([np.cos(az),np.sin(az)])]);nc,npup=len(core),len(pupil);reports=[]
 for pitch in [.8,1.6]:
  cache={};groups={};raws=[];centers=np.column_stack([np.arange(-2,3)*pitch,np.zeros(5)]);fields=(centers[:,None]+core[None])*.1
  for m,q in [(44,.1),(45,.1),(131,.5)]:
   b=next(x for x in iv if x['m']==m);wl=b['lo']+q*(b['hi']-b['lo']);model=s.build(m,P,F,mat,faces,cam);append_CCD(model,F,D);r=s.cm.make_rays(F,D,P,wl,pupil,fields.reshape(-1,2));src=(F['H']@np.column_stack([r.L,r.M,r.N]).T).T;sp=[];sd=[];sa=[]
   with warnings.catch_warnings():
    warnings.simplefilter('ignore',RuntimeWarning)
    for surf in model.surfaces:
     surf.trace(r);p,d=s.cm.positions_dirs(r);sp.append((F['H']@p.T).T);sd.append((F['H']@d.T).T);sa.append(np.asarray(r.i)>0)
   pos=np.stack(sp,axis=1);dire=np.stack(sd,axis=1);alive=np.stack(sa,axis=1);n=len(pos);rid=np.arange(n);fi=rid//(nc*npup);ci=(rid//npup)%nc;pi=rid%npup;weight=((ci<96)&(pi<96)).astype(float)/(5*96*96);blocked,events=unexpected(pos,dire,alive,F,faces,D);u,v,ix,iy,inside=s.cm.pixel_indices(pos[:,-1],D,F);pix=ix.astype(np.int64)+D['pixels'][0]*iy;valid=alive[:,-1]&inside&~blocked&(weight>0);path=R/f'core_check_p{str(pitch).replace(".","p")}_m{m:03d}.npz';np.savez_compressed(path,ray_id=rid,order=np.full(n,m),wavelength_nm=np.full(n,wl),fiber_id=fi+1,core_index=ci,pupil_index=pi,core_boundary_only=ci>=96,pupil_boundary_only=pi>=96,core_unique_duv_mm=core,pupil_unique_xy_mm=pupil,physical_centers_duv_mm=centers,source_scaled_unique_duv_mm=fields,source_direction_design=src,conditional_weight=weight,native_position_design_mm=pos,native_direction_design=dire,native_alive=alive,ccd_uv_mm=np.column_stack([u,v]),ccd_ix=ix,ccd_iy=iy,ccd_inside=inside,unexpected_plane_blocker=blocked)
   for f in range(5):groups[(f+1,m)]=np.unique(pix[valid&(fi==f)])
   cache[m]=(path,pos,dire,alive,fi,ci,pi,weight,pix,valid,wl,fields);raws.append({'order':m,'lambda_nm':wl,'rays':n,'conditional_detected_fraction':float(np.sum(weight*valid)),'conditional_native_alive_by_surface':[float(np.sum(weight*alive[:,k])) for k in range(alive.shape[1])],'unexpected_plane_events':events,'unexpected_plane_positive_weight_fraction':float(np.sum(weight*blocked)),'raw':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()});print('native',pitch,m,n,flush=True)
  pairs=[];witness=None
  for ga,gb in itertools.combinations(groups,2):
   common=np.intersect1d(groups[ga],groups[gb])
   if len(common):
    pairs.append({'a':list(ga),'b':list(gb),'sampled_shared_pixels':len(common)})
    if witness is None:
     pp=int(common[len(common)//2]);rr=[]
     for f,m in [ga,gb]:
      path,pos,dire,alive,fi,ci,pi,weight,pix,valid,wl,fields=cache[m];i=int(np.flatnonzero(valid&(fi==f-1)&(pix==pp))[0]);uv=s.cm.pixel_indices(pos[i:i+1,-1],D,F);rr.append({'order':m,'lambda_nm':wl,'fiber_id':f,'ray_id':i,'core_index':int(ci[i]),'pupil_index':int(pi[i]),'source_image_duv_mm':fields[f-1,ci[i]].tolist(),'ccd_uv_mm':[float(uv[0][0]),float(uv[1][0])],'raw':path.name})
     witness={'ix':pp%D['pixels'][0],'iy':pp//D['pixels'][0],'rays':rr}
  reports.append({'pitch_mm':pitch,'native_rays':sum(q['rays'] for q in raws),'sampled_full_core_collision_group_pairs':len(pairs),'pairs':pairs,'witness':witness,'rows':raws})
 out={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','scope':'Independent actual native OAP+rectangular CCD, entire200um circular-core samples, only three monochromatic order/FSR conditions and two physical pitches. Positive conditional-weight collisions are constructive failures for these parameters, no continuous-band/converged performance. M=.1, true fiber inputs preserved.','camera':{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items()},'CCD':D,'reports':reports};(R/'full_core_camera_local_check.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps({'reports':[{k:v for k,v in q.items() if k not in ['pairs','rows']} for q in reports]},indent=2))
if __name__=='__main__':main()
