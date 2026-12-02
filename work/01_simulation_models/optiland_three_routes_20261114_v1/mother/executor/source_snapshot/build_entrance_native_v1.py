from __future__ import annotations
import csv, hashlib, importlib.metadata, importlib.util, json, math, sys, time, warnings
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
TASK=ROOT/'work/01_simulation_models/optiland_five_fiber_entrance40_200mm_20261112_v1'
DISPATCH=TASK/'dispatch'
CAMERA=ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'
sys.path.insert(0,str(CAMERA))
import build_camera_model as cm
from optiland import optic
from optiland.rays import RealRays
from optiland.physical_apertures import OffsetRadialAperture
PREV=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor'
spec=importlib.util.spec_from_file_location('entrance_screen',PREV/'run_camera_focus_screen_v5.py')
screen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=screen;spec.loader.exec_module(screen)
for d in ('raw','logs','checkpoints','figures','models'): (OUT/d).mkdir(exist_ok=True)
def unit(x):
 a=np.asarray(x,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o): Path(p).write_text(json.dumps(o,indent=2,ensure_ascii=False,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x)),encoding='utf-8')
def verify_inputs():
 candidate=json.loads((DISPATCH/'candidate_entrance75_v1.json').read_text(encoding='utf-8')); fi=json.loads((DISPATCH/'frozen_inputs_v1.json').read_text(encoding='utf-8'))
 for row in fi['inputs']:
  p=ROOT/row['path']
  if not p.exists() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']: raise RuntimeError('frozen input mismatch '+str(p))
 pre=json.loads((TASK/'review'/'entrance_preflight_v1.json').read_text(encoding='utf-8'))
 return candidate,fi,pre
def make_context():
 candidate,fi,pre=verify_inputs()
 P,Dp,mat,mapping,intervals=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,Dp);H=np.asarray(F['H'],float);si=unit(F['si'])
 ai=unit(np.array([-math.cos(math.radians(46)),0,math.sin(math.radians(46))]));ci=unit(np.cross(si,ai));B=np.column_stack([ai,ci,si])
 f=75.;R=150.;offset=25.;sag=offset**2/(4*f);patch=-100.*si;vertex=patch-offset*ai-sag*si
 source_center=vertex+f*si
 source_n_parent=unit(np.array([offset,0.,sag-f]));ey_parent=np.array([0.,1.,0.]);ex_parent=unit(np.cross(ey_parent,source_n_parent))
 source_n=unit(B@source_n_parent);ex=unit(B@ex_parent);ey=unit(B@ey_parent)
 return {'candidate':candidate,'frozen_inputs':fi,'preflight':pre,'P':P,'Dp':Dp,'mat':mat,'F':F,'intervals':intervals,'H':H,'si':si,'ai':ai,'ci':ci,'B':B,'f':f,'R':R,'offset':offset,'sag':sag,'patch_design':patch,'vertex_design':vertex,'source_center_design':source_center,'source_normal_parent':source_n_parent,'source_normal_design':source_n,'source_ex_design':ex,'source_ey_design':ey,'camera':candidate['unchanged_downstream']['camera'],'detector':candidate['unchanged_downstream']['detector'],'faces':[(np.asarray(x['normal_design'],float),np.asarray(x['center_design_mm'],float),bool(x['entry_to_caf2'])) for x in candidate['unchanged_downstream']['spectral_system']['prism_pose']]}
def create_oap(ctx):
 H=ctx['H'];B=ctx['B'];vertex=ctx['vertex_design'];src=ctx['source_center_design'];normal=ctx['source_normal_design'];ex=ctx['source_ex_design'];ey=ctx['source_ey_design']
 src_basis=np.column_stack([ex,ey,normal]); e0=Rotation.from_matrix(H.T@src_basis).as_euler('xyz');e1=Rotation.from_matrix(H.T@B).as_euler('xyz');p0=H.T@src;p1=H.T@vertex
 o=optic.Optic(name='TASK entrance native OAP f75 R150 offset25')
 o.surfaces.add(index=0,surface_type='standard',x=float(p0[0]),y=float(p0[1]),z=float(p0[2]),rx=float(e0[0]),ry=float(e0[1]),rz=float(e0[2]),comment='Physical five-fiber facet reference plane')
 o.surfaces.add(index=1,surface_type='standard',x=float(p1[0]),y=float(p1[1]),z=float(p1[2]),rx=float(e1[0]),ry=float(e1[1]),rz=float(e1[2]),radius=ctx['R'],conic=-1.0,material='mirror',aperture=OffsetRadialAperture(12.5,offset_x=25.,offset_y=0.),comment='Native Standard parent paraboloid R=+150 k=-1; projected clear disk 25mm centered at x=25mm')
 return o
def core_disk(nr,na,radius=.1):
 return np.asarray([(radius*math.sqrt((i+.5)/nr)*math.cos(2*math.pi*j/na),radius*math.sqrt((i+.5)/nr)*math.sin(2*math.pi*j/na)) for i in range(nr) for j in range(na)],float)
def direction_disk(nr,na,NA=.22):
 return np.asarray([(NA*math.sqrt((i+.5)/nr)*math.cos(2*math.pi*j/na),NA*math.sqrt((i+.5)/nr)*math.sin(2*math.pi*j/na)) for i in range(nr) for j in range(na)],float)
def source_points(ctx,fiber_ids,core):
 th=math.radians(-15.); c=math.cos(th);s=math.sin(th);rot=np.array([[c,-s],[s,c]])
 centers=np.array([-1.6,-.8,0.,.8,1.6]); out=[];fid=[];cid=[]
 for f in fiber_ids:
  for j,xy in enumerate(core):
   uv=rot@(np.array([centers[f-1],0.])+xy);out.append(ctx['source_center_design']+uv[0]*ctx['source_ex_design']+uv[1]*ctx['source_ey_design']);fid.append(f);cid.append(j)
 return np.asarray(out),np.asarray(fid,np.int8),np.asarray(cid,np.int16)
def trace_front(ctx, source_pos_design, directions_design, wavelength_nm=400.):
 H=ctx['H'];o=create_oap(ctx);p=(H.T@np.asarray(source_pos_design).T).T;d=(H.T@np.asarray(directions_design).T).T
 r=RealRays(x=p[:,0],y=p[:,1],z=p[:,2],L=d[:,0],M=d[:,1],N=d[:,2],intensity=np.ones(len(p)),wavelength=np.full(len(p),wavelength_nm/1000.))
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  for surface in o.surfaces: surface.trace(r)
 hit_opt=np.column_stack([r.x,r.y,r.z]);out_opt=np.column_stack([r.L,r.M,r.N]);hit_design=(H@hit_opt.T).T;out_design=unit((H@out_opt.T).T)
 q=(ctx['B'].T@(hit_design-ctx['vertex_design']).T).T
 sag=q[:,0]**2/(4*ctx['f'])+q[:,1]**2/(4*ctx['f']);on_surface=np.abs(q[:,2]-sag)<1e-6
 aperture=((q[:,0]-25.)**2+q[:,1]**2)<=12.5**2+1e-7
 accepted=(np.asarray(r.i)>0)&on_surface&aperture
 reason=np.full(len(p),'accepted',dtype='U32');reason[~on_surface]='no_native_intersection';reason[on_surface&~aperture]='finite_OAP_aperture';reason[(np.asarray(r.i)<=0)&on_surface&aperture]='native_trace_invalid'
 return {'source_position_design_mm':np.asarray(source_pos_design),'source_direction_design':unit(directions_design),'mirror_hit_design_mm':hit_design,'mirror_hit_parent_xyz_mm':q,'mirror_output_direction_design':out_design,'native_weight_after_mirror':np.asarray(r.i,float).copy(),'accepted':accepted,'loss_reason':reason}
def model_cfg(ctx):
 return {'task_id':'TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01','entrance':{'surface_type':'native Optiland standard conic mirror','f_parent_mm':75.,'R_parent_mm':150.,'conic':-1.,'offset_x_mm':25.,'clear_diameter_mm':25.,'patch_center_design_mm':ctx['patch_design'],'vertex_design_mm':ctx['vertex_design'],'parent_axes_design_columns':[ctx['ai'],ctx['ci'],ctx['si']],'source_center_design_mm':ctx['source_center_design'],'source_normal_parent':ctx['source_normal_parent'],'source_normal_design':ctx['source_normal_design'],'source_ex_design':ctx['source_ex_design'],'source_ey_design':ctx['source_ey_design'],'center_to_grating_distance_mm':100.,'ray_flow':'physical fiber facets -> finite OAP native mirror -> frozen echelle/prism/OAP/CCD'},'source':{'fiber_count':5,'centers_du_mm':[-1.6,-.8,0,.8,1.6],'core_diameter_um':200,'outer_diameter_um':400,'NA':.22,'source_transform_deg':-15,'transform_applied_once':True,'isotropic_M':1.},'fixed_downstream':{'order_count':88,'orders':[44,131],'band_nm':[200,600],'collimator_metadata_replaced_by_physical_OAP':True,'single_prism_faces_mm':[50,40],'camera':ctx['camera'],'detector':ctx['detector'],'no_size_changes':True},'power':{'full_NA_normalization_per_fiber':1.,'direction_sampling':'uniform equal-area in q=(sin(theta)cos(phi),sin(theta)sin(phi)) disk; cos(theta)dOmega equals dq_x dq_y','no_extra_3.58_percent_factor':True}}
if __name__=='__main__':
 ctx=make_context();dump(OUT/'models'/'optiland_entrance75_model_v1.json',model_cfg(ctx))
 p=ctx['source_center_design'][None,:];d=ctx['source_normal_design'][None,:];res=trace_front(ctx,p,d)
 control={'patch_center_error_mm':float(np.linalg.norm(res['mirror_hit_design_mm'][0]-ctx['patch_design'])),'reflected_direction_error_from_si':float(np.linalg.norm(res['mirror_output_direction_design'][0]-ctx['si'])),'native_alive':bool(res['accepted'][0]),'power':float(res['native_weight_after_mirror'][0])}
 dump(OUT/'checkpoints'/'native_axis_control_v1.json',control);print(json.dumps(control,indent=2))
