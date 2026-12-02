from __future__ import annotations
import json, math, hashlib, importlib.metadata, sys, time
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from optiland import optic
from optiland.rays import RealRays
from optiland.materials import IdealMaterial
from optiland.phase import LinearGratingPhaseProfile
from optiland.physical_apertures import OffsetRadialAperture, RectangularAperture

TASK=Path(__file__).resolve().parents[1]
ROOT=TASK.parents[3]
EX=TASK/'executor'; OUT=EX/'results'; LOG=EX/'logs'; FIG=EX/'figures'
for p in (OUT,LOG,FIG): p.mkdir(parents=True,exist_ok=True)
PARAM=json.loads((EX/'stageB_seed40_native_parameters_v1.json').read_text(encoding='utf-8'))
MAT=json.loads((EX/'caf2_source_reference.json').read_text(encoding='utf-8-sig'))

def unit(v):
    v=np.asarray(v,dtype=float); return v/np.linalg.norm(v,axis=-1,keepdims=True)
def state(r): return np.column_stack([r.x,r.y,r.z]),np.column_stack([r.L,r.M,r.N])
def rot_frame(frame): return Rotation.from_matrix(np.asarray(frame)).as_euler('xyz')
def add_surface(o,idx,center,frame,material='air',aperture=None,**kwargs):
    rx,ry,rz=rot_frame(frame)
    kw=dict(index=idx,surface_type='standard',x=float(center[0]),y=float(center[1]),z=float(center[2]),rx=float(rx),ry=float(ry),rz=float(rz),material=material)
    if aperture is not None: kw['aperture']=aperture
    kw.update(kwargs); o.surfaces.add(**kw)

def build_parent():
    f=PARAM['fcol_mm']; off=PARAM['parent_oap_offset_mm']
    o=optic.Optic(name='Stage B native parent OAP finite reflective collimator')
    o.surfaces.add(index=0,surface_type='standard',z=f,material='air',comment='finite source focal plane; full fiber image plane')
    o.surfaces.add(index=1,surface_type='standard',z=0,radius=2*f,conic=-1,material='mirror',aperture=OffsetRadialAperture(PARAM['parent_oap_radius_mm'],offset_x=off,offset_y=0),comment='parent paraboloid OAP; finite clear aperture')
    return o.surfaces[1]

def build_echelle(center,rx_global,order):
    a=math.radians(PARAM['blaze_deg']); rot=Rotation.from_euler('x',math.radians(rx_global)).as_matrix()
    N=rot@np.array([math.sin(a),0,math.cos(a)]); X=rot@np.array([math.cos(a),0,-math.sin(a)]); Y=np.cross(N,X)
    frame=np.column_stack([X,Y,N]); o=optic.Optic(name='Stage B native plane reflective Echelle')
    o.surfaces.add(index=0,surface_type='standard',z=-10000,material='air')
    add_surface(o,1,center,frame,material='mirror',aperture=RectangularAperture(-PARAM['echelle_half_groove_mm'],PARAM['echelle_half_groove_mm'],-PARAM['echelle_half_cross_mm'],PARAM['echelle_half_cross_mm']),interaction_type='phase',phase_profile=LinearGratingPhaseProfile(period=1/PARAM['echelle_density_per_mm'],angle=0.,order=int(order),efficiency=1.0),comment='native Optiland phase interaction; set integer order per wavelength branch')
    return o.surfaces[1],frame

def build_plane(center,frame,material,aperture,comment,interaction_type=None,phase_profile=None,radius=None,conic=None):
    o=optic.Optic(name=comment); o.surfaces.add(index=0,surface_type='standard',z=-10000,material='air')
    kw={}
    if interaction_type: kw.update(interaction_type=interaction_type,phase_profile=phase_profile)
    if radius is not None: kw.update(radius=radius,conic=conic)
    add_surface(o,1,center,frame,material=material,aperture=aperture,comment=comment,**kw)
    return o.surfaces[1]

def ca_index(lam_nm):
    w=(float(lam_nm)/1000.)**2
    return math.sqrt(1+sum(a*w/(w-b) for a,b in zip(MAT['A'],MAT['B_um2'])))
def cross_frame(axis,U):
    axis=unit(axis); U=unit(U-axis*np.dot(U,axis)); V=np.cross(axis,U)
    return np.column_stack([U,V,axis])
def refract(d,N,ratio):
    d=np.asarray(d); c=d@N; t=ratio*(d-c[:,None]*N); rad=1-np.sum(t*t,axis=1)
    if np.any(rad<0): return None,rad
    return t+np.sqrt(np.maximum(rad,0))[:,None]*N,rad

def make_source(lam_nm, core_n=32, angle_n=48):
    # Source-side uniform radiance in core area and direction-cosine area.
    # The ideal frontend relay magnifies positions by M and divides angular sines by M.
    f=PARAM['fcol_mm']; M=PARAM['relay_M']; pitch=PARAM['fiber_pitch_mm']; off=PARAM['parent_oap_offset_mm']
    focal=np.array([0.,0.,f]); mirror_point=np.array([off,0.,off*off/(4*f)])
    axis=unit(mirror_point-focal); ex=unit(np.cross(np.array([0.,1.,0.]),axis)); ey=np.array([0.,1.,0.])
    def disk(count,rlo,rhi,offset=0):
        k=np.arange(count)+offset
        rho=np.sqrt(rlo*rlo+(rhi*rhi-rlo*rlo)*(k+.5)/count)
        phi=(k*math.pi*(3-math.sqrt(5)))%(2*math.pi)
        return np.column_stack([rho*np.cos(phi),rho*np.sin(phi)])
    # Uniform-area full 200 um core.
    core0=disk(core_n,0.,.1)
    core=core0*M
    na_full=PARAM['source_NA']/M
    na_acc=PARAM['accepted_input_NA']/M
    accepted=disk(angle_n,0.,na_acc)
    rejected=disk(angle_n,na_acc,na_full,offset=angle_n)
    pos=[];dire=[];fid=[];cid=[];aid=[];acc=[];branch=[];w=[];src_core=[];src_ang=[]
    for fiber in range(1,6):
        cy=(fiber-3)*pitch*M
        cxy=core+np.array([0.,cy])
        origin=focal+cxy[:,0,None]*ex+cxy[:,1,None]*ey
        for label,angs,frac in [('accepted',accepted,.4),('rejected',rejected,.6)]:
            dirs=unit(angs[:,0,None]*ex+angs[:,1,None]*ey+np.sqrt(1-np.sum(angs*angs,axis=1))[:,None]*axis)
            n=core_n*angle_n
            pos.extend(np.repeat(origin,angle_n,axis=0))
            dire.extend(np.tile(dirs,(core_n,1)))
            fid.extend([fiber]*n);cid.extend(np.repeat(np.arange(core_n),angle_n));aid.extend(np.tile(np.arange(angle_n),core_n))
            acc.extend([label=='accepted']*n);branch.extend([label]*n)
            w.extend([frac/n]*n);src_core.extend(np.repeat(core0,angle_n,axis=0));src_ang.extend(np.tile(angs,(core_n,1)))
    pos=np.asarray(pos);dire=np.asarray(dire);w=np.asarray(w);acc=np.asarray(acc,dtype=bool)
    rays=RealRays(x=pos[:,0],y=pos[:,1],z=pos[:,2],L=dire[:,0],M=dire[:,1],N=dire[:,2],intensity=w*acc.astype(float),wavelength=np.full(len(w),lam_nm/1000.))
    m=round(2e6*math.sin(math.radians(PARAM['blaze_deg']))/(PARAM['echelle_density_per_mm']*lam_nm))
    ids=dict(fiber_id=np.asarray(fid,dtype=np.int16),core_id=np.asarray(cid,dtype=np.int16),angle_id=np.asarray(aid,dtype=np.int16),accepted_branch=acc,branch=np.asarray(branch),source_weight=w,source_position=pos,source_direction=dire,source_lambda_nm=np.full(len(w),lam_nm),source_core_input_xy_mm=np.asarray(src_core),source_angle_input_sine_xy=np.asarray(src_ang),echelle_order=np.full(len(w),m,dtype=np.int16))
    return rays,ids

def trace_one(lam_nm, core_n=32, angle_n=48, echelle_orders=None, full_chain=False):
    t0=time.time(); rays,ids=make_source(lam_nm,core_n,angle_n); n=len(ids['source_weight'])
    for fiber in range(1,6):
        wf=ids['source_weight'][ids['fiber_id']==fiber]; wa=ids['source_weight'][(ids['fiber_id']==fiber)&ids['accepted_branch']]; wr=ids['source_weight'][(ids['fiber_id']==fiber)&(~ids['accepted_branch'])]
        if not (abs(wf.sum()-1)<1e-12 and abs(wa.sum()-.4)<1e-12 and abs(wr.sum()-.6)<1e-12): raise AssertionError('Source quadrature weights do not sum to 1/.4/.6')
    p0,d0=state(rays); pos=[p0.copy()];dirs=[d0.copy()]; valid=[np.asarray(ids['accepted_branch']).copy()]; reasons=np.full(n,'',dtype='U48'); reasons[~ids['accepted_branch']]='front_stop_rejected'; stages=[]
    parent=build_parent(); off=PARAM['parent_oap_offset_mm'];f=PARAM['fcol_mm'];a=math.radians(PARAM['blaze_deg'])
    G=np.array([off,0.,off*off/(4*f)])+np.array([0.,0.,PARAM['echelle_distance_mm']])
    # chief incidence direction aims from center OAP to grating, included 0.5deg global x separation.
    m0=round(2e6*math.sin(a)/(PARAM['echelle_density_per_mm']*lam_nm))
    echelle,eframe=build_echelle(G,PARAM['echelle_fixed_rx_global_deg'],m0)
    # branch order from Littrow order and wavelength, caller can override.
    if echelle_orders is None:
        m0=round(2e6*math.sin(a)/(PARAM['echelle_density_per_mm']*lam_nm))
        echelle_orders=np.full(n,m0,dtype=int)
    else: echelle_orders=np.asarray(echelle_orders,dtype=int)
    # Surface interaction profile is scalar order; group by requested order if needed.
    def trace_surface(name,surf):
        before,db=state(rays); alive_before=np.asarray(rays.i)>0; surf.trace(rays); pp,dd=state(rays); alive=np.asarray(rays.i)>0
        delta=pp-before; tt=np.sum(delta*db,axis=1); residual=np.linalg.norm(delta-tt[:,None]*db,axis=1)
        nonpositive=alive_before & (~np.isfinite(tt) | (tt<=0))
        reasons[nonpositive]=name+'_nonpositive_t'
        if np.any(nonpositive):
            np.savez_compressed(OUT/f'stageB_failure_{name}_lambda{lam_nm:g}_v3.npz',**ids,positions=np.stack(pos+[pp.copy()],axis=1),directions=np.stack(dirs+[dd.copy()],axis=1),valid=np.stack(valid+[alive],axis=1),loss_reason=reasons)
            raise RuntimeError(f'{name}: non-positive or non-finite forward intersection for {int(nonpositive.sum())} rays; failure checkpoint saved')
        newly=alive_before & ~alive; reasons[newly]=name+'_aperture_or_branch'
        stages.append(dict(name=name,min_t_mm=float(np.nanmin(tt[alive_before])) if alive_before.any() else None,max_t_mm=float(np.nanmax(tt[alive_before])) if alive_before.any() else None,max_line_residual_mm=float(np.nanmax(residual[alive_before])) if alive_before.any() else None,alive=int(alive.sum()),input_alive=int(alive_before.sum()),weight_in=float(np.sum(ids['source_weight'][alive_before])),weight_out=float(np.sum(ids['source_weight'][alive])),bbox_mm=[np.nanmin(pp[alive],axis=0).tolist(),np.nanmax(pp[alive],axis=0).tolist()] if alive.any() else None))
        pos.append(pp.copy());dirs.append(dd.copy());valid.append(alive.copy())
    # Need physically accurate echelle order varies with lambda group but fixed for one call.
    echelle.interaction_model.phase_profile=LinearGratingPhaseProfile(period=1/PARAM['echelle_density_per_mm'],angle=0.,order=int(echelle_orders[0]),efficiency=1.0)
    trace_surface('collimator_forward',parent)
    trace_surface('echelle',echelle)
    trace_surface('collimator_return',parent)
    p,d=state(rays); tt=(f-p[:,2])/d[:,2]; intermediate=p+tt[:,None]*d
    alive=np.asarray(rays.i)>0
    # Fixed fold: center on chief-ray z=f crossing; normal bisects actual chief incoming/outgoing toward +Y.
    fixed=json.loads((TASK/'review/native_relay_cross_smoke_v1.json').read_text(encoding='utf-8'))
    chief=np.asarray(fixed['fold_center_mm']); normal=unit(np.asarray(fixed['fold_normal']))
    outaxis=np.array([0.,1.,0.])
    U=unit(np.array([1.,0.,0.])-normal*np.dot(normal,[1.,0.,0.]));V=np.cross(normal,U);foldframe=np.column_stack([U,V,normal])
    foldcenter=chief.copy();fold=build_plane(foldcenter,foldframe,'mirror',RectangularAperture(-PARAM['fold_half_u_mm'],PARAM['fold_half_u_mm'],-PARAM['fold_half_v_mm'],PARAM['fold_half_v_mm']),'fixed intermediate-image fold mirror')
    trace_surface('fold_mirror',fold)
    # OAP relay: parent paraboloid with axis -Y, vertex 2f from field image and off-axis patch on -X side.
    relay_axis=np.array([0.,-1.,0.]);relay_x=np.array([-1.,0.,0.]);relay_y=np.cross(relay_axis,relay_x)
    relay_vertex=foldcenter-f*relay_axis; sag=off*off/(4*f); relay_patch=relay_vertex+off*relay_x+sag*relay_axis
    relayframe=np.column_stack([relay_x,relay_y,relay_axis]); relay=build_plane(relay_vertex,relayframe,'mirror',OffsetRadialAperture(PARAM['relay_oap_radius_mm'],offset_x=off,offset_y=0),'native pupil relay OAP',radius=2*f,conic=-1)
    trace_surface('relay_oap',relay)
    p,d=state(rays); white_pupil=relay_vertex+2*f*relay_axis
    wp_t=((white_pupil-p)@relay_axis)/(d@relay_axis); wp=p+wp_t[:,None]*d
    out={'task_id':PARAM['task_id'],'wavelength_nm':float(lam_nm),'core_n':core_n,'angle_n_per_branch':angle_n,'ray_count':n,'weights_per_fiber':{str(i):float(ids['source_weight'][ids['fiber_id']==i].sum()) for i in range(1,6)},'stages':stages,'intermediate_image':{'plane_z_mm':f,'bbox_mm':[np.min(intermediate[alive],axis=0).tolist(),np.max(intermediate[alive],axis=0).tolist()],'center_fiber_xyz_mm':chief.tolist(),'minimum_forward_t_mm':float(np.min(tt[alive]))},'fold':{'center_mm':foldcenter.tolist(),'normal_global':normal.tolist(),'frame_global':foldframe.tolist()},'relay_oap':{'vertex_mm':relay_vertex.tolist(),'offaxis_patch_center_mm':relay_patch.tolist(),'frame_global':relayframe.tolist(),'diagnostic_2f_plane_mm':white_pupil.tolist(),'diagnostic_2f_plane_status':'reference observation plane only; not yet validated as a physical pupil plane','white_pupil_bbox_mm':[np.min(wp[alive],axis=0).tolist(),np.max(wp[alive],axis=0).tolist()]},'source_accepted_weight':float(ids['source_weight'][ids['accepted_branch']].sum()),'source_rejected_weight':float(ids['source_weight'][~ids['accepted_branch']].sum()),'source_accepted_NA_output':PARAM['accepted_input_NA']/PARAM['relay_M'],'source_full_NA_output':PARAM['source_NA']/PARAM['relay_M'],'native_optical_chain_ready_to_cross':bool(np.all(valid[-1][ids['accepted_branch']])),'elapsed_s':time.time()-t0,'scope':'B upstream native pilot only; no CaF2 cross/camera/CCD yet.'}
    np.savez_compressed(OUT/f'stageB_upstream_lambda{lam_nm:g}_v3.npz',**ids,positions=np.stack(pos,axis=1),directions=np.stack(dirs,axis=1),valid=np.stack(valid,axis=1),loss_reason=reasons,intermediate_plane_positions=intermediate,white_pupil_reference_positions=wp)
    (OUT/f'stageB_upstream_lambda{lam_nm:g}_v3.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return out

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--wavelength',type=float,default=402.69588141772);ap.add_argument('--core-n',type=int,default=32);ap.add_argument('--angle-n',type=int,default=48);args=ap.parse_args()
    result=trace_one(args.wavelength,args.core_n,args.angle_n)
    print(json.dumps(result,ensure_ascii=False))
