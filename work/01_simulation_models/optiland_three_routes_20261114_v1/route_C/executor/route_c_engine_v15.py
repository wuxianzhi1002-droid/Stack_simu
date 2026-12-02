from __future__ import annotations
import csv, hashlib, json, math, sys, warnings
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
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
SLICES=1
OUTPUT_FIBER_PITCH_MM=.45
CORE_R_MM=.1
ENTRY_F_MM=75.0
ENTRY_DIAM_MM=25.0
ENTRY_OFFSET_MM=25.0
ENTRY_TO_GRATING_MM=100.0
PRISM_HALF_U_MM=25.0
PRISM_HALF_V_MM=20.0
GRATING_HALF_U_MM=25.0
GRATING_HALF_V_MM=20.0
CAMERA_CLEAR_RADIUS_MM=34.0
# Source plane axes inherited from the finite native baseline detector Jacobian at m65/400,
# then held fixed for all wavelengths/orders; this is a design orientation, not a per-order fit.
SLICE_AXIS=np.array([-0.9646911244014752,-0.26338381594361004],float)
ROW_AXIS=np.array([-SLICE_AXIS[1],SLICE_AXIS[0]],float)
INPUT_ARRAY_AXIS=np.array([math.cos(math.radians(-15.0)),math.sin(math.radians(-15.0))],float)
FIBER_TWIST_RAD=math.atan2(ROW_AXIS[1],ROW_AXIS[0])-math.atan2(INPUT_ARRAY_AXIS[1],INPUT_ARRAY_AXIS[0])


def unit(a):
 a=np.asarray(a,float); return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def disk(nr,na,r):
 return np.asarray([(r*math.sqrt((i+.5)/nr)*math.cos(2*math.pi*j/na),r*math.sqrt((i+.5)/nr)*math.sin(2*math.pi*j/na)) for i in range(nr) for j in range(na)],float)
def _make_camera_fold(ctx):
 ref=EX/"raw"/"route_c_routec_layout_sweep_d200mm_m065_400.000000000nm_v2.npz"
 ref_sha="ef6c09f972c00f97112c89149ac961a715678aa7bfcadfd03a3b76e59a93ba6b"
 if sha(ref)!=ref_sha: raise RuntimeError("Frozen fold reference raw SHA mismatch")
 a=np.load(ref);sel=np.where(a["fiber_id"]==3)[0];q=a["pupil_xy_parent_mm"][sel];src=a["source_position_output_design_mm"][sel]
 score=np.linalg.norm(src-ctx["source_center"],axis=1)/0.1+np.linalg.norm(q-np.array([ENTRY_OFFSET_MM,0.]),axis=1)/ENTRY_DIAM_MM
 k=int(sel[np.argmin(score)]);p_cam=a["position_design_mm"][k,4];d_in=unit(a["direction_design"][k,4]);d_out=unit(np.array([0.,-1.,0.]));n=unit(d_in-d_out);Mplane=p_cam+150.*d_in
 refaxis=np.array([1.,0.,0.]) if abs(n[0])<.8 else np.array([0.,1.,0.]);u0=unit(np.cross(refaxis,n));v0=unit(np.cross(n,u0));theta=math.radians(145.89651631631142);u=math.cos(theta)*u0+math.sin(theta)*v0;v=-math.sin(theta)*u0+math.cos(theta)*v0;center_offset=np.array([-12.67969545985104,-32.34552656819424]);M=Mplane+center_offset[0]*u+center_offset[1]*v
 R=np.eye(3)-2.*np.outer(n,n);D=ctx["detector"];oldc=np.asarray(D["center_design_mm"],float);c_new=Mplane+R@(oldc-Mplane);normal=unit(R@unit(D["normal_design"]));main=unit(R@unit(D["main_axis_design"]));cross=unit(-R@unit(D["cross_axis_design"]))
 if np.linalg.det(np.column_stack([main,cross,normal]))<0: cross=-cross
 ctx["detector"]=dict(D);ctx["detector"].update({"center_design_mm":c_new.tolist(),"normal_design":normal.tolist(),"main_axis_design":main.tolist(),"cross_axis_design":cross.tolist()})
 refmeta={"reference_raw":ref.relative_to(ROOT).as_posix(),"reference_sha256":ref_sha,"reference_order":65,"reference_wavelength_nm":400.0,"reference_fiber_id":3,"reference_ray_index":k,"reference_core_id":int(a["core_id"][k]),"reference_pupil_id":int(a["pupil_id"][k]),"reference_pupil_xy_parent_mm":q[np.argmin(score)].tolist()}
 return {"center_design_mm":M.tolist(),"plane_reference_center_design_mm":Mplane.tolist(),"normal_design":n.tolist(),"out_direction_design":d_out.tolist(),"aperture_rotation_deg":145.89651631631142,"aperture_center_offset_uv_mm":center_offset.tolist(),"clear_aperture_mm":[150.,150.],"thickness_assumption_mm":8.,"distance_after_camera_OAP_mm":150.,"detector_center_design_mm":c_new.tolist(),"detector_normal_design":normal.tolist(),"reference":refmeta}

def context(entry_to_grating_mm=None,camera_fold=False):
 P,Dp,mat,mapping,intervals=PR.load_inputs(); F=PR.build_frames(mapping,Dp); H=np.asarray(F['H'],float); si=unit(F['si'])
 base=json.loads((EX/'inputs'/'active_baseline_config_v1.json').read_text(encoding='utf-8'))['unchanged_downstream']
 prism=base['prism']; faces=[(np.asarray(n,float),np.asarray(c,float),i==0) for i,(n,c) in enumerate(zip(prism['pose_normals_design'],[prism['entry_center_design_mm'],prism['exit_center_design_mm']]))]
 cam=dict(base['camera_OAP']); det=dict(base['fixed_CCD'])
 det['pixels']=[1792,5926]; det['pixel_um']=13.5; det['physical_extent_u_v_mm']=[24.192,80.001]
 blaze=math.radians(46.0); ai=unit(np.array([-math.cos(blaze),0.,math.sin(blaze)])); ci=unit(np.cross(si,ai)); B=np.column_stack([ai,ci,si])
 f=ENTRY_F_MM; off=ENTRY_OFFSET_MM; entry_dist=ENTRY_TO_GRATING_MM if entry_to_grating_mm is None else float(entry_to_grating_mm); sag=off*off/(4*f); patch=-entry_dist*si; vertex=patch-off*ai-sag*si
 source_center=vertex+f*si
 source_normal_parent=unit(np.array([off,0.,sag-f])); ey_parent=np.array([0.,1.,0.]); ex_parent=unit(np.cross(ey_parent,source_normal_parent))
 source_normal=unit(B@source_normal_parent); ex=unit(B@ex_parent); ey=unit(B@ey_parent)
 ctx={'P':P,'Dp':Dp,'mat':mat,'F':F,'H':H,'si':si,'ai':ai,'ci':ci,'B':B,'f':f,'R':2*f,'off':off,'sag':sag,'patch':patch,'vertex':vertex,'source_center':source_center,'source_normal_parent':source_normal_parent,'source_normal':source_normal,'source_ex':ex,'source_ey':ey,'intervals':intervals,'faces':faces,'camera':cam,'detector':det,'n400':PR.sellmeier_nm(400.,mat),'candidate':{'task_id':TASK_ID,'entry_oap':{'f_parent_mm':f,'radius_mm':2*f,'clear_diameter_mm':ENTRY_DIAM_MM,'off_axis_mm':off,'patch_center_to_grating_reference_mm':entry_dist,'fiber_source_to_oap_focal_path_mm':f},'reformatter':{'kind':'five-intact-fiber twisted ribbon reformatter; actual array rotation -59.729 degrees, not 90 degrees','fiber_count':5,'core_diameter_um':200,'cladding_outer_diameter_um':400,'fiber_pitch_input_mm':0.8,'fiber_pitch_output_mm':OUTPUT_FIBER_PITCH_MM,'output_array_axis_source_uv':ROW_AXIS.tolist(),'source_transform_deg':-15.0,'fiber_ribbon_twist_deg':math.degrees(FIBER_TWIST_RAD),'split_or_slice_count':0,'all_five_full_core_channels_retained':True,'NA_preserved_in_geometric_output_boundary':True,'twist_length_mm':120.0,'centerline_curve':'S(t)=10t^3-15t^4+6t^5 over 120 mm','package_envelope_mm':[132.,10.,10.],'internal_path_verification':'fiber guided propagation and wavelength dependent bend loss not modelled'},'grating':{'line_density_per_mm':54.49,'blaze_deg':46.0,'gamma_deg':7.5,'finite_clear_aperture_mm':[50.,40.],'orders':[44,131]},'prism':{'material':'Corning CaF2 Code9575 2014 Sellmeier relative to N2 at 20C','apex_deg':60.0,'face_clear_mm':[50.,40.],'internal_reference_segment_mm':45.0},'camera_OAP':{'f_parent_mm':450.,'radius_mm':-900.,'clear_radius_mm':34.,'clear_diameter_mm':68.,'off_axis_mm':50.,'parent_conic':-1.},'detector':{'pixels':det['pixels'],'pixel_um':det['pixel_um'],'active_extent_u_v_mm':det['physical_extent_u_v_mm'],'center_and_normal_preserved':True},'physical_envelopes_mm':{'entrance_OAP':[25.,25.,10.],'fiber_reformatter_package':[132.,10.,10.],'echelle_substrate':[50.,40.,8.],'prism_body_assumption':[50.,40.,60.],'camera_OAP_segment':[68.,68.,20.],'CCD':[24.192,80.001,8.]}}}
 if camera_fold:
  fold=_make_camera_fold(ctx);ctx['camera_fold']=fold;ctx['candidate']['camera_fold']=fold;ctx['candidate']['physical_envelopes_mm']['camera_fold_mirror']=[150.,150.,8.];ctx['candidate']['detector']['center_and_normal_preserved']=False;ctx['candidate']['detector']['folded_once']=True
 return ctx

def make_oap(ctx):
 H=ctx['H']; B=ctx['B']; src=ctx['source_center']; vertex=ctx['vertex']; normal=ctx['source_normal']; ex=ctx['source_ex']; ey=ctx['source_ey']
 e0=Rotation.from_matrix(H.T@np.column_stack([ex,ey,normal])).as_euler('xyz'); e1=Rotation.from_matrix(H.T@B).as_euler('xyz'); p0=H.T@src; p1=H.T@vertex
 o=optic.Optic(name='Route C native entrance OAP f75 D25')
 o.surfaces.add(index=0,surface_type='standard',x=float(p0[0]),y=float(p0[1]),z=float(p0[2]),rx=float(e0[0]),ry=float(e0[1]),rz=float(e0[2]),comment='Five intact-fiber reformatter output ports')
 o.surfaces.add(index=1,surface_type='standard',x=float(p1[0]),y=float(p1[1]),z=float(p1[2]),rx=float(e1[0]),ry=float(e1[1]),rz=float(e1[2]),radius=ctx['R'],conic=-1.,material='mirror',aperture=OffsetRadialAperture(ENTRY_DIAM_MM/2,offset_x=ctx['off'],offset_y=0.),comment='Finite parent paraboloid R=150 mm, k=-1; projected clear disk Ø25 mm')
 return o

def transform_core(core_xy,fiber_id):
 theta=math.radians(-15.); rot=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
 z=(rot@np.asarray(core_xy,float).T).T
 tw=np.array([[math.cos(FIBER_TWIST_RAD),-math.sin(FIBER_TWIST_RAD)],[math.sin(FIBER_TWIST_RAD),math.cos(FIBER_TWIST_RAD)]])
 zout=(tw@z.T).T
 fiber_index=np.arange(-2,3,dtype=float); out=zout+fiber_index[int(fiber_id)-1]*OUTPUT_FIBER_PITCH_MM*ROW_AXIS
 idx=np.zeros(len(z),dtype=np.int16)
 return z,idx,out

def slice_geometry():
 return [{'channel_id':i,'fiber_id':i+1,'core_diameter_mm':2*CORE_R_MM,'outer_cladding_diameter_mm':.4,'full_core_area_mm2':math.pi*CORE_R_MM**2,'is_split':False} for i in range(5)]

def build_scene(ctx,core_nr=4,core_na=8,pupil_nr=4,pupil_na=12):
 core=disk(core_nr,core_na,CORE_R_MM); pupil=disk(pupil_nr,pupil_na,ENTRY_DIAM_MM/2); pupil[:,0]+=ctx['off']
 ncore=len(core); npup=len(pupil); Nray=5*ncore*npup
 centers=np.array([-1.6,-.8,0.,.8,1.6]); src_in=[];src_out=[]; core_ids=[];fid=[];pid=[];sid=[];channel=[];core_input=[];core_rot=[];core_mapped=[];qxy=[]
 theta=math.radians(-15.);rot=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
 for f in range(1,6):
  z,sl,om=transform_core(core,f)
  for ic in range(ncore):
   vin=rot@np.array([centers[f-1],0.])+z[ic]
   pin=ctx['source_center']-120.0*ctx['source_normal']+vin[0]*ctx['source_ex']+vin[1]*ctx['source_ey']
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
  hn=unit(hn); fu,fv,_,_=PR.face_frame(hn,ctx['F']['main'],ctx['H']); den=d@hn; tt=np.divide((fc-hit)@hn,den,out=np.full(Nray,np.inf),where=np.abs(den)>1e-14); ph=hit+tt[:,None]*d; preblock|=(tt>1e-9)&(tt<tg-1e-9)&(np.abs((ph-fc)@fu)<=PRISM_HALF_U_MM)&(np.abs((ph-fc)@fv)<=PRISM_HALF_V_MM)
 fullw=w.copy(); woap=w*accepted; wfront=woap*(~preblock); reason[accepted&preblock]='prism_face_before_grating'
 sc={'fiber_id':fid,'core_id':core_ids,'pupil_id':pid,'slice_id':sid,'channel_id':channel,'ray_id':((fid.astype(np.int64)-1)*ncore+core_ids)*npup+pid,'core_xy_input_mm':core_input,'core_uv_after_source_rotation_mm':core_rot,'core_uv_reformatted_mm':core_mapped,'source_position_input_design_mm':src_in,'source_position_output_design_mm':src,'source_direction_design':direction,'pupil_xy_parent_mm':qxy,'mirror_target_design_mm':target,'mirror_hit_design_mm':hit,'mirror_output_direction_design':d,'full_NA_input_weight':fullw,'weight_after_OAP':woap,'weight_after_front_mask':wfront,'alive_OAP':accepted,'in_full_NA':inNA,'pregrating_obstruction':preblock,'loss_reason':reason,'ncore':ncore,'npupil':npup}
 return sc

def build_downstream_model(ctx,order):
 model=PR.build_system(ctx['P'],ctx['F'],ctx['mat'],int(order),'no_prism',np.zeros(3),np.zeros(3),ctx['n400'])
 model.surfaces[1].aperture=RectangularAperture(-GRATING_HALF_U_MM,GRATING_HALF_U_MM,-GRATING_HALF_V_MM,GRATING_HALF_V_MM)
 for ix,(hn,center,entry) in enumerate(ctx['faces'],start=2):
  _,_,_,e=PR.face_frame(hn,ctx['F']['main'],ctx['H']); po=ctx['H'].T@center
  glass=PR.CaF2Sellmeier(ctx['mat']['A'],ctx['mat']['B_um2']) if entry else 'air'
  model.surfaces.add(index=ix,surface_type='standard',x=float(po[0]),y=float(po[1]),z=float(po[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),aperture=RectangularAperture(-PRISM_HALF_U_MM,PRISM_HALF_U_MM,-PRISM_HALF_V_MM,PRISM_HALF_V_MM),material=glass,comment='Finite 50 x 40 mm CaF2 cross-disperser face')
 cam=ctx['camera']; H=ctx['H']; Rloc=np.column_stack([unit(cam['ex']),unit(cam['ey']),unit(cam['axis'])]); po=H.T@np.asarray(cam['vertex_design_mm']); e=Rotation.from_matrix(H.T@Rloc).as_euler('xyz')
 model.surfaces.add(index=4,surface_type='standard',x=float(po[0]),y=float(po[1]),z=float(po[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),radius=float(cam['radius_mm']),conic=-1.,material='mirror',aperture=OffsetRadialAperture(CAMERA_CLEAR_RADIUS_MM,offset_x=float(cam['offset_mm']),offset_y=0.),comment='Finite camera OAP conic k=-1; 68mm clear diameter')
 index=5
 if "camera_fold" in ctx:
  fold=ctx["camera_fold"];fn=unit(fold["normal_design"]);ref=np.array([1.,0.,0.]) if abs(fn[0])<.8 else np.array([0.,1.,0.]);fu0=unit(np.cross(ref,fn));fv0=unit(np.cross(fn,fu0));ang=math.radians(fold["aperture_rotation_deg"]);fu=math.cos(ang)*fu0+math.sin(ang)*fv0;fv=-math.sin(ang)*fu0+math.cos(ang)*fv0;Rfold=np.column_stack([fu,fv,fn]);ef=Rotation.from_matrix(H.T@Rfold).as_euler("xyz");fp=H.T@np.asarray(fold["center_design_mm"]);h=np.asarray(fold["clear_aperture_mm"])/2
  model.surfaces.add(index=5,surface_type="standard",x=float(fp[0]),y=float(fp[1]),z=float(fp[2]),rx=float(ef[0]),ry=float(ef[1]),rz=float(ef[2]),material="mirror",aperture=RectangularAperture(-h[0],h[0],-h[1],h[1]),comment="Fixed camera return fold mirror 150 x 150 mm")
  index=6
 D=ctx["detector"]; center=np.asarray(D["center_design_mm"]); norm=unit(D["normal_design"]); ma=unit(D["main_axis_design"]); cr=unit(D["cross_axis_design"])
 if np.linalg.det(np.column_stack([ma,cr,norm]))<0: cr=-cr
 e=Rotation.from_matrix(H.T@np.column_stack([ma,cr,norm])).as_euler("xyz"); po=H.T@center; half=np.asarray(D["pixels"])*D["pixel_um"]/2000.
 model.surfaces.add(index=index,surface_type="standard",x=float(po[0]),y=float(po[1]),z=float(po[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),material="air",aperture=RectangularAperture(-half[0],half[0],-half[1],half[1]),comment=f"Route C CCD: 13.5um pixels; {D['physical_extent_u_v_mm'][0]} x {D['physical_extent_u_v_mm'][1]} mm")
 return model

def _prism_hull_equations(ctx):
 if "_prism_hull_equations" in ctx: return ctx["_prism_hull_equations"]
 vertices=[]
 for hn,center,_ in ctx["faces"]:
  u,v,_,_=PR.face_frame(unit(hn),ctx["F"]["main"],ctx["H"]); c=np.asarray(center,float)
  vertices.extend(c+a*PRISM_HALF_U_MM*u+b*PRISM_HALF_V_MM*v for a in (-1,1) for b in (-1,1))
 hull=ConvexHull(np.asarray(vertices,float));ctx["_prism_hull_equations"]=hull.equations.copy();return ctx["_prism_hull_equations"]

def _hull_segment_interval(p0,p1,eq,tol=1e-8):
 p0=np.asarray(p0,float);p1=np.asarray(p1,float);a=eq[:,:3];b=eq[:,3]
 f0=p0@a.T+b;fd=(p1-p0)@a.T;lo=np.zeros(len(p0));hi=np.ones(len(p0));valid=np.ones(len(p0),bool)
 parallel=np.abs(fd)<1e-14;valid&=~np.any(parallel&(f0>tol),axis=1)
 pos=fd>1e-14;neg=fd< -1e-14
 with np.errstate(divide='ignore',invalid='ignore'):
  upper=np.where(pos,(tol-f0)/fd,np.inf);lower=np.where(neg,(tol-f0)/fd,-np.inf)
 hi=np.minimum(hi,np.min(upper,axis=1));lo=np.maximum(lo,np.max(lower,axis=1));valid&=lo<=hi
 return np.maximum(lo,0.),np.minimum(hi,1.),valid

def _entrance_oap_hits(ctx,p0,p1):
 B=ctx['B'];loc=(B.T@(np.asarray(p0)-ctx['vertex']).T).T;dl=(B.T@(np.asarray(p1)-np.asarray(p0)).T).T;f=ctx['f']
 A=-(dl[:,0]**2+dl[:,1]**2)/(4*f);bb=dl[:,2]-(loc[:,0]*dl[:,0]+loc[:,1]*dl[:,1])/(2*f);c=loc[:,2]-(loc[:,0]**2+loc[:,1]**2)/(4*f);disc=bb*bb-4*A*c
 valid=(disc>=0)&(np.abs(A)>1e-14);sq=np.sqrt(np.maximum(disc,0.));den=2*A
 with np.errstate(divide='ignore',invalid='ignore'):
  r1=(-bb-sq)/den;r2=(-bb+sq)/den
 t=np.where((r1>1e-8)&(r1<1-1e-8),r1,np.where((r2>1e-8)&(r2<1-1e-8),r2,np.nan));q=loc+t[:,None]*dl
 mask=valid&np.isfinite(t)&(((q[:,0]-ctx['off'])**2+q[:,1]**2)<=(ENTRY_DIAM_MM/2)**2)
 world=np.asarray(p0)+t[:,None]*(np.asarray(p1)-np.asarray(p0));return mask,t,world

def trace_condition(ctx,scene,order,wavelength_nm):
 H=ctx["H"];N=len(scene["fiber_id"]);p0=scene["mirror_hit_design_mm"];d0=scene["mirror_output_direction_design"];w0=scene["weight_after_front_mask"].copy();model=build_downstream_model(ctx,order);surfaces=list(model.surfaces[1:]);eq=_prism_hull_equations(ctx)
 n_surface=len(surfaces);pos=np.full((N,n_surface+1,3),np.nan);direc=np.full((N,n_surface+1,3),np.nan);W=np.zeros((N,n_surface+1),float);pos[:,0]=p0;direc[:,0]=d0;W[:,0]=w0
 loss_reason=np.full(N,"",dtype="U48");first_loss=np.full(N,-1,np.int8);loss_position=np.full((N,3),np.nan);loss_surface=np.full(N,"",dtype="U24")
 scene_reason=scene["loss_reason"]
 zero=w0<=0;loss_reason[zero]=scene_reason[zero];first_loss[zero]=0;loss_surface[zero]="input_or_front"
 early=np.zeros(N,bool);ret_prism=np.zeros(N,bool);ret_oap=np.zeros(N,bool);block_reasons=np.full(N,"",dtype="U32")
 D=ctx["detector"];cc=np.asarray(D["center_design_mm"],float);dn=unit(D["normal_design"]);cu=unit(D["main_axis_design"]);cv=unit(D["cross_axis_design"]);half=np.asarray(D["pixels"],float)*float(D["pixel_um"])/2000.;cam=ctx["camera"]
 face_info=[]
 for hn,fc,entry in ctx["faces"]:
  fu,fv,_,_=PR.face_frame(unit(hn),ctx["F"]["main"],H);face_info.append((unit(hn),np.asarray(fc,float),fu,fv,entry))
 for j,surf in enumerate(surfaces,start=1):
  active=np.flatnonzero(W[:,j-1]>0)
  if active.size==0:continue
  prev=pos[active,j-1];din=direc[active,j-1];win=W[active,j-1]
  q=(H.T@prev.T).T;qd=(H.T@din.T).T
  rays=RealRays(x=q[:,0],y=q[:,1],z=q[:,2],L=qd[:,0],M=qd[:,1],N=qd[:,2],intensity=win,wavelength=np.full(active.size,float(wavelength_nm)/1000.))
  with warnings.catch_warnings():
   warnings.simplefilter("ignore",RuntimeWarning);surf.trace(rays)
  hit=(H@np.column_stack([rays.x,rays.y,rays.z]).T).T;dout=unit((H@np.column_stack([rays.L,rays.M,rays.N]).T).T);wn=np.asarray(rays.i,float)
  seg=hit-prev;progress=np.einsum("ij,ij->i",seg,din);finite=np.all(np.isfinite(hit),axis=1)&np.isfinite(progress);forward=finite&(progress>1e-7)
  # Any non-forward or missing intersection is a terminal loss at that surface; do not propagate a fabricated point.
  bad=~forward
  local_reason=np.full(active.size,"",dtype="U48")
  local_reason[bad]="nonforward_or_no_intersection"
  local_loss=~forward;obs_point=np.full_like(hit,np.nan);obs_surface=np.full(active.size,"",dtype="U24")
  # Native zero weight can result from a finite aperture, total internal reflection, or an Optiland interaction failure.
  native_dead=forward&(wn<=0)
  if np.any(native_dead):
   if j==1: name="echelle_aperture_or_interaction"
   elif j==2: name="prism_entry_aperture_or_interaction"
   elif j==3: name="prism_exit_TIR_or_aperture"
   elif j==4: name="camera_OAP_aperture_or_intersection"
   elif j==5 and "camera_fold" in ctx: name="camera_fold_aperture"
   else:name="fixed_CCD_outside_active_area"
   local_reason[native_dead]=name
   # Refine prism exit losses with a Snell radicand from the exact incoming direction.
   if j==3:
    hn=face_info[1][0];cos=np.einsum("ij,j->i",din,hn);ratio=ctx["mat"]
    nn=PR.sellmeier_nm(wavelength_nm,ratio);qsn=1-(nn*np.linalg.norm(din-cos[:,None]*hn,axis=1))**2
    local_reason[native_dead&(qsn<0)]="prism_exit_TIR"
   # Record finite native intersection point even when the aperture rejects it.
   obs_point[native_dead]=hit[native_dead];obs_surface[native_dead]=f"surface_{j}"
  # Check physical prism hull and ordered face orientation. Faces themselves are facets of the measured convex hull.
  if j in (2,3):
   hn,fc,fu,fv,is_entry=face_info[j-2];dotn=din@hn
   wrongside=forward&~native_dead&(dotn<=1e-9)
   local_reason[wrongside]="prism_wrong_face_direction";bad|=wrongside;local_loss|=wrongside
   resid=hit@eq[:,:3].T+eq[:,3];outside=forward&~native_dead&~wrongside&(np.max(resid,axis=1)>1e-6)
   local_reason[outside]="outside_prism_body_hull";bad|=outside;local_loss|=outside
   if j==2:
    # Entry segment must first meet the prism at its intended entrance facet.
    candidate=forward&~native_dead
    if np.any(candidate):
     lo,hi,intersects=_hull_segment_interval(prev,hit,eq);m=candidate&intersects&(lo<1-1e-6)
     local_reason[m]="prism_side_or_wrong_face_first";bad[m]=True;local_loss[m]=True;obs_point[m]=prev[m]+lo[m,None]*seg[m];obs_surface[m]="prism_body"
  # A downstream ray segment may not pass through the prism body before its next intended surface.
  if j>=4:
   candidate=forward&~native_dead&~bad
   if np.any(candidate):
    lo,hi,intersects=_hull_segment_interval(prev,hit,eq);m=candidate&intersects&((hi-lo)>1e-7)&(hi>1e-7)&(lo<1-1e-7)
    local_reason[m]="return_prism_occlusion";bad[m]=True;local_loss[m]=True;ret_prism[active[m]]=True;obs_point[m]=prev[m]+lo[m,None]*seg[m];obs_surface[m]="prism_body"
  # Fixed CCD interception on any earlier segment.
  if j<5:
   den=seg@dn;tccd=np.divide((cc-prev)@dn,den,out=np.full(active.size,np.nan),where=np.abs(den)>1e-14);qccd=prev+tccd[:,None]*seg;uu=(qccd-cc)@cu;vv=(qccd-cc)@cv
   m=forward&~native_dead&~bad&(tccd>1e-8)&(tccd<1-1e-8)&(np.abs(uu)<=half[0])&(np.abs(vv)<=half[1])
   if np.any(m):
    local_reason[m]="early_CCD_occlusion";bad[m]=True;local_loss[m]=True;early[active[m]]=True;obs_point[m]=qccd[m];obs_surface[m]="fixed_CCD"
  # Finite entrance OAP blocks any returning ray in the true segment path.
  candidate=forward&~native_dead&~bad
  if np.any(candidate):
   m,t_oap,q_oap=_entrance_oap_hits(ctx,prev,hit);m&=candidate
   local_reason[m]="return_entrance_OAP";bad[m]=True;local_loss[m]=True;ret_oap[active[m]]=True;obs_point[m]=q_oap[m];obs_surface[m]="entrance_OAP"
  good=forward&~native_dead&~bad&(wn>0)
  idxgood=active[good];pos[idxgood,j]=hit[good];direc[idxgood,j]=dout[good];W[idxgood,j]=wn[good]
  idxfinite=active[forward&~bad]
  # Save physical finite hit locations even if a real aperture/TIR removes the ray.
  idxdead=active[native_dead&~bad];pos[idxdead,j]=hit[native_dead&~bad];direc[idxdead,j]=dout[native_dead&~bad]
  idxloss=active[bad|native_dead]
  if idxloss.size:
   why=bad|native_dead
   loss_reason[active[why]]=local_reason[why];first_loss[active[why]]=j;loss_surface[active[why]]=np.where(obs_surface[why]!="",obs_surface[why],f"surface_{j}")
   finite_loss=np.isfinite(obs_point[why,0]);loss_position[active[why][finite_loss]]=obs_point[why][finite_loss]
  # Keep zero weight for every ray after its first loss; do not trace it again.
 # Pixel mapping is computed from actual CCD intersections retained at stage 5, including finite off-active hits.
 pccd=pos[:,-1];delta=pccd-cc;u=delta@cu;v=delta@cv;pix=float(D["pixel_um"])/1000.;nx,ny=map(int,D["pixels"]);finite_uv=np.isfinite(u)&np.isfinite(v);ix=np.full(N,-1,dtype=np.int32);iy=np.full(N,-1,dtype=np.int32);ix[finite_uv]=np.floor(u[finite_uv]/pix+nx/2).astype(np.int32);iy[finite_uv]=np.floor(v[finite_uv]/pix+ny/2).astype(np.int32);alive=W[:,-1]>0;inside=alive&finite_uv&(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
 return {"position_design_mm":pos,"direction_design":direc,"weight_by_surface":W,"alive_by_surface":W>0,"ccd_uv_mm":np.column_stack([u,v]),"pixel_index":np.column_stack([ix,iy]),"ccd_inside":inside,"early_CCD_intersection":early,"return_prism_intersection":ret_prism,"entrance_OAP_return_intersection":ret_oap,"loss_reason":loss_reason,"first_loss_surface_index":first_loss,"first_loss_surface":loss_surface,"loss_position_design_mm":loss_position,"model_surface_names":["echelle","prism_entry","prism_exit","camera_OAP"]+(["camera_fold"] if "camera_fold" in ctx else [])+["fixed_CCD"],"order":int(order),"wavelength_nm":float(wavelength_nm)}

def save_scene(ctx,scene,tag='formal'):
 p=EX/'raw'/f'route_c_scene_{tag}_v2.npz'; np.savez_compressed(p,task_id=np.asarray(TASK_ID),**{k:v for k,v in scene.items() if not isinstance(v,(int,float,str))});return p

def write_condition_raw(scene,rec,order,wavelength_nm,tag):
 base=EX/'raw'
 if tag.startswith('routec_fullband_camera_fold_v2'): base=base/'fullband_camera_fold_v2'
 base.mkdir(parents=True,exist_ok=True)
 p=base/f'route_c_{tag}_m{int(order):03d}_{float(wavelength_nm):.9f}nm_v2.npz'
 np.savez_compressed(p,task_id=np.asarray(TASK_ID),order=np.int16(order),wavelength_nm=np.float64(wavelength_nm),fiber_id=scene['fiber_id'],core_id=scene['core_id'],pupil_id=scene['pupil_id'],slice_id=scene['slice_id'],channel_id=scene['channel_id'],ray_id=scene['ray_id'],source_position_input_design_mm=scene['source_position_input_design_mm'],source_position_output_design_mm=scene['source_position_output_design_mm'],source_direction_design=scene['source_direction_design'],pupil_xy_parent_mm=scene['pupil_xy_parent_mm'],mirror_target_design_mm=scene['mirror_target_design_mm'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],full_NA_input_weight=scene['full_NA_input_weight'],weight_after_OAP=scene['weight_after_OAP'],weight_after_front_mask=scene['weight_after_front_mask'],loss_reason=scene['loss_reason'],position_design_mm=rec['position_design_mm'],direction_design=rec['direction_design'],weight_by_surface=rec['weight_by_surface'],alive_by_surface=rec['alive_by_surface'],ccd_uv_mm=rec['ccd_uv_mm'],pixel_index=rec['pixel_index'],ccd_inside=rec['ccd_inside'],early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'],condition_loss_reason=rec['loss_reason'],first_loss_surface_index=rec['first_loss_surface_index'],first_loss_surface=rec['first_loss_surface'],loss_position_design_mm=rec['loss_position_design_mm'])
 return p

def condition_metrics(scene,rec,order,wavelength_nm):
 rows=[]; fid=scene['fiber_id']; W=rec['weight_by_surface'];labels=['entrance_OAP_after_prefilter']+list(rec['model_surface_names'])
 for f in range(1,6):
  sel=fid==f;full=float(scene['full_NA_input_weight'][sel].sum());oap=float(scene['weight_after_OAP'][sel].sum());front=float(scene['weight_after_front_mask'][sel].sum())
  for j,name in enumerate(labels):
   rows.append({'order':int(order),'wavelength_nm':float(wavelength_nm),'fiber_id':f,'surface':name,'full_NA_denominator':1.0,'importance_quadrature_weight':full,'weight_after_OAP_full_source_fraction':oap,'weight_after_front_mask_full_source_fraction':front,'surface_weight_full_source_fraction':float(W[sel,j].sum()),'conditional_to_OAP':float(W[sel,j].sum()/oap) if oap else 0.,'positive_rays':int(np.sum(W[sel,j]>0)),'positive_inside_CCD':int(np.sum((W[sel,j]>0)&rec['ccd_inside'][sel])) if name=='fixed_CCD' else None})
 return rows
