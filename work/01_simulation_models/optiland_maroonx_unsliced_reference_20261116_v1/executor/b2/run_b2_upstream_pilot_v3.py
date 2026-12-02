from pathlib import Path
import json, math, hashlib, importlib.metadata, time, traceback
import numpy as np
from scipy.spatial.transform import Rotation
from optiland import optic
from optiland.rays import RealRays
from optiland.phase import LinearGratingPhaseProfile
from optiland.physical_apertures import OffsetRadialAperture, RectangularAperture

ROOT=Path(__file__).resolve().parents[5]
TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1'
EX=TASK/'executor'; B2=EX/'b2'; OUT=B2/'results'; LOG=B2/'logs'; CHECK=B2/'checkpoints'
PARAM=json.loads((B2/'stageB_b2_parameters_v1.json').read_text(encoding='utf-8'))
FIXED=json.loads((TASK/'review/native_relay_cross_smoke_v1.json').read_text(encoding='utf-8'))
M=PARAM['relay_M']; F=PARAM['fcol_mm']; OFF=PARAM['parent_oap_offset_mm']; G=PARAM['echelle_density_per_mm']; BLAZE=math.radians(PARAM['blaze_deg'])

def unit(v):
 v=np.asarray(v,dtype=np.float64);return v/np.linalg.norm(v,axis=-1,keepdims=True)
def state(r):return np.column_stack([np.asarray(r.x),np.asarray(r.y),np.asarray(r.z)]),np.column_stack([np.asarray(r.L),np.asarray(r.M),np.asarray(r.N)])
def rot_frame(fr):return Rotation.from_matrix(np.asarray(fr)).as_euler('xyz')
def add_surface(o,idx,center,frame,material='air',aperture=None,**kwargs):
 rx,ry,rz=rot_frame(frame);kw=dict(index=idx,surface_type='standard',x=float(center[0]),y=float(center[1]),z=float(center[2]),rx=float(rx),ry=float(ry),rz=float(rz),material=material)
 if aperture is not None:kw['aperture']=aperture
 kw.update(kwargs);o.surfaces.add(**kw)
def build_parent():
 o=optic.Optic(name='B2 finite parent OAP')
 o.surfaces.add(index=0,surface_type='standard',z=F,material='air')
 o.surfaces.add(index=1,surface_type='standard',z=0,radius=2*F,conic=-1,material='mirror',aperture=OffsetRadialAperture(PARAM['parent_oap_radius_mm'],offset_x=OFF,offset_y=0))
 return o.surfaces[1]
def build_echelle(center,m):
 R=Rotation.from_euler('x',math.radians(PARAM['echelle_fixed_rx_global_deg'])).as_matrix();N=R@np.array([math.sin(BLAZE),0,math.cos(BLAZE)]);X=R@np.array([math.cos(BLAZE),0,-math.sin(BLAZE)]);Y=np.cross(N,X);frame=np.column_stack([X,Y,N])
 o=optic.Optic(name=f'B2 native echelle m={m}')
 o.surfaces.add(index=0,surface_type='standard',z=-10000,material='air')
 add_surface(o,1,center,frame,'mirror',RectangularAperture(-PARAM['echelle_half_groove_mm'],PARAM['echelle_half_groove_mm'],-PARAM['echelle_half_cross_mm'],PARAM['echelle_half_cross_mm']),interaction_type='phase',phase_profile=LinearGratingPhaseProfile(period=1/G,angle=0,order=int(m),efficiency=1.0))
 return o.surfaces[1],frame

def build_plane(center,frame,material,aperture,name,**kwargs):
 o=optic.Optic(name=name);o.surfaces.add(index=0,surface_type='standard',z=-10000,material='air');add_surface(o,1,center,frame,material,aperture,**kwargs);return o.surfaces[1]

def disk(count,rlo,rhi,offset=0):
 k=np.arange(count,dtype=np.float64)+offset;rho=np.sqrt(rlo*rlo+(rhi*rhi-rlo*rlo)*(k+.5)/count);phi=(k*math.pi*(3-math.sqrt(5)))%(2*math.pi);return np.column_stack([rho*np.cos(phi),rho*np.sin(phi)])
def sample_case(lam):
 # Science quadrature: unchanged 32 core x 48 accepted + 48 rejected directions for five fibers.
 axis_point=unit(np.array([OFF,0.,OFF*OFF/(4*F)])-np.array([0.,0.,F]));ex=unit(np.cross(np.array([0.,1.,0.]),axis_point));ey=np.array([0.,1.,0.]);axis=axis_point
 core0=disk(32,0,.1);accepted=disk(48,0,PARAM['accepted_input_NA']/M);rejected=disk(48,PARAM['accepted_input_NA']/M,PARAM['source_NA']/M)
 pos=[];dire=[];fib=[];cid=[];aid=[];branch=[];weight=[];control=[];rayid=[];input_sines=[];output_sines=[];src_core_input=[]
 # stable identity: physical source ID encodes fiber/core/branch/angle.
 for f in range(1,6):
  cy=(f-3)*PARAM['fiber_pitch_mm']*M;core=core0*M+np.array([0.,cy]);orig=np.array([0.,0.,F])+core[:,0,None]*ex+core[:,1,None]*ey
  for bcode,(angs,accepted_branch,frac) in enumerate(((accepted,True,.4),(rejected,False,.6))):
   ds=unit(angs[:,0,None]*ex+angs[:,1,None]*ey+np.sqrt(1-np.sum(angs*angs,axis=1))[:,None]*axis)
   for c in range(32):
    for a in range(48):
     pos.append(orig[c]);dire.append(ds[a]);fib.append(f);cid.append(c);aid.append(a);branch.append(accepted_branch);weight.append(frac/(32*48));control.append(False);rayid.append(f*10**6+c*10**4+bcode*10**3+a);input_sines.append(angs[a]*M);output_sine # Full Cartesian geometry boundary: each fiber has core center + 32 circumference points,
 # crossed with angular center + 48 accepted-NA circumference directions = 33 x 49 controls.
 edge_phi=np.arange(32)*2*math.pi/32
 core_edge_input=.1*np.column_stack([np.cos(edge_phi),np.sin(edge_phi)])
 ang_phi=np.arange(48)*2*math.pi/48
 ang_edge_output=(PARAM['accepted_input_NA']/M)*np.column_stack([np.cos(ang_phi),np.sin(ang_phi)])
 core_control_input=np.vstack([np.array([[0.,0.]]),core_edge_input])
 angle_control_output=np.vstack([np.array([[0.,0.]]),ang_edge_output])
 for f in range(1,6):
  cy_input=(f-3)*PARAM['fiber_pitch_mm']
  for c in range(33):
   corexy_input=core_control_input[c]+np.array([0.,cy_input])
   corexy_output=corexy_input*M
   origin=np.array([0.,0.,F])+corexy_output[0]*ex+corexy_output[1]*ey
   for a in range(49):
    s=angle_control_output[a]
    dd=unit(s[0]*ex+s[1]*ey+math.sqrt(1-s@s)*axis)
    pos.append(origin);dire.append(dd);fib.append(f);cid.append(c-1);aid.append(a-1);branch.append(True);weight.append(0.0);control.append(True)
    rayid.append(9*10**8+f*10**6+c*10**3+a)
    input_sines.append(s*M);output_sines.append(s)
    src_core_input.append(core_control_input[c]);
a);input_sines.append(s*M);output_sines.append(s)
 pos=np.asarray(pos);dire=np.asarray(dire);weight=np.asarray(weight);fib=np.asarray(fib,np.int16);cid=np.asarray(cid,np.int16);aid=np.asarray(aid,np.int16);branch=np.asarray(branch,bool);control=np.asarray(control,bool);rayid=np.asarray(rayid,np.int64);input_sines=np.asarray(input_sines);output_sines=np.asarray(output_sines);src_core_input=np.asarray(src_core_input)
 intensity=np.where(control,1.0,np.where(branch,weight,0.0))
 rays=RealRays(x=pos[:,0],y=pos[:,1],z=pos[:,2],L=dire[:,0],M=dire[:,1],N=dire[:,2],intensity=intensity,wavelength=np.full(len(weight),lam/1000.0))
 ids={'ray_id':rayid,'fiber_id':fib,'core_id':cid,'angle_id':aid,'source_weight':weight,'is_geometry_control':control,'accepted_branch':branch,'source_lambda_nm':np.full(len(weight),lam),'echelle_order':np.full(len(weight),int(round(2e6*math.sin(BLAZE)/(G*lam))),np.int16),'source_position':pos,'source_direction':dire,'source_angle_input_sine_xy':input_sines,'source_angle_output_sine_xy':output_sines,'source_core_input_xy_mm':src_core_input}
 return rays,ids

def frame_coordinates(points,center,frame):return (points-np.asarray(center))@np.asarray(frame)
def run_case(case_id,lam,m):
 t0=time.time();rays,ids=sample_case(lam);count=len(ids['ray_id']);assert count==15360+5*33*49
 K=2e6*math.sin(BLAZE)*math.cos(math.radians(PARAM['echelle_fixed_rx_global_deg']))/G
 fsr_lo=K/(int(m)+.5);fsr_hi=K/(int(m)-.5)
 if lam<fsr_lo-1e-8 or lam>fsr_hi+1e-8:raise ValueError(f'lambda {lam} outside explicit order-{m} FSR [{fsr_lo},{fsr_hi}]')
 ids['echelle_order'][:]=int(m)
 if not np.all(ids['echelle_order']==m):raise AssertionError('order label mismatch')
 sci=~ids['is_geometry_control'];physical=sci;weight=ids['source_weight'];fib=ids['fiber_id'];accepted=ids['accepted_branch']&sci
 for k in range(1,6):
  sel=(fib==k)&physical
  if not(abs(weight[sel].sum()-1)<1e-12 and abs(weight[sel&ids['accepted_branch']].sum()-.4)<1e-12 and abs(weight[sel&~ids['accepted_branch']].sum()-.6)<1e-12):raise AssertionError('source weight invariant')
 p0,d0=state(rays);positions=[p0.copy()];directions=[d0.copy()];valids=[accepted|ids['is_geometry_control']];reasons=np.full(count,'',dtype='U56');reasons[~ids['accepted_branch']&physical]='front_stop_rejected';stages=[]
 parent=build_parent();Gpoint=np.array([OFF,0.,OFF*OFF/(4*F)+PARAM['echelle_distance_mm']]);echelle,eframe=build_echelle(Gpoint,m)
 alive=valids[0].copy()
 def trace(name,surf,aptype,center=None,frame=None):
  nonlocal alive
  before,db=state(rays);active_before=alive.copy();rays.i=np.where(active_before,np.where(ids['is_geometry_control'],1.0,weight),0.0);surf.trace(rays);pp,dd=state(rays);native=np.asarray(rays.i)>0;finite=np.isfinite(pp).all(1)&np.isfinite(dd).all(1);normerr=np.abs(np.linalg.norm(dd,axis=1)-1);tt=np.sum((pp-before)*db,axis=1);line_res=np.linalg.norm((pp-before)-tt[:,None]*db,axis=1)
  forward=np.isfinite(tt)&(tt>0)&finite&(normerr<1e-8)&(line_res<1e-7)
  alive=active_before&native&forward
  if center is not None:
   loc=frame_coordinates(pp,center,frame);inside=(np.abs(loc[:,0])<=PARAM['fold_half_u_mm']+1e-9)&(np.abs(loc[:,1])<=PARAM['fold_half_v_mm']+1e-9);alive &= inside
  else:loc=None
  lost=active_before&~alive
  reasons[lost]=name+'_native_or_aperture_or_geometry'
  rays.i=np.where(alive,np.where(ids['is_geometry_control'],1.,weight),0.)
  stages.append({'name':name,'input_active':int(active_before.sum()),'out_active':int(alive.sum()),'input_science_accepted_weight':float(weight[active_before&sci].sum()),'out_science_accepted_weight':float(weight[alive&sci].sum()),'lost_count':int(lost.sum()),'lost_geometry_control_count':int(np.sum(lost&ids['is_geometry_control'])),'min_forward_t_mm':float(np.min(tt[active_before&finite])) if np.any(active_before&finite) else None,'max_line_residual_mm':float(np.max(line_res[active_before&finite])) if np.any(active_before&finite) else None,'hit_bbox_world_mm':[np.min(pp[active_before],axis=0).tolist(),np.max(pp[active_before],axis=0).tolist()] if active_before.any() else None,'local_uv_bbox_mm':[np.min(loc[active_before,:2],axis=0).tolist(),np.max(loc[active_before,:2],axis=0).tolist()] if loc is not None and active_before.any() else None})
  positions.append(pp.copy());directions.append(dd.copy());valids.append(alive.copy())
 # Active requested path; no cross/prism/camera in B2.
 trace('primary_oap',parent,'offset_oap')
 trace('echelle',echelle,'rect_echelle')
 trace('primary_oap_return',parent,'offset_oap')
 fixed=json.loads((TASK/'review/native_relay_cross_smoke_v1.json').read_text(encoding='utf-8'));foldcenter=np.asarray(fixed['fold_center_mm']);foldnormal=unit(fixed['fold_normal']);foldU=unit(np.array([1.,0.,0.])-foldnormal*np.dot(foldnormal,[1.,0.,0.]));foldV=np.cross(foldnormal,foldU);foldframe=np.column_stack([foldU,foldV,foldnormal]);fold=build_plane(foldcenter,foldframe,'mirror',RectangularAperture(-PARAM['fold_half_u_mm'],PARAM['fold_half_u_mm'],-PARAM['fold_half_v_mm'],PARAM['fold_half_v_mm']),'B2 fixed fold')
 # Fixed primary forward and echelle-return segments are checked against fold's opaque backside slab.
 # Fold coating face is at n.(x-C)=0 and opaque slab extends along +normal 0..30mm.
 p2,d2=state(rays); # currently echelle output, before primary return trace is captured below via geometry sequence in independent segment check
 trace('fixed_fold',fold,'rect_fold',foldcenter,foldframe)
 relay_axis=np.array([0.,-1.,0.]);relay_x=np.array([-1.,0.,0.]);relay_y=np.cross(relay_axis,relay_x);relay_vertex=foldcenter-F*relay_axis;relay=build_plane(relay_vertex,np.column_stack([relay_x,relay_y,relay_axis]),'mirror',OffsetRadialAperture(PARAM['relay_oap_radius_mm'],offset_x=OFF,offset_y=0),'B2 native relay OAP',radius=2*F,conic=-1)
 trace('relay_oap',relay,'offset_oap')
 # Geometric controls remain active at zero scientific weight; assess all final endpoint boundaries.
 pfinal,dfinal=state(rays); finalvalid=valids[-1];ctrl=ids['is_geometry_control'];
 # Opaque fold backing collision on physical segments is recorded analytically for science and control rays.
 # Determine ray intersection with slab halfspaces from surface side and direction; use ray segment arrays.
 # The fold slab only occupies its declared rectangular aperture behind the coated face.
 fold_local_before=(positions[3]-foldcenter)@foldframe;fold_local_after=(positions[4]-foldcenter)@foldframe
 # Record the geometric body definition explicitly; exact segment collision audit below uses segment clipping against box.
 def segment_box_collision(pA,pB,center,frame,halfU,halfV,thick):
  x0=(pA-center)@frame;x1=(pB-center)@frame;delta=x1-x0;lo=np.zeros(len(pA));hi=np.ones(len(pA));ok=np.ones(len(pA),bool)
  bounds=[(-halfU,halfU),(-halfV,halfV),(0.,thick)]
  for ax,(mn,mx) in enumerate(bounds):
   parallel=np.abs(delta[:,ax])<1e-14;ok &= (~parallel)|((x0[:,ax]>=mn)&(x0[:,ax]<=mx));den=np.where(parallel,1.,delta[:,ax]);t1=(mn-x0[:,ax])/den;t2=(mx-x0[:,ax])/den;lo=np.maximum(lo,np.where(parallel,0.,np.minimum(t1,t2)));hi=np.minimum(hi,np.where(parallel,1.,np.maximum(t1,t2)))
  return ok&(hi>=lo)&(hi>=0)&(lo<=1)
 backing_collision=np.zeros(count,bool)
 # Primary reflection to echelle segment index 1->2 and echelle return to fold segment 2->3.
 for ia,ib in [(1,2),(2,3)]:backing_collision |= segment_box_collision(positions[ia],positions[ib],foldcenter,foldframe,PARAM['fold_half_u_mm'],PARAM['fold_half_v_mm'],PARAM['opaque_backing_thickness_mm'])
 # Per fiber scientific weights at each stage and control survivors.
 perfiber=[]
 for k in range(1,6):
  fm=fib==k;wm=fm&sci;perfiber.append({'fiber_id':k,'full_source_weight':float(weight[wm].sum()),'accepted_input_weight':float(weight[wm&ids['accepted_branch']].sum()),'stage_weights':[float(weight[wm&v].sum()) for v in valids],'lost_by_stage':[float(weight[wm&(valids[j])].sum()-weight[wm&valids[j+1]].sum()) for j in range(len(stages))],'geometry_controls':int(np.sum(fm&ctrl)),'geometry_controls_final_alive':int(np.sum(fm&ctrl&finalvalid))})
 folduv=(positions[4]-foldcenter)@foldframe
 summary={'task_id':PARAM['task_id'],'stage':'B2_ONLY','case_id':case_id,'wavelength_nm':float(lam),'order':int(m),'design_center_K_mm_nm':float(2e6*math.sin(BLAZE)*math.cos(math.radians(PARAM['echelle_fixed_rx_global_deg']))/G),'Littrow_A0_K_mm_nm':float(2e6*math.sin(BLAZE)/G),'order_source':'explicit case order checked against its FSR; scalar m passed into freshly constructed native LinearGratingPhaseProfile; at shared FSR boundary adjacent order cases are both retained','ray_records_total':count,'physical_source_records':int(sci.sum()),'geometry_control_records':int(ctrl.sum()),'geometry_controls_per_fiber':1617,'geometry_control_grid':'(core center + 32 core-edge) x (angular center + 48 NA-acceptance-edge); all zero source_weight and positive native trace intensity','accepted_science_weight_total':float(weight[accepted].sum()),'rejected_science_weight_total':float(weight[sci&~ids['accepted_branch']].sum()),'stage_order':['source','primary_oap','echelle','primary_oap_return','fixed_fold','relay_oap'],'stages':stages,'per_fiber':perfiber,'fold_local_uv_final_bbox_mm':[np.min(folduv[finalvalid,:2],axis=0).tolist(),np.max(folduv[finalvalid,:2],axis=0).tolist()] if finalvalid.any() else None,'fold_fixed_half_clear_mm':[PARAM['fold_half_u_mm'],PARAM['fold_half_v_mm']],'fold_center_mm':foldcenter.tolist(),'fold_normal_global':foldnormal.tolist(),'fold_frame_global_columns':foldframe.tolist(),'relay_oap_vertex_mm':relay_vertex.tolist(),'relay_oap_frame_global_columns':np.column_stack([relay_x,relay_y,relay_axis]).tolist(),'primary_oap_vertex_mm':[0.0,0.0,0.0],'primary_oap_parent_axis_global':[0.0,0.0,1.0],'echelle_center_mm':Gpoint.tolist(),'echelle_frame_global_columns':eframe.tolist(),'opaque_body_definitions':PARAM['opaque_backing_definition'],'opaque_backing_thickness_mm':PARAM['opaque_backing_thickness_mm'],'fold_backing_collision_records_segments_primary_to_echelle_echelle_to_fold':int(backing_collision.sum()),'relay_output_positions_field':'stored in raw positions[:, -1, :]','relay_output_directions_field':'stored in raw directions[:, -1, :]','valid_final_all_geometry_controls':bool(np.all(finalvalid[ctrl])),'no_revival_rejected_source':bool(not np.any(np.stack(valids,axis=1)[~ids['accepted_branch']&sci])),'case_elapsed_s':time.time()-t0,'scope':'B2 finite upstream pilot only; no prism, camera, CCD, full-band convergence or efficiency.'}
 raw=OUT/f'B2_{case_id}_m{int(m):03d}_l{lam:.9f}nm_v1.npz';js=OUT/f'B2_{case_id}_m{int(m):03d}_l{lam:.9f}nm_v1.json'
 np.savez_compressed(raw,**ids,positions=np.stack(positions,axis=1),directions=np.stack(directions,axis=1),valid=np.stack(valids,axis=1),loss_reason=reasons,fold_backing_collision=backing_collision,source_row_id=ids['ray_id'])
 js.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 return summary,raw,js

if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--case-id',default='smoke_m61_402p695881');ap.add_argument('--wavelength',type=float,default=402.69588141772);ap.add_argument('--order',type=int,default=61);a=ap.parse_args()
 try:
  s,r,j=run_case(a.case_id,a.wavelength,a.order);print(json.dumps({'case':s['case_id'],'rays':s['ray_records_total'],'final_active':s['stages'][-1]['out_active'],'geometry_controls_final':s['valid_final_all_geometry_controls'],'raw':r.as_posix(),'summary':j.as_posix()},ensure_ascii=False))
 except Exception as e:
  (LOG/f'failure_{a.case_id}.json').write_text(json.dumps({'case_id':a.case_id,'lambda_nm':a.wavelength,'m':a.order,'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');raise
