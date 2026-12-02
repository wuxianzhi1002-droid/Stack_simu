from __future__ import annotations
import csv, hashlib, json, math, sys, warnings
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from threadpoolctl import threadpool_limits
from optiland import optic
from optiland.rays import RealRays
from optiland.physical_apertures import OffsetRadialAperture, RectangularAperture
sys.dont_write_bytecode = True
HERE=Path(__file__).resolve().parent
ROOT=Path.cwd().resolve()
TASK=ROOT/'work'/'01_simulation_models'/'optiland_three_routes_20261114_v1'
EX=TASK/'route_C'/'executor'
V=EX/'vendor'
sys.path.insert(0,str(V/'prism')); sys.path.insert(0,str(V/'step1'))
import build_prism_model as PR
TASK_ID='TASK_OPTILAND_THREE_ROUTES_20261114_01_C'
SLICES=6
ROW_PITCH_MM=.23
CORE_R_MM=.1
ENTRY_F_MM=350.0
ENTRY_DIAM_MM=104.0
ENTRY_OFFSET_MM=ENTRY_DIAM_MM/2
ENTRY_TO_GRATING_MM=ENTRY_F_MM+100.0
PRISM_TRANSLATION_MM=350.0
# Source plane axes inherited from the finite native baseline detector Jacobian at m65/400,
# then held fixed for all wavelengths/orders; this is a design orientation, not a per-order fit.
SLICE_AXIS=np.array([-0.9646911244014752,-0.26338381594361004],float)
ROW_AXIS=np.array([-SLICE_AXIS[1],SLICE_AXIS[0]],float)


def unit(a):
 a=np.asarray(a,float); return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def disk(nr,na,r):
 return np.asarray([(r*math.sqrt((i+.5)/nr)*math.cos(2*math.pi*j/na),r*math.sqrt((i+.5)/nr)*math.sin(2*math.pi*j/na)) for i in range(nr) for j in range(na)],float)
def context():
 P,Dp,mat,mapping,intervals=PR.load_inputs(); F=PR.build_frames(mapping,Dp); H=np.asarray(F['H'],float); si=unit(F['si'])
 base=json.loads((EX/'inputs'/'active_baseline_config_v1.json').read_text(encoding='utf-8'))['unchanged_downstream']
 ccd=json.loads((EX/'inputs'/'native_fixed_downstream_m65_400_v1.json').read_text(encoding='utf-8'))
 # Keep frozen grating/prism/camera poses; resize finite apertures only where explicitly specified.
 prism=base['prism']; shift=PRISM_TRANSLATION_MM*np.asarray(F['sg'],float); faces=[(np.asarray(n,float),np.asarray(c,float)+shift,i==0) for i,(n,c) in enumerate(zip(prism['pose_normals_design'],[prism['entry_center_design_mm'],prism['exit_center_design_mm']]))]
 cam=dict(base['camera_OAP']); cam['patch_center_design_mm']=(np.asarray(cam['patch_center_design_mm'],float)+shift).tolist(); cam['vertex_design_mm']=(np.asarray(cam['vertex_design_mm'],float)+shift).tolist(); det=dict(base['fixed_CCD']); det['center_design_mm']=(np.asarray(det['center_design_mm'],float)+shift).tolist()
 det['pixels']=[2370,5926]; det['pixel_um']=13.5; det['physical_extent_u_v_mm']=[31.995,80.001]
 blaze=math.radians(46.0); ai=unit(np.array([-math.cos(blaze),0.,math.sin(blaze)])); ci=unit(np.cross(si,ai)); B=np.column_stack([ai,ci,si])
 f=ENTRY_F_MM; off=ENTRY_OFFSET_MM; sag=off*off/(4*f); patch=-ENTRY_TO_GRATING_MM*si; vertex=patch-off*ai-sag*si
 source_center=vertex+f*si
 source_normal_parent=unit(np.array([off,0.,sag-f])); ey_parent=np.array([0.,1.,0.]); ex_parent=unit(np.cross(ey_parent,source_normal_parent))
 source_normal=unit(B@source_normal_parent); ex=unit(B@ex_parent); ey=unit(B@ey_parent)
 return {'P':P,'Dp':Dp,'mat':mat,'F':F,'H':H,'si':si,'ai':ai,'ci':ci,'B':B,'f':f,'R':2*f,'off':off,'sag':sag,'patch':patch,'vertex':vertex,'source_center':source_center,'source_normal_parent':source_normal_parent,'source_normal':source_normal,'source_ex':ex,'source_ey':ey,'intervals':intervals,'faces':faces,'camera':cam,'detector':det,'n400':PR.sellmeier_nm(400.,mat),'candidate':{'task_id':TASK_ID,'entry_oap':{'f_parent_mm':f,'radius_mm':2*f,'clear_diameter_mm':ENTRY_DIAM_MM,'off_axis_mm':off,'patch_center_to_grating_reference_mm':ENTRY_TO_GRATING_MM,'fiber_source_to_oap_focal_path_mm':f},'reformatter':{'kind':'six-slice-per-fiber custom fiber-image reformatter','slice_count_per_fiber':SLICES,'total_channels':5*SLICES,'slice_axis_source_uv':SLICE_AXIS.tolist(),'row_axis_source_uv':ROW_AXIS.tolist(),'row_pitch_mm':ROW_PITCH_MM,'fiber_core_radius_mm':CORE_R_MM,'source_transform_deg':-15.0,'all_full_core_segments_retained':True,'directions_preserved_in_geometric_map':True},'grating':{'line_density_per_mm':54.49,'blaze_deg':46.0,'gamma_deg':7.5,'finite_clear_aperture_mm':[150.,150.],'orders':[44,131]},'prism':{'material':'Corning CaF2 Code9575 2014 Sellmeier relative to N2 at 20C','apex_deg':60.0,'face_clear_mm':[150.,150.],'internal_reference_segment_mm':45.0,'translated_from_frozen_pose_along_reference_grating_output_mm':PRISM_TRANSLATION_MM,'camera_and_CCD_translated_rigidly_with_prism':True},'camera_OAP':{'f_parent_mm':450.,'radius_mm':-900.,'clear_radius_mm':75.,'clear_diameter_mm':150.,'off_axis_mm':50.,'parent_conic':-1.},'detector':{'pixels':det['pixels'],'pixel_um':det['pixel_um'],'active_extent_u_v_mm':det['physical_extent_u_v_mm'],'center_and_normal_preserved':True},'physical_envelopes_mm':{'entrance_OAP':[104.,104.,20.],'reformatter_package_assumption':[120.,80.,60.],'echelle_substrate':[150.,150.,8.],'prism_body_assumption':[150.,150.,60.],'camera_OAP_segment':[150.,150.,20.],'CCD':[31.995,80.001,8.]}}}

def make_oap(ctx):
 H=ctx['H']; B=ctx['B']; src=ctx['source_center']; vertex=ctx['vertex']; normal=ctx['source_normal']; ex=ctx['source_ex']; ey=ctx['source_ey']
 e0=Rotation.from_matrix(H.T@np.column_stack([ex,ey,normal])).as_euler('xyz'); e1=Rotation.from_matrix(H.T@B).as_euler('xyz'); p0=H.T@src; p1=H.T@vertex
 o=optic.Optic(name='Route C native entrance OAP f350 D104')
 o.surfaces.add(index=0,surface_type='standard',x=float(p0[0]),y=float(p0[1]),z=float(p0[2]),rx=float(e0[0]),ry=float(e0[1]),rz=float(e0[2]),comment='Reformatted 30-channel pseudo-slit source plane')
 o.surfaces.add(index=1,surface_type='standard',x=float(p1[0]),y=float(p1[1]),z=float(p1[2]),rx=float(e1[0]),ry=float(e1[1]),rz=float(e1[2]),radius=ctx['R'],conic=-1.,material='mirror',aperture=OffsetRadialAperture(ENTRY_DIAM_MM/2,offset_x=ctx['off'],offset_y=0.),comment='Finite parent paraboloid R=700 mm, k=-1; projected clear disk Ø104 mm')
 return o

def transform_core(core_xy,fiber_id):
 theta=math.radians(-15.); rot=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
 z=(rot@np.asarray(core_xy,float).T).T
 s=z@SLICE_AXIS; t=z@ROW_AXIS; width=2*CORE_R_MM/SLICES
 idx=np.floor((s+CORE_R_MM)/width).astype(int); idx=np.clip(idx,0,SLICES-1)
 centers=-CORE_R_MM+(idx+.5)*width
 row=(int(fiber_id)-1)*SLICES+idx
 row_centers=(row-(5*SLICES-1)/2)*ROW_PITCH_MM
 out=(s-centers)[:,None]*SLICE_AXIS+(t+row_centers)[:,None]*ROW_AXIS
 return z,idx.astype(np.int16),out

def slice_geometry():
 width=2*CORE_R_MM/SLICES; out=[]
 def F(x): return x*math.sqrt(max(0.,CORE_R_MM**2-x*x))+CORE_R_MM**2*math.asin(max(-1.,min(1.,x/CORE_R_MM)))
 for k in range(SLICES):
  lo=-CORE_R_MM+k*width; hi=lo+width
  nearest=0. if lo<=0<=hi else min(abs(lo),abs(hi)); h=2*math.sqrt(max(0.,CORE_R_MM**2-nearest**2)); area=F(hi)-F(lo)
  out.append({'slice_id':k,'input_s_min_mm':lo,'input_s_max_mm':hi,'width_mm':width,'max_height_mm':h,'area_mm2':area,'ideal_flat_source_support_nm_at_600':None})
 return out

def build_scene(ctx,core_nr=4,core_na=8,pupil_nr=4,pupil_na=12):
 core=disk(core_nr,core_na,CORE_R_MM); pupil=disk(pupil_nr,pupil_na,ENTRY_DIAM_MM/2); pupil[:,0]+=ctx['off']
 ncore=len(core); npup=len(pupil); Nray=5*ncore*npup
 centers=np.array([-1.6,-.8,0.,.8,1.6]); src_in=[];src_out=[]; core_ids=[];fid=[];pid=[];sid=[];channel=[];core_input=[];core_rot=[];core_mapped=[];qxy=[]
 theta=math.radians(-15.);rot=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
 for f in range(1,6):
  z,sl,om=transform_core(core,f)
  for ic in range(ncore):
   vin=rot@np.array([centers[f-1],0.])+z[ic]
   pin=ctx['source_center']+vin[0]*ctx['source_ex']+vin[1]*ctx['source_ey']
   pout=ctx['source_center']+om[ic,0]*ctx['source_ex']+om[ic,1]*ctx['source_ey']
   for ip,xy in enumerate(pupil):
    src_in.append(pin);src_out.append(pout);core_ids.append(ic);fid.append(f);pid.append(ip);sid.append(sl[ic]);channel.append((f-1)*SLICES+int(sl[ic]));core_input.append(core[ic]);core_rot.append(z[ic]);core_mapped.append(om[ic]);qxy.append(xy)
 src_in=np.asarray(src_in); src=np.asarray(src_out); fid=np.asarray(fid,np.int8); core_ids=np.asarray(core_ids,np.int16);pid=np.asarray(pid,np.int16);sid=np.asarray(sid,np.int16);channel=np.asarray(channel,np.int16);core_input=np.asarray(core_input);core_rot=np.asarray(core_rot);core_mapped=np.asarray(core_mapped);qxy=np.asarray(qxy)
 qz=(qxy[:,0]**2+qxy[:,1]**2)/(4*ctx['f']); qp=np.column_stack([qxy,qz]); target=ctx['vertex']+(ctx['B']@qp.T).T
 vec=target-src; rr=np.linalg.norm(vec,axis=1); direction=vec/rr[:,None]; cos=direction@ctx['source_normal']; q1=direction@ctx['source_ex'];q2=direction@ctx['source_ey']; inNA=(cos>0)&(q1*q1+q2*q2<=.22**2+1e-13)
 nu=np.column_stack([-qxy[:,0]/(2*ctx['f']),-qxy[:,1]/(2*ctx['f']),np.ones(Nray)]); sm=(ctx['B'].T@(src-target).T).T
 w=np.maximum(cos,0.)*np.abs(np.sum(nu*sm,axis=1))/(rr**3)*(math.pi*(ENTRY_DIAM_MM/2)**2)/(math.pi*.22**2*ncore*npup); w*=inNA
 H=ctx['H']; optp=(H.T@src.T).T; optd=(H.T@direction.T).T; rays=RealRays(x=optp[:,0],y=optp[:,1],z=optp[:,2],L=optd[:,0],M=optd[:,1],N=optd[:,2],intensity=np.ones(Nray),wavelength=np.full(Nray,.4))
 o=make_oap(ctx)
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  for surf in o.surfaces: surf.trace(rays)
 hit=(H@np.column_stack([rays.x,rays.y,rays.z]).T).T; d=unit((H@np.column_stack([rays.L,rays.M,rays.N]).T).T); alive=np.asarray(rays.i)>0
 qhit=(ctx['B'].T@(hit-ctx['vertex']).T).T; on_surface=np.abs(qhit[:,2]-(qhit[:,0]**2+qhit[:,1]**2)/(4*ctx['f']))<2e-6; aperture=((qhit[:,0]-ctx['off'])**2+qhit[:,1]**2)<=(ENTRY_DIAM_MM/2)**2+1e-7
 accepted=alive&on_surface&aperture&inNA
 reason=np.full(Nray,'accepted',dtype='U40');reason[~inNA]='outside_full_NA';reason[inNA&~alive]='native_OAP_aperture_or_intersection_loss';reason[inNA&alive&~on_surface]='native_surface_coordinate_mismatch'
 # Finite nonsequential obstruction checks between the entrance OAP and the grating plane.
 preblock=np.zeros(Nray,bool); grating_normal=unit(ctx['F']['N']); tg=np.divide(-np.sum(hit*grating_normal,axis=1),d@grating_normal,out=np.full(Nray,np.nan),where=np.abs(d@grating_normal)>1e-14); gpos=hit+tg[:,None]*d
 for hn,fc,_ in ctx['faces']:
  hn=unit(hn); fu,fv,_,_=PR.face_frame(hn,ctx['F']['main'],ctx['H']); den=d@hn; tt=np.divide((fc-hit)@hn,den,out=np.full(Nray,np.inf),where=np.abs(den)>1e-14); ph=hit+tt[:,None]*d; preblock|=(tt>1e-9)&(tt<tg-1e-9)&(np.abs((ph-fc)@fu)<=75.)&(np.abs((ph-fc)@fv)<=75.)
 fullw=w.copy(); woap=w*accepted; wfront=woap*(~preblock); reason[accepted&preblock]='prism_face_before_grating'
 sc={'fiber_id':fid,'core_id':core_ids,'pupil_id':pid,'slice_id':sid,'channel_id':channel,'ray_id':((fid.astype(np.int64)-1)*ncore+core_ids)*npup+pid,'core_xy_input_mm':core_input,'core_uv_after_source_rotation_mm':core_rot,'core_uv_reformatted_mm':core_mapped,'source_position_input_design_mm':src_in,'source_position_output_design_mm':src,'source_direction_design':direction,'pupil_xy_parent_mm':qxy,'mirror_target_design_mm':target,'mirror_hit_design_mm':hit,'mirror_output_direction_design':d,'full_NA_input_weight':fullw,'weight_after_OAP':woap,'weight_after_front_mask':wfront,'alive_OAP':accepted,'in_full_NA':inNA,'pregrating_obstruction':preblock,'loss_reason':reason,'ncore':ncore,'npupil':npup}
 return sc

def build_downstream_model(ctx,order):
 model=PR.build_system(ctx['P'],ctx['F'],ctx['mat'],int(order),'no_prism',np.zeros(3),np.zeros(3),ctx['n400'])
 model.surfaces[1].aperture=RectangularAperture(-75.,75.,-75.,75.)
 for ix,(hn,center,entry) in enumerate(ctx['faces'],start=2):
  _,_,_,e=PR.face_frame(hn,ctx['F']['main'],ctx['H']); po=ctx['H'].T@center
  glass=PR.CaF2Sellmeier(ctx['mat']['A'],ctx['mat']['B_um2']) if entry else 'air'
  model.surfaces.add(index=ix,surface_type='standard',x=float(po[0]),y=float(po[1]),z=float(po[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),aperture=RectangularAperture(-75.,75.,-75.,75.),material=glass,comment='Finite 150 x 150 mm CaF2 cross-disperser face')
 cam=ctx['camera']; H=ctx['H']; Rloc=np.column_stack([unit(cam['ex']),unit(cam['ey']),unit(cam['axis'])]); po=H.T@np.asarray(cam['vertex_design_mm']); e=Rotation.from_matrix(H.T@Rloc).as_euler('xyz')
 model.surfaces.add(index=4,surface_type='standard',x=float(po[0]),y=float(po[1]),z=float(po[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),radius=float(cam['radius_mm']),conic=-1.,material='mirror',aperture=OffsetRadialAperture(75.,offset_x=float(cam['offset_mm']),offset_y=0.),comment='Finite camera OAP conic k=-1; 150mm diameter offset aperture')
 D=ctx['detector']; center=np.asarray(D['center_design_mm']); norm=unit(D['normal_design']); ma=unit(D['main_axis_design']); cr=unit(D['cross_axis_design']);
 if np.linalg.det(np.column_stack([ma,cr,norm]))<0: cr=-cr
 e=Rotation.from_matrix(H.T@np.column_stack([ma,cr,norm])).as_euler('xyz'); po=H.T@center; half=np.asarray(D['pixels'])*D['pixel_um']/2000.
 model.surfaces.add(index=5,surface_type='standard',x=float(po[0]),y=float(po[1]),z=float(po[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material='air',aperture=RectangularAperture(-half[0],half[0],-half[1],half[1]),comment='Route C CCD: 13.5um pixels; 31.995 x 80.001 mm')
 return model

def trace_condition(ctx,scene,order,wavelength_nm):
 H=ctx['H']; p=scene['mirror_hit_design_mm']; d=scene['mirror_output_direction_design']; w0=scene['weight_after_front_mask'].copy(); po=(H.T@p.T).T; do=(H.T@d.T).T
 rays=RealRays(x=po[:,0],y=po[:,1],z=po[:,2],L=do[:,0],M=do[:,1],N=do[:,2],intensity=w0.copy(),wavelength=np.full(len(w0),float(wavelength_nm)/1000.))
 model=build_downstream_model(ctx,order); positions=[p.copy()]; directions=[d.copy()]; weights=[w0.copy()]; early=np.zeros(len(w0),bool);ret_prism=np.zeros(len(w0),bool);ret_oap=np.zeros(len(w0),bool); prev=p.copy(); cam=ctx['camera']; B=ctx['B']
 D=ctx['detector']; cc=np.asarray(D['center_design_mm']); dn=unit(D['normal_design']); cu=unit(D['main_axis_design']); cv=unit(D['cross_axis_design']); half=np.asarray(D['pixels'])*D['pixel_um']/2000.
 for si,surf in enumerate(model.surfaces[1:],start=1):
  before=np.asarray(rays.i,float).copy()
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',RuntimeWarning); surf.trace(rays)
  now=(H@np.column_stack([rays.x,rays.y,rays.z]).T).T; nd=unit((H@np.column_stack([rays.L,rays.M,rays.N]).T).T); seg=now-prev
  if si==5:
   den=seg@dn; t=np.divide((cc-prev)@dn,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-14); q=prev+t[:,None]*seg; u=(q-cc)@cu; v=(q-cc)@cv
   # A positive ray crossing the fixed detector before the modeled last surface is intercepted.
   early=(weights[-1]>0)&(t>1e-9)&(t<1-1e-9)&(np.abs(u)<=half[0])&(np.abs(v)<=half[1])
  if si>=2:
   # Return paths through either physical prism face are blocked before reaching the next ordered surface.
   if si==5:
    for hn,fc,_ in ctx['faces']:
     hn=unit(hn); fu,fv,_,_=PR.face_frame(hn,ctx['F']['main'],H); tt=np.divide((fc-prev)@hn,seg@hn,out=np.full(len(seg),np.inf),where=np.abs(seg@hn)>1e-14); ph=prev+tt[:,None]*seg
     ret_prism|=(weights[-1]>0)&(tt>1e-9)&(tt<1-1e-9)&(np.abs((ph-fc)@fu)<=75.)&(np.abs((ph-fc)@fv)<=75.)
  # Intersect the traced segment with the finite entrance paraboloid to record return obstruction.
  loc=(B.T@(prev-ctx['vertex']).T).T; dl=(B.T@seg.T).T; ff=ctx['f']; A=-(dl[:,0]**2+dl[:,1]**2)/(4*ff); bb=dl[:,2]-(loc[:,0]*dl[:,0]+loc[:,1]*dl[:,1])/(2*ff); c0=loc[:,2]-(loc[:,0]**2+loc[:,1]**2)/(4*ff); disc=bb*bb-4*A*c0; sq=np.sqrt(np.maximum(disc,0)); r1=np.divide(-bb-sq,2*A,out=np.full(len(seg),np.nan),where=np.abs(A)>1e-14); r2=np.divide(-bb+sq,2*A,out=np.full(len(seg),np.nan),where=np.abs(A)>1e-14); root=np.where((r1>1e-8)&(r1<1-1e-8),r1,np.where((r2>1e-8)&(r2<1-1e-8),r2,np.nan)); ix=loc[:,0]+root*dl[:,0]; iy=loc[:,1]+root*dl[:,1]; hit_oap=np.isfinite(root)&(((ix-ctx['off'])**2+iy**2)<=(ENTRY_DIAM_MM/2)**2); ret_oap|=(weights[-1]>0)&hit_oap
  kill=early|ret_prism|ret_oap
  if np.any(kill): rays.i[kill]=0.
  positions.append(now); directions.append(nd); weights.append(np.asarray(rays.i,float).copy()); prev=now
 pos=np.stack(positions,axis=1); W=np.stack(weights,axis=1); pccd=pos[:,-1]; delta=pccd-cc; u=delta@cu;v=delta@cv; pix=D['pixel_um']/1000.; nx,ny=map(int,D['pixels']); ix=np.floor(u/pix+nx/2).astype(np.int32);iy=np.floor(v/pix+ny/2).astype(np.int32); alive=W[:,-1]>0; inside=alive&np.isfinite(u)&np.isfinite(v)&(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
 return {'position_design_mm':pos,'direction_design':np.stack(directions,axis=1),'weight_by_surface':W,'alive_by_surface':W>0,'ccd_uv_mm':np.column_stack([u,v]),'pixel_index':np.column_stack([ix,iy]),'ccd_inside':inside,'early_CCD_intersection':early,'return_prism_intersection':ret_prism,'entrance_OAP_return_intersection':ret_oap,'model_surface_names':['echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD'],'order':int(order),'wavelength_nm':float(wavelength_nm)}

def save_scene(ctx,scene,tag='formal'):
 p=EX/'raw'/f'route_c_scene_{tag}_v1.npz'; np.savez_compressed(p,task_id=np.asarray(TASK_ID),**{k:v for k,v in scene.items() if not isinstance(v,(int,float,str))});return p

def write_condition_raw(scene,rec,order,wavelength_nm,tag):
 p=EX/'raw'/f'route_c_{tag}_m{int(order):03d}_{float(wavelength_nm):.9f}nm_v1.npz'
 np.savez_compressed(p,task_id=np.asarray(TASK_ID),order=np.int16(order),wavelength_nm=np.float64(wavelength_nm),fiber_id=scene['fiber_id'],core_id=scene['core_id'],pupil_id=scene['pupil_id'],slice_id=scene['slice_id'],channel_id=scene['channel_id'],ray_id=scene['ray_id'],source_position_input_design_mm=scene['source_position_input_design_mm'],source_position_output_design_mm=scene['source_position_output_design_mm'],source_direction_design=scene['source_direction_design'],pupil_xy_parent_mm=scene['pupil_xy_parent_mm'],mirror_target_design_mm=scene['mirror_target_design_mm'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],full_NA_input_weight=scene['full_NA_input_weight'],weight_after_OAP=scene['weight_after_OAP'],weight_after_front_mask=scene['weight_after_front_mask'],loss_reason=scene['loss_reason'],position_design_mm=rec['position_design_mm'],direction_design=rec['direction_design'],weight_by_surface=rec['weight_by_surface'],alive_by_surface=rec['alive_by_surface'],ccd_uv_mm=rec['ccd_uv_mm'],pixel_index=rec['pixel_index'],ccd_inside=rec['ccd_inside'],early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'])
 return p

def condition_metrics(scene,rec,order,wavelength_nm):
 rows=[]; fid=scene['fiber_id']; W=rec['weight_by_surface'];labels=['entrance_OAP_after_prefilter','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD']
 for f in range(1,6):
  sel=fid==f;full=float(scene['full_NA_input_weight'][sel].sum());oap=float(scene['weight_after_OAP'][sel].sum());front=float(scene['weight_after_front_mask'][sel].sum())
  for j,name in enumerate(labels):
   rows.append({'order':int(order),'wavelength_nm':float(wavelength_nm),'fiber_id':f,'surface':name,'full_NA_denominator':1.0,'importance_quadrature_weight':full,'weight_after_OAP_full_source_fraction':oap,'weight_after_front_mask_full_source_fraction':front,'surface_weight_full_source_fraction':float(W[sel,j].sum()),'conditional_to_OAP':float(W[sel,j].sum()/oap) if oap else 0.,'positive_rays':int(np.sum(W[sel,j]>0)),'positive_inside_CCD':int(np.sum((W[sel,j]>0)&rec['ccd_inside'][sel])) if name=='fixed_CCD' else None})
 return rows
