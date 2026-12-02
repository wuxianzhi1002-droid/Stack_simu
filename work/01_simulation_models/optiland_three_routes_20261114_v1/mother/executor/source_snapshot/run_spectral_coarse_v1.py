import sys,json,math,time,hashlib,warnings,csv
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(HERE))
import build_entrance_native_v1 as N
def disk(nr,na,r):
 return np.asarray([(r*math.sqrt((i+.5)/nr)*math.cos(2*math.pi*j/na),r*math.sqrt((i+.5)/nr)*math.sin(2*math.pi*j/na)) for i in range(nr) for j in range(na)],float)
def make_scene(ctx,cnr=4,cna=8,mnr=2,mna=24):
 core=disk(cnr,cna,.1);mirrorxy=disk(mnr,mna,12.5);mirrorxy[:,0]+=25.;ncore=len(core);nm=len(mirrorxy);Nray=5*ncore*nm
 th=math.radians(-15.);rot=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]])
 src=[];fid=[];cid=[];mid=[];target=[];targetq=[]
 centers=np.array([-1.6,-.8,0.,.8,1.6])
 for f in range(1,6):
  for ic,xy in enumerate(core):
   uv=rot@(np.array([centers[f-1],0.])+xy);S=ctx['source_center_design']+uv[0]*ctx['source_ex_design']+uv[1]*ctx['source_ey_design']
   for im,xy_m in enumerate(mirrorxy):
    x,y=xy_m;z=(x*x+y*y)/(4*ctx['f']);q=np.array([x,y,z]);hit=ctx['vertex_design']+ctx['B']@q
    src.append(S);fid.append(f);cid.append(ic);mid.append(im);target.append(hit);targetq.append(q)
 src=np.asarray(src);target=np.asarray(target);targetq=np.asarray(targetq);fid=np.asarray(fid,np.int8);cid=np.asarray(cid,np.int16);mid=np.asarray(mid,np.int16)
 vec=target-src;r=np.linalg.norm(vec,axis=1);k=vec/r[:,None];cos=k@ctx['source_normal_design'];qx=k@ctx['source_ex_design'];qy=k@ctx['source_ey_design'];q2=qx*qx+qy*qy;insideNA=(cos>0)&(q2<=.22**2+1e-13)
 n_unscaled=np.column_stack([-targetq[:,0]/(2*ctx['f']),-targetq[:,1]/(2*ctx['f']),np.ones(Nray)])
 source_minus_hit=(ctx['B'].T@(src-target).T).T
 area=math.pi*12.5**2
 w=np.maximum(cos,0)*np.abs(np.sum(n_unscaled*source_minus_hit,axis=1))/(r**3)*area/(math.pi*.22**2*ncore*nm)
 w*=insideNA
 front=N.trace_front(ctx,src,k)
 oap=front['accepted']
 # Segment collisions with finite prism rectangles.
 def prism_segment_mask(A,B):
  seg=B-A;block=np.zeros(len(A),bool);counts=[]
  for hn,c,entry in ctx['faces']:
   hn=N.unit(hn);fu,fv,_,_=N.cm.upstream.face_frame(hn,ctx['F']['main'],ctx['H']);den=seg@hn;tt=np.divide((c-A)@hn,den,out=np.full(len(A),np.inf),where=np.abs(den)>1e-14);hh=A+tt[:,None]*seg;uv=np.column_stack(((hh-c)@fu,(hh-c)@fv));hit=(tt>1e-9)&(tt<1-1e-9)&(np.abs(uv[:,0])<=25)&(np.abs(uv[:,1])<=20);counts.append(int(hit.sum()));block|=hit
  return block,counts
 source_prism,c0=prism_segment_mask(src,front['mirror_hit_design_mm'])
 d=front['mirror_output_direction_design'];p=front['mirror_hit_design_mm'];den=d@ctx['si'];taxis=np.divide(-p@ctx['si'],den,out=np.full(len(d),np.nan),where=np.abs(den)>1e-14);gaxis=p+taxis[:,None]*d
 axis_forward=taxis>0
 post_prism_axis,c1=prism_segment_mask(p,gaxis)
 # Exact finite grating plane hit for independent source path and early-CCD geometry.
 gn=N.unit(ctx['F']['N']);tg=np.divide(-p@gn,d@gn,out=np.full(len(d),np.nan),where=np.abs(d@gn)>1e-14);gactual=p+tg[:,None]*d;actual_forward=tg>0
 post_prism_actual,c2=prism_segment_mask(p,gactual)
 # CCD plane intersection before the expected grating, if within the original detector rectangle.
 D=ctx['detector'];cn=N.unit(D['normal_design']);cc=np.asarray(D['center_design_mm']);det=np.divide((cc-p)@cn,d@cn,out=np.full(len(d),np.inf),where=np.abs(d@cn)>1e-14);phit=p+det[:,None]*d;um=(phit-cc)@N.unit(D['main_axis_design']);vm=(phit-cc)@N.unit(D['cross_axis_design']);half=np.array(D['pixels'])*D['pixel_um']/2000.;earlyccd=(det>1e-9)&(det<tg-1e-9)&(np.abs(um)<=half[0])&(np.abs(vm)<=half[1])
 # Reflected beam crossing the complete physical 400um fiber/cladding disks.
 srcn=ctx['source_normal_design'];tf=np.divide((ctx['source_center_design']-p)@srcn,d@srcn,out=np.full(len(d),np.inf),where=np.abs(d@srcn)>1e-14);fh=p+tf[:,None]*d;du=(fh-ctx['source_center_design'])@ctx['source_ex_design'];dv=(fh-ctx['source_center_design'])@ctx['source_ey_design'];centUV=np.column_stack([centers,np.zeros(5)])@rot.T;fiberblock=np.zeros(len(d),bool)
 for uv in centUV:fiberblock|=(tf>1e-9)&(tf<taxis-1e-9)&(((du-uv[0])**2+(dv-uv[1])**2)<=.2**2)
 # Structural/route-invalid rays are not reintroduced at the grating.
 invalid=source_prism|post_prism_axis|post_prism_actual|earlyccd|fiberblock|(~axis_forward)|(~actual_forward)
 frontweight=w*oap;usable=frontweight*(~invalid)
 reason=np.full(len(w),'usable',dtype='U40');reason[~insideNA]='outside_full_NA';reason[insideNA&~oap]='native_OAP_or_aperture_loss';reason[oap&source_prism]='prism_face_before_OAP';reason[oap&~source_prism&post_prism_axis]='prism_face_OAP_to_axis_plane';reason[oap&~source_prism&~post_prism_axis&post_prism_actual]='prism_face_before_actual_grating';reason[oap&earlyccd]='early_CCD_intersection';reason[oap&fiberblock]='400um_fiber_facet_obstruction'
 return {'core_uv_mm':np.repeat(core,nm,axis=0)[np.tile(np.repeat(np.arange(5),ncore*nm),1)[:Nray]] if False else None,'source_position_design_mm':src,'source_direction_design':k,'mirror_target_design_mm':target,'mirror_hit_design_mm':front['mirror_hit_design_mm'],'mirror_hit_parent_xyz_mm':front['mirror_hit_parent_xyz_mm'],'mirror_output_direction_design':d,'full_NA_direction_q':np.column_stack([qx,qy]),'fiber_id':fid,'core_id':cid,'mirror_id':mid,'input_weight_full_source':w,'native_mirror_accepted':oap,'weight_after_oap':frontweight,'weight_after_checked_front_obstructions':usable,'source_prism_mask':source_prism,'post_prism_axis_mask':post_prism_axis,'post_prism_actual_grating_mask':post_prism_actual,'early_CCD_mask':earlyccd,'fiber_facet_obstruction_mask':fiberblock,'invalid_before_grating':invalid,'loss_reason':reason,'collision_counts':{'source_to_oap_by_prism_face':c0,'oap_to_axis_reference_by_prism_face':c1,'oap_to_actual_grating_by_prism_face':c2,'source_to_oap_any':int(source_prism.sum()),'oap_to_axis_any':int(post_prism_axis.sum()),'oap_to_actual_grating_any':int(post_prism_actual.sum()),'early_CCD_before_grating':int(earlyccd.sum()),'fiber_facet_obstructions':int(fiberblock.sum())}}
def save_scene(ctx,scene,name,cnr,cna,mnr,mna):
 # Reshape source core coordinates and mirror sample IDs for exact population reconstruction.
 scene['core_uv_mm']=np.asarray([disk(cnr,cna,.1)[i] for i in scene['core_id']],float)
 scene['mirror_xy_projected_mm']=np.asarray([[disk(mnr,mna,12.5)[i,0]+25.,disk(mnr,mna,12.5)[i,1]] for i in scene['mirror_id']],float)
 scene['wavelength_nm']=np.full(len(scene['fiber_id']),400.,dtype=np.float64)
 p=HERE/'raw'/name;np.savez_compressed(p,**{k:v for k,v in scene.items() if k!='collision_counts'})
 return p
def direct_scene_trace(ctx,scene,wavelength_nm,order):
 H=ctx['H'];src=scene['source_position_design_mm'];d=scene['source_direction_design'];p=scene['mirror_hit_design_mm'];dout=scene['mirror_output_direction_design'];w0=scene['weight_after_checked_front_obstructions']
 model=N.screen.build_model(ctx['P'],ctx['F'],ctx['mat'],int(order),ctx['faces'],ctx['camera'],ctx['detector']);N.screen.add_detector(model,ctx['F'],ctx['detector'])
 po=(H.T@p.T).T;do=(H.T@dout.T).T
 from optiland.rays import RealRays
 r=RealRays(x=po[:,0],y=po[:,1],z=po[:,2],L=do[:,0],M=do[:,1],N=do[:,2],intensity=w0.copy(),wavelength=np.full(len(w0),wavelength_nm/1000.))
 positions=[p.copy()];directions=[dout.copy()];weights=[np.asarray(r.i,float).copy()];early_mask=np.zeros(len(w0),bool);return_mask=np.zeros(len(w0),bool);front_oap_mask=np.zeros(len(w0),bool)
 # Save exact front reference coordinates. The model object surface is a dummy; start at the native grating.
 prev_p=p.copy();prev_d=dout.copy()
 CCD=ctx['detector'];cc=np.asarray(CCD['center_design_mm']);cn=N.unit(CCD['normal_design']);cu=N.unit(CCD['main_axis_design']);cv=N.unit(CCD['cross_axis_design']);hh=np.array(CCD['pixels'])*CCD['pixel_um']/2000.
 for si,surface in enumerate(model.surfaces[1:],start=1):
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',RuntimeWarning);surface.trace(r)
  nowp=(H@np.column_stack([r.x,r.y,r.z]).T).T;nowd=N.unit((H@np.column_stack([r.L,r.M,r.N]).T).T);noww=np.asarray(r.i,float).copy()
  seg=nowp-prev_p;seglen=np.linalg.norm(seg,axis=1);tccd=np.divide((cc-prev_p)@cn,seg@cn,out=np.full(len(seg),np.inf),where=np.abs(seg@cn)>1e-14);ch=prev_p+tccd[:,None]*seg;uu=(ch-cc)@cu;vv=(ch-cc)@cv;early=(weights[-1]>0)&(tccd>1e-9)&(tccd<1-1e-9)&(np.abs(uu)<=hh[0])&(np.abs(vv)<=hh[1]);early_mask|=early
  # Post-camera return path may cross either unchanged prism face before CCD.
  if si==5:
   prism_return=np.zeros(len(seg),bool)
   for hn,fc,entry in ctx['faces']:
    hn=N.unit(hn);fu,fv,_,_=N.cm.upstream.face_frame(hn,ctx['F']['main'],H);tt=np.divide((fc-prev_p)@hn,seg@hn,out=np.full(len(seg),np.inf),where=np.abs(seg@hn)>1e-14);pt=prev_p+tt[:,None]*seg;uv=np.column_stack([(pt-fc)@fu,(pt-fc)@fv]);prism_return|=(tt>1e-9)&(tt<1-1e-9)&(np.abs(uv[:,0])<=25)&(np.abs(uv[:,1])<=20)
   return_mask=prism_return
  # Check the downstream path for a physical intersection with the new entrance OAP.
  if si>=1:
   B=ctx['B'];loc=(B.T@(prev_p-ctx['vertex_design']).T).T;dl=(B.T@seg.T).T
   # Substitute line in parent paraboloid z=(x^2+y^2)/(4f); solve the quadratic.
   A=-(dl[:,0]**2+dl[:,1]**2)/(4*ctx['f']);Bb=dl[:,2]-(loc[:,0]*dl[:,0]+loc[:,1]*dl[:,1])/(2*ctx['f']);C=loc[:,2]-(loc[:,0]**2+loc[:,1]**2)/(4*ctx['f']);disc=Bb*Bb-4*A*C
   valid=disc>=0;root=np.full(len(seg),np.nan);sq=np.sqrt(np.maximum(disc,0));r1=np.divide(-Bb-sq,2*A,out=np.full(len(seg),np.nan),where=np.abs(A)>1e-14);r2=np.divide(-Bb+sq,2*A,out=np.full(len(seg),np.nan),where=np.abs(A)>1e-14);root=np.where((r1>1e-8)&(r1<1-1e-8),r1,np.where((r2>1e-8)&(r2<1-1e-8),r2,np.nan));ix=loc[:,0]+root*dl[:,0];iy=loc[:,1]+root*dl[:,1];hit_oap=np.isfinite(root)&(((ix-25.)**2+iy**2)<=12.5**2);front_oap_mask|=hit_oap
  kill=early| (return_mask if si==5 else False) | front_oap_mask
  if np.any(kill):r.i[kill]=0.;noww=np.asarray(r.i,float).copy()
  positions.append(nowp);directions.append(nowd);weights.append(noww);prev_p=nowp;prev_d=nowd
 return {'position_design_mm':np.stack(positions,axis=1),'direction_design':np.stack(directions,axis=1),'weight_by_surface':np.stack(weights,axis=1),'early_CCD_intersection':early_mask,'return_prism_intersection':return_mask,'entrance_OAP_return_intersection':front_oap_mask,'wavelength_nm':float(wavelength_nm),'order':int(order)}
def lambda_nodes(ctx,m):
 b=next(x for x in ctx['intervals'] if int(x['m'])==int(m));lo=float(b['lo']);hi=float(b['hi']);return np.array([lo,.5*(lo+hi),np.nextafter(hi,lo)],dtype=np.float64)
def order_run(ctx,scene,m,tag='order'):
 waves=lambda_nodes(ctx,m);arr=[];t=time.time()
 for wl in waves:
  arr.append(direct_scene_trace(ctx,scene,float(wl),m))
 raw={'task_id':np.asarray('TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01'),'order':np.asarray(m),'wavelength_nm':waves,'fiber_id':scene['fiber_id'],'core_id':scene['core_id'],'mirror_id':scene['mirror_id'],'source_position_design_mm':scene['source_position_design_mm'],'source_direction_design':scene['source_direction_design'],'mirror_hit_design_mm':scene['mirror_hit_design_mm'],'mirror_output_direction_design':scene['mirror_output_direction_design'],'input_weight_full_source':scene['input_weight_full_source'],'weight_after_oap':scene['weight_after_oap'],'weight_after_checked_front_obstructions':scene['weight_after_checked_front_obstructions'],'position_design_mm':np.stack([x['position_design_mm'] for x in arr]),'direction_design':np.stack([x['direction_design'] for x in arr]),'weight_by_surface':np.stack([x['weight_by_surface'] for x in arr]),'early_CCD_intersection':np.stack([x['early_CCD_intersection'] for x in arr]),'return_prism_intersection':np.stack([x['return_prism_intersection'] for x in arr]),'entrance_OAP_return_intersection':np.stack([x['entrance_OAP_return_intersection'] for x in arr])}
 path=HERE/'raw'/f'downstream_{tag}_m{m:03d}_3wl_v1.npz';np.savez_compressed(path,**raw)
 return {'order':m,'wavelength_nodes_nm':waves.tolist(),'file':path.name,'rays_per_wavelength':len(scene['fiber_id']),'native_ray_histories':3*len(scene['fiber_id']),'seconds':time.time()-t,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'records':arr}
def rows_for_run(run,scene):
 weights=scene['weight_after_checked_front_obstructions'];fir=scene['fiber_id'];rows=[]
 labels=['entrance_OAP_after_prefilter','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD']
 for li,rec in enumerate(run['records']):
  sw=rec['weight_by_surface']
  for f in range(1,6):
   sel=fir==f;front=float(scene['weight_after_oap'][sel].sum());usable=float(weights[sel].sum())
   for si,lbl in enumerate(labels):
    rows.append({'order':run['order'],'lambda_index':li,'lambda_nm':float(run['wavelength_nodes_nm'][li]),'fiber_id':f,'surface':lbl,'source_full_NA_input_fraction':1.0,'oap_mirror_fraction':front,'after_front_intersection_fraction':usable,'surface_weight_full_source_fraction':float(sw[sel,si].sum()),'conditional_to_oap_mirror':float(sw[sel,si].sum()/front) if front else 0.,'conditional_to_valid_front':float(sw[sel,si].sum()/usable) if usable else 0.,'positive_rays':int(np.sum(sw[sel,si]>0))})
 return rows
def write_tables(rows):
 p=HERE/'results_per_surface_power_v1.csv'
 with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--pilots',action='store_true');ap.add_argument('--all-orders',action='store_true');a=ap.parse_args();ctx=N.make_context()
 with threadpool_limits(limits=4):
  scene=make_scene(ctx);sp=save_scene(ctx,scene,'entrance_scene_core32_mirror48_v1.npz',4,8,2,24)
  N.dump(HERE/'checkpoints'/'scene32_checkpoint_v1.json',{'status':'COMPLETE','rays':len(scene['fiber_id']),'per_fiber_input_weight_sum':{str(f):float(scene['input_weight_full_source'][scene['fiber_id']==f].sum()) for f in range(1,6)},'per_fiber_oap_weight':{str(f):float(scene['weight_after_oap'][scene['fiber_id']==f].sum()) for f in range(1,6)},'per_fiber_valid_after_front_block':{str(f):float(scene['weight_after_checked_front_obstructions'][scene['fiber_id']==f].sum()) for f in range(1,6)},'collision_counts':scene['collision_counts'],'scene_raw':sp.name,'sha256':hashlib.sha256(sp.read_bytes()).hexdigest()})
  if a.pilots:
   for tag,m,wl in [('m131_200',131,200.),('m65_400',65,400.),('m44_599p9',44,599.9),('m44_588p241733770277',44,588.241733770277)]:
    rec=direct_scene_trace(ctx,scene,m and wl,m) if False else direct_scene_trace(ctx,scene,wl,m)
    p=HERE/'raw'/f'pilot_{tag}_v1.npz';np.savez_compressed(p,task_id=np.asarray('TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01'),order=m,wavelength_nm=np.float64(wl),fiber_id=scene['fiber_id'],core_id=scene['core_id'],mirror_id=scene['mirror_id'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],input_weight_full_source=scene['input_weight_full_source'],weight_after_oap=scene['weight_after_oap'],weight_after_checked_front_obstructions=scene['weight_after_checked_front_obstructions'],position_design_mm=rec['position_design_mm'],direction_design=rec['direction_design'],weight_by_surface=rec['weight_by_surface'],early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'])
    print(json.dumps({'event':'pilot_complete','order':m,'lambda_nm':wl,'valid_input_fraction':float(scene['weight_after_checked_front_obstructions'].sum()),'ccd_fraction_full_source':float(rec['weight_by_surface'][:,-1].sum()),'file':p.name}),flush=True)
  if a.all_orders:
   rows=[];manifest=[];orders=[int(x['m']) for x in ctx['intervals']]
   for i,m in enumerate(orders,1):
    cp=HERE/'checkpoints'/f'downstream_m{m:03d}_checkpoint_v1.json';out=HERE/'raw'/f'downstream_order_m{m:03d}_3wl_v1.npz'
    if cp.exists() and out.exists():
     old=json.loads(cp.read_text(encoding='utf8'));h=hashlib.sha256(out.read_bytes()).hexdigest()
     if old.get('sha256')==h: manifest.append(old);continue
    q=order_run(ctx,scene,m,'order');rows.extend(rows_for_run(q,scene));summary={k:q[k] for k in ['order','wavelength_nodes_nm','file','rays_per_wavelength','native_ray_histories','seconds','sha256']};summary['task_id']='TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01';summary['status']='COMPLETE';N.dump(cp,summary);manifest.append(summary)
    print(json.dumps({'event':'order_complete','completed':i,'total':88,'order':m,'rays':q['native_ray_histories'],'sha256':q['sha256']},separators=(',',':')),flush=True)
   if rows:write_tables(rows)
   N.dump(HERE/'checkpoints'/'downstream_manifest_v1.json',{'status':'ALL_88_ORDERS_COMPLETE','order_count':len(manifest),'downstream_histories':sum(x['native_ray_histories'] for x in manifest),'orders':manifest})
   print(json.dumps({'event':'all_orders_complete','histories':sum(x['native_ray_histories'] for x in manifest),'rows':len(rows)},indent=2),flush=True)
if __name__=='__main__':main()
