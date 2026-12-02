from pathlib import Path
import sys,json,hashlib,math,time,warnings
import numpy as np
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[4]; OUT=Path(__file__).resolve().parent
REVIEW=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/review'
sys.path.insert(0,str(REVIEW)); import audit_physical_prism_preflight_v1 as shared
s=shared.s; cm=s.cm; up=cm.upstream
P,DP,MAT,MAPPING,IV=up.load_inputs(); F=up.build_frames(MAPPING,DP); D0=cm.candidate_detector(); C1,C2,N400,_=up.prism_pose(P,F,MAT)
BASEIN=up.refract(F['sg'],F['h1'],F['h1'],1.,N400); BASEOUT=up.refract(BASEIN,F['h2'],F['h2'],N400,1.)
OLDOUT=C2.copy(); CORE96=np.load(ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/source_index_v3/order_045_source_index_v3.npz')['core_xy_unique_duv_mm'].astype(float)
CENTERS=np.array([-1.6,-.8,0,.8,1.6]); ORDERS=[44,45,46,66,90,131]; FRACS=np.arange(9,dtype=np.float64)/9.0

def variant(kind,apex=None):
 k=shared.unit(np.cross(F['sg'],F['h1']));faces=[];newref=C2.copy()
 if kind=='single60':
  h1,h2=shared.faces_minimum(F['sg'],k,60.,N400);ins=up.refract(F['sg'],h1,h1,1.,N400);c2=C1+45.*ins;out=up.refract(ins,h2,h2,N400,1.);faces=[(h1,C1,True),(h2,c2,False)];newref=c2
 elif kind in ('double25','double40'):
  faces=[(F['h1'],C1,True),(F['h2'],C2,False)]
  h3,h4=shared.faces_minimum(BASEOUT,k,float(apex),N400);c3=C2+100.*BASEOUT;ins2=up.refract(BASEOUT,h3,h3,1.,N400);c4=c3+45.*ins2;out=up.refract(ins2,h4,h4,N400,1.);faces.extend([(h3,c3,True),(h4,c4,False)]);newref=c4
 else:raise ValueError(kind)
 cam,D,Q=shared.camera_after(cm.camera_design(DP,F,C2,D0),D0,C2,BASEOUT,newref,out)
 return faces,cam,D,Q,out,newref

def mindex(wl_nm):
 w=float(wl_nm)/1000;return math.sqrt(1+sum(a*w*w/(w*w-b) for a,b in zip(MAT['A'],MAT['B_um2'])))
def face_bounds(xyz,normal,center):
 u,v,_,_=up.face_frame(normal,F['main'],F['H']);d=xyz-center;return np.abs(d@u)<=25+1e-8,np.abs(d@v)<=20+1e-8

def segment_event(p0,d0,p1,c,n,main,cross,half):
 den=d0@n;num=(c-p0)@n
 t=np.full(len(den),np.nan);ok=np.abs(den)>1e-12;t[ok]=num[ok]/den[ok]
 length=np.linalg.norm(p1-p0,axis=1);inside=(t>1e-6)&(t<length-1e-5)&ok
 pts=p0+np.nan_to_num(t)[:,None]*d0
 du=(pts-c)@main;dv=(pts-c)@cross
 inside &= (np.abs(du)<=half)&(np.abs(dv)<=half)
 return inside,t,pts,du,dv

def trace_candidate(kind,apex):
 faces,cam,D,Q,out,newref=variant(kind,apex);results=[];allmaps=[];started=time.time();facegeometry=[(c,h) for h,c,_ in faces]
 for order in ORDERS:
  iv=next(x for x in IV if x['m']==order);wls=iv['lo']+(iv['hi']-iv['lo'])*FRACS
  # v3 core sequence is authoritative. Boundary ring is added with zero radiometric weight as a geometric edge check.
  ang=np.arange(16)*2*np.pi/16;edge=np.column_stack([.1*np.cos(ang),.1*np.sin(ang)]);cores=np.vstack([CORE96,edge]);core_ids=np.arange(112,dtype=np.uint16);core_w=np.r_[np.full(96,1/96),np.zeros(16)]
  pupils=s.nodes(2,12,12.5);pids=np.arange(24,dtype=np.int16);angp=np.arange(16)*2*np.pi/16;edgep=np.column_stack([12.5*np.cos(angp),12.5*np.sin(angp)]);pupil=np.vstack([pupils,edgep]);pids=np.r_[pids,np.arange(24,40,dtype=np.int16)];pup_w=np.r_[np.full(24,1/24),np.zeros(16)]
  nf=5*len(cores);npup=len(pupil);physical=np.concatenate([np.column_stack([np.full(len(cores),c),np.zeros(len(cores))])+cores for c in CENTERS]);fields=.1*physical;fields3=np.tile(fields,(len(wls),1))
  model=shared.build(order,P,F,MAT,faces,cam);rays=cm.make_rays(F,D,P,float(wls[0]),pupil,fields3);block=nf*npup;rays.w=np.repeat(wls/1000.,block)
  source_local=np.column_stack([np.asarray(rays.L,float),np.asarray(rays.M,float),np.asarray(rays.N,float)]).copy();source_lmn_design=(F['H']@source_local.T).T.copy()
  if order==90:
   modelpath=OUT/'models'/f'{kind}_order090_model_v2.json';modelpath.parent.mkdir(parents=True,exist_ok=True)
   if modelpath.exists():raise FileExistsError(modelpath)
   modelpath.write_text(json.dumps(model.to_dict(),indent=2,ensure_ascii=False,default=lambda x:float(np.asarray(x)) if np.asarray(x).ndim==0 else np.asarray(x).tolist()),encoding='utf8')
  n=len(rays.i);stagep=[];staged=[];stagei=[];label=['object','echelle']+[f'prism{i+1}_{"entry" if j%2==0 else "exit"}' for i in range(len(faces)) for j in [0]][:0]
  labels=['object','echelle']
  for i in range(len(faces)):labels.append(f'prism{i+1}_face')
  labels += ['OAP','CCD']
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',RuntimeWarning)
   for surf in model.surfaces:
    surf.trace(rays);pos,d=cm.positions_dirs(rays);stagep.append((F['H']@pos.T).T);staged.append((F['H']@d.T).T);stagei.append(np.asarray(rays.i,float).copy())
  pos=np.stack(stagep,axis=1);dire=np.stack(staged,axis=1);inten=np.stack(stagei,axis=1);alive=inten>0
  # Detector plane intersections on every free-space segment before the intended final CCD contact.
  center=np.asarray(D['center_design_mm'],float);normal=shared.unit(D['normal_design']);main=shared.unit(D['main_axis_design']);cross=shared.unit(D['cross_axis_design']);events4096=[];events2048=[];returnhits=[]
  for seg in range(pos.shape[1]-1):
   p0=pos[:,seg];p1=pos[:,seg+1];d0=dire[:,seg]
   if seg<pos.shape[1]-2:
    e,t,pt,du,dv=segment_event(p0,d0,p1,center,normal,main,cross,27.648);events4096.append(e & alive[:,seg] & (np.sum((p1-p0)*d0,axis=1)>1e-7))
    e2,t2,pt2,du2,dv2=segment_event(p0,d0,p1,center,normal,main,cross,13.824);events2048.append(e2 & alive[:,seg] & (np.sum((p1-p0)*d0,axis=1)>1e-7))
   # Any later return crossing through a finite prism face is recorded (expected hit at next surface excluded by strict segment interior).
   for fi,(fh,fc,entry) in enumerate(faces):
    fmain,fv,_,_=up.face_frame(fh,F['main'],F['H']);den=d0@fh;num=(fc-p0)@fh;tt=np.full(n,np.nan);good=np.abs(den)>1e-12;tt[good]=num[good]/den[good];ll=np.linalg.norm(p1-p0,axis=1);crossing=(tt>1e-5)&(tt<ll-1e-5)&good;pp=p0+np.nan_to_num(tt)[:,None]*d0;dd=pp-fc;uu=dd@fmain;vv=dd@fv;crossing&=(np.abs(uu)<=25)&(np.abs(vv)<=20)
    crossing &= alive[:,seg] & (np.sum((p1-p0)*d0,axis=1)>1e-7)
    if np.any(crossing):returnhits.append({'segment':seg,'face':fi,'count':int(crossing.sum()),'ray_rows':np.flatnonzero(crossing)[:32].tolist()})
  obs4096=np.logical_or.reduce(events4096) if events4096 else np.zeros(n,bool);obs2048=np.logical_or.reduce(events2048) if events2048 else np.zeros(n,bool)
  final=pos[:,-1];u,v,ix,iy,inside4096=cm.pixel_indices(final,D,F);D2048=dict(D);D2048.update({'pixels':[2048,2048],'active_side_mm':27.648});_,_,ix2,iy2,inside2048=cm.pixel_indices(final,D2048,F)
  # Ray indexing/weights follow lambda-major, fiber-major, core-major, pupil-minor order.
  li=np.repeat(np.arange(9,dtype=np.uint8),block);fi=np.tile(np.repeat(np.arange(5,dtype=np.int8)+1,len(cores)*npup),9);ci=np.tile(np.repeat(core_ids,npup),45);pi=np.tile(pids,45*len(cores));wavelength_ray=np.repeat(wls,block);weight=np.tile(np.repeat(core_w,npup)*np.tile(pup_w,len(cores)),45)/5.
  # Per-surface Snell and face-aperture loss accounting; ray statuses retained separately.
  losses=[]
  for k,(fh,fc,entry) in enumerate(faces):
   si=2+k;din=dire[:,si-1];wl=wavelength_ray/1000.;nlam=np.sqrt(1+sum(a*wl*wl/(wl*wl-b) for a,b in zip(MAT['A'],MAT['B_um2'])));n1=np.ones(n) if entry else nlam;n2=nlam if entry else np.ones(n);cos=din@fh;tangent=(din-cos[:,None]*fh[None,:])*(n1/n2)[:,None];rad=1-np.sum(tangent*tangent,axis=1);before=alive[:,si-1];after=alive[:,si];tir=before&(rad < -2e-12);badnormal=before&(cos<=0);outsideU,outsideV=face_bounds(pos[:,si],fh,fc);clip=before&(~outsideU|~outsideV);losses.append({'face_index':si,'entry':bool(entry),'newly_lost':int(np.sum(before&~after)),'tir_incoming_live':int(tir.sum()),'backward_normal_incoming':int(badnormal.sum()),'face_aperture_clip':int(clip.sum()),'min_snell_radicand_incoming':float(np.min(rad[before])) if np.any(before) else None})
  # CCD obscures any free-space segment crossing the active square before the detector sequence reaches it.
  core_weight=weight/9.0
  weighted_obstruction_4096=float(np.sum(core_weight*obs4096));weighted_obstruction_2048=float(np.sum(core_weight*obs2048));weighted_detected_4096=float(np.sum(core_weight*(alive[:,-1]&inside4096&~obs4096)))
  # group/pixel occupancy for this sparse subset of all orders; distinct wavelength samples are unioned within each fiber/order.
  group=((fi.astype(np.int64)-1)*88+(order-44));pix=ix.astype(np.int64)+4096*iy.astype(np.int64);ok=alive[:,-1]&inside4096&~obs4096;keys=np.unique(pix[ok]*440+group[ok]);allmaps.append((keys,order,wls))
  # Save actual float64 native trace states and source-to-array indexing. No optical result is inferred from pixel bins alone.
  outpath=OUT/'raw'/f'{kind}_m{order:03d}_native_v2.npz'
  if outpath.exists():raise FileExistsError(outpath)
  np.savez_compressed(outpath,ray_id=np.arange(n,dtype=np.uint32),lambda_index=li,wavelengths_nm=wls.astype(np.float64),ray_wavelength_nm=wavelength_ray.astype(np.float64),fiber_id=fi,core_index=ci,core_boundary_only=(ci>=96),pupil_index=pi,fiber_center_du_physical_mm=np.tile(np.repeat(np.repeat(CENTERS,len(cores)),npup),9),core_xy_source_mm=np.tile(np.repeat(cores,npup,axis=0),(45,1)),source_field_scaled_duv_mm=np.tile(np.repeat(fields.reshape(5,len(cores),2).reshape(-1,2),npup,axis=0),(9,1)),source_lmn_design=source_lmn_design,conditional_ray_weight=weight,stage_labels=np.asarray(labels),stage_position_design_mm=pos,stage_direction_design_lmn=dire,stage_intensity=inten,stage_alive=alive,snell_loss_by_face=np.stack([(alive[:,1+k] & (~alive[:,2+k])) for k in range(len(faces))],axis=1),ccd_uv_mm=np.column_stack([u,v]),ccd_ix4096=ix,ccd_iy4096=iy,ccd_inside4096=inside4096,ccd_ix2048=ix2,ccd_iy2048=iy2,ccd_inside2048=inside2048,unexpected_ccd_intersection4096=obs4096,unexpected_ccd_intersection2048=obs2048)
  results.append({'candidate':kind,'order':order,'wavelength_range_sampled_nm':[float(wls.min()),float(wls.max())],'wavelength_count':len(wls),'rays':n,'survival_by_surface':[float(np.mean(x)) for x in alive.T],'prism_losses':losses,'finite_ccd_obstruction4096_rays':int(obs4096.sum()),'finite_ccd_obstruction4096_weighted_conditional_fraction':weighted_obstruction_4096,'finite_ccd_obstruction2048_rays':int(obs2048.sum()),'finite_ccd_obstruction2048_weighted_conditional_fraction':weighted_obstruction_2048,'native_to_4096_valid_after_obstruction':int(np.sum(alive[:,-1]&inside4096&~obs4096)),'native_to_2048_valid_after_obstruction':int(np.sum(alive[:,-2]&inside2048&~obs2048)),'valid_weighted_fraction_4096_conditional_mean_over_nine_wavelengths':weighted_detected_4096,'unexpected_prism_reintersection':returnhits,'ccd_uv_bounds_all_rays':[float(u.min()),float(u.max()),float(v.min()),float(v.max())],'raw_path':outpath.relative_to(ROOT).as_posix(),'raw_sha256':hashlib.sha256(outpath.read_bytes()).hexdigest(),'raw_size_bytes':outpath.stat().st_size})
  print(json.dumps({'candidate':kind,'order':order,'rays':n,'obstruct4096':int(obs4096.sum()),'obstruct2048':int(obs2048.sum()),'prism_loss':[x['newly_lost'] for x in losses]},ensure_ascii=False),flush=True)
 # Collisions only among the sparse selected fiber/order bands; no claim for the missing orders.
 keyarr=np.unique(np.concatenate([x[0] for x in allmaps]));pix=keyarr//440;groups=keyarr%440;starts=np.r_[0,np.flatnonzero(pix[1:]!=pix[:-1])+1];ends=np.r_[starts[1:],len(keyarr)];pairs={};witness=[]
 for a,b in zip(starts,ends):
  ids=groups[a:b]
  if len(ids)>1:
   for i in range(len(ids)):
    for j in range(i+1,len(ids)):
     q=(int(ids[i]),int(ids[j]));pairs[q]=pairs.get(q,0)+1
   if len(witness)<32:witness.append({'pixel':int(pix[a]),'groups':ids.astype(int).tolist()})
 pair_rows=[{'fiber_a':a//88+1,'order_a':a%88+44,'fiber_b':b//88+1,'order_b':b%88+44,'shared_pixels':cnt} for (a,b),cnt in sorted(pairs.items(),key=lambda kv:-kv[1])]
 summary={'task_id':CONFIG['task_id'],'candidate':kind,'second_apex_deg':apex,'scope':'Native 5-fiber ray trace at 6 representative orders and 9 half-open FSR nodes/order; not full 88-order validation. Includes finite 4096/2048 CCD segment obstruction and prism-face reintersections.','orders':ORDERS,'nodes_per_order':9,'rays':sum(x['rays'] for x in results),'elapsed_seconds':time.time()-started,'frozen_prism_faces':[{'normal_design':h.tolist(),'center_design_mm':c.tolist(),'entry':entry,'clear_mm':[50,40]} for h,c,entry in faces],'camera_pose_rotation':Q.tolist(),'reference_output_400nm':out.tolist(),'obstruction_summary':{'ray_event_records':sum(x['finite_ccd_obstruction4096_rays'] for x in results),'fraction_input_weighted_conditional_mean_over_nine_wavelengths':float(np.mean([x['finite_ccd_obstruction4096_weighted_conditional_fraction'] for x in results])),'2048_ray_event_records':sum(x['finite_ccd_obstruction2048_rays'] for x in results)},'sampled_fiber_order_pixel_pairs_overlapping':len(pair_rows),'sampled_pixel_overlap_pairs':pair_rows,'sampled_overlap_pixel_witnesses':witness,'rows':results,'limitations':['Only six orders sampled; not all 440 fiber/order bands.','Preflight core/perimeter and pupil/perimeter samples are finite; geometric weights exclude added boundary-only guard rays.','Prism sidewalls, mounts, coatings, wavefront, diffraction, PSF and resolution are not modeled.','CCD/prism collisions are geometric segment checks against physical finite planes; no nonsequential path is solved after first obstruction.']}
 outpath=OUT/'checkpoints'/f'{kind}_native_screen_v2.json';outpath.write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8');return summary

def main():
 global CONFIG
 from threadpoolctl import threadpool_limits
 cfg=json.loads((OUT/'effective_config_v2.json').read_text(encoding='utf8'));CONFIG=cfg
 # Input mapping and source-index binding are fixed and hashed in active config.
 for key,rel in cfg['source_paths'].items():
  actual=hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()
  if actual!=cfg['frozen_inputs_sha256'][key]:raise RuntimeError(f'source hash mismatch: {key}')
 allres=[]
 with threadpool_limits(limits=4):
  for kind,apex in [('double25',25.),('double40',40.)]:
   result=trace_candidate(kind,apex);allres.append(result)
   print(json.dumps({'candidate':kind,'summary':str(OUT/'checkpoints'/f'{kind}_native_screen_v2.json'),'rays':result['rays'],'obstruction':result['obstruction_summary'],'overlap_pairs':result['sampled_fiber_order_pixel_pairs_overlapping']},indent=2),flush=True)
 combined={'task_id':cfg['task_id'],'stage':'candidate_native_preflight','candidates':allres,'full_core_candidates_run':0,'next_gate':'Only promote geometries with no early CCD blocker and lower sampled cross-fiber/order occupancy; otherwise adjust physical layout or stop with failure evidence.'}
 p=OUT/'checkpoints'/'native_preflight_combined.json';p.write_text(json.dumps(combined,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':main()