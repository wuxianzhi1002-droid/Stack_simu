from pathlib import Path
import json,math,numpy as np
from scipy.spatial.transform import Rotation
from optiland import optic
from optiland.rays import RealRays
from optiland.materials import IdealMaterial
from optiland.physical_apertures import OffsetRadialAperture,RectangularAperture
from optiland.phase import LinearGratingPhaseProfile
T=Path(__file__).resolve().parents[1]
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def state(r):return np.column_stack([r.x,r.y,r.z]),np.column_stack([r.L,r.M,r.N])
def surface(center,frame,material,aperture,**kwargs):
 o=optic.Optic(name="Independent native relay/cross smoke")
 o.surfaces.add(index=0,surface_type="standard",z=-10000,material="air")
 e=Rotation.from_matrix(frame).as_euler('xyz');o.surfaces.add(index=1,surface_type="standard",x=center[0],y=center[1],z=center[2],rx=e[0],ry=e[1],rz=e[2],material=material,aperture=aperture,**kwargs)
 return o
D=np.load(T/"review/native_upstream_full_source_probe_v1.npz");meta=json.loads((T/"review/native_upstream_full_source_probe_v1.json").read_text());p=D["positions"][:,-1,:];d=D["directions"][:,-1,:];lam=meta["wavelength_nm"];f=1082.5140258262793;off=300.;sag=off*off/(4*f)
fixed=json.loads((T/"review/native_relay_cross_smoke_v1.json").read_text());C=np.array(fixed["fold_center_mm"]);A=np.array([0.,-1.,0.]);Bx=np.array([-1.,0.,0.]);By=np.cross(A,Bx);vertex=C-f*A;patch=vertex+off*Bx+sag*A
desired=unit(patch-C);normal=np.array(fixed["fold_normal"]);U=unit(np.array([1.,0.,0.])-normal[0]*normal);V=np.cross(normal,U)
fold=surface(C,np.column_stack([U,V,normal]),"mirror",RectangularAperture(-200,200,-15,15))
relay=surface(vertex,np.column_stack([Bx,By,A]),"mirror",OffsetRadialAperture(100,offset_x=off,offset_y=0),radius=2*f,conic=-1)
r=RealRays(x=p[:,0],y=p[:,1],z=p[:,2],L=d[:,0],M=d[:,1],N=d[:,2],intensity=np.ones(len(p)),wavelength=np.full(len(p),lam/1000))
points=[p.copy()];dirs=[d.copy()];stats=[]
def trace(name,s):
 before,di=state(r);s.trace(r);po,do=state(r);tt=np.sum((po-before)*di,axis=1)
 stats.append(dict(name=name,min_t_mm=float(tt.min()),alive=int(np.sum(np.asarray(r.i)>0)),bbox_mm=[po.min(0).tolist(),po.max(0).tolist()]))
 points.append(po.copy());dirs.append(do.copy())
trace("intermediate_fold",fold.surfaces[1]);trace("native_OAP_pupil_relay",relay.surfaces[1]);p,d=state(r)
# Reference white-pupil plane is diagnostic only, not a physical ray teleport.
wp=patch+2*f*A;tt=((wp-p)@A)/(d@A);pwp=p+tt[:,None]*d
beamU=np.array([1.,0.,0.]);beamV=np.cross(A,beamU);a=math.radians(60);i=math.radians(30);N1=-math.sin(i)*beamV+math.cos(i)*A;N2=math.sin(a-i)*beamV+math.cos(a-i)*A
mat=json.loads((T/"executor/caf2_source_reference.json").read_text(encoding='utf-8-sig'));w2=(lam/1000)**2;n=float(np.sqrt(1+sum(x*w2/(w2-y) for x,y in zip(mat['A'],mat['B_um2']))))
def refract(q,N,ratio):
 tangent=ratio*(q-(q@N)*N);return tangent+math.sqrt(1-float(tangent@tangent))*N
inside=refract(A,N1,1/n);C1=wp;C2=C1+350*inside
R1=np.column_stack([beamU,np.cross(N1,beamU),N1]);R2=np.column_stack([beamU,np.cross(N2,beamU),N2]);ap=RectangularAperture(-100,100,-100,100)
glass=IdealMaterial(n);pr=surface(C1,R1,glass,ap);pr.surfaces.add(index=2,surface_type="standard",x=C2[0],y=C2[1],z=C2[2],rx=Rotation.from_matrix(R2).as_euler('xyz')[0],ry=Rotation.from_matrix(R2).as_euler('xyz')[1],rz=Rotation.from_matrix(R2).as_euler('xyz')[2],material="air",aperture=RectangularAperture(-100,100,-100,100),interaction_type="phase",phase_profile=LinearGratingPhaseProfile(period=1/1000,angle=-math.pi/2,order=-1))
trace("CaF2_entry",pr.surfaces[1]);trace("CaF2_exit_q_minus1",pr.surfaces[2]);p,d=state(r)
axis=unit(np.load(T/"review/native_relay_cross_smoke_v1.npz")["directions"][18,-1]);u=unit(beamU-(beamU@axis)*axis);v=np.cross(axis,u);fcam=252.58660602613182;xy=fcam*np.column_stack([d@u,d@v])/(d@axis)[:,None]
out=dict(task_id="TASK_OPTILAND_MAROONX_UNSLICED_20261116_01",wavelength_nm=lam,source_cases=len(d),fixed_geometry_source="native_relay_cross_smoke_v1.json",fold_center_mm=C.tolist(),fold_normal=normal.tolist(),relay_vertex_mm=vertex.tolist(),relay_patch_center_mm=patch.tolist(),relay_frame=np.column_stack([Bx,By,A]).tolist(),white_pupil_reference_mm=wp.tolist(),white_pupil_sample_bbox_mm=[pwp.min(0).tolist(),pwp.max(0).tolist()],grism_entry_mm=C1.tolist(),grism_exit_mm=C2.tolist(),grism_index=n,grism_internal_path_mm=350,grism_clear_each_face_mm=[200,200],stages=stats,reference_image_span_mm=np.ptp(xy,axis=0).tolist(),reference_fiber_centers_mm=[xy[D['fiber_id']==k].mean(0).tolist() for k in range(1,6)],scope="Independent one-wavelength full-source finite quadrature probe, 7680 accepted source records and separate 7680 rejected records with 40/60 weights. Geometry/fold/reference camera axis held fixed from earlier centre-ray control. No convergence proven. Native fold/OAP relay/two-face grism; constant n is exact only at this one wavelength. Image camera axis centered once for this smoke, not a science band map. No full-core/power/global-body/CCD coverage qualification.")
np.savez_compressed(T/"review/native_relay_cross_full_source_probe_v1.npz",positions=np.stack(points,axis=1),directions=np.stack(dirs,axis=1),reference_image_xy_mm=xy,white_pupil_sample_positions_mm=pwp)
(T/"review/native_relay_cross_full_source_probe_v1.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(out,ensure_ascii=False))
