from pathlib import Path
import numpy as np,json,math
from scipy.spatial.transform import Rotation
from optiland import optic
from optiland.rays import RealRays
from optiland.phase import LinearGratingPhaseProfile
from optiland.physical_apertures import OffsetRadialAperture,RectangularAperture
T=Path(__file__).resolve().parents[1]
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def state(r):return np.column_stack([r.x,r.y,r.z]),np.column_stack([r.L,r.M,r.N])
f=1082.5140258262793;off=300.;M=3.342262706610598;sag=off**2/(4*f);S=np.array([0,0,f]);P=np.array([off,0,sag]);axis=unit(P-S);ex=unit(np.cross(np.array([0.,1.,0.]),axis));ey=np.array([0.,1.,0.]);na=1/math.sqrt(1+4*12**2)
def disk(nr,nt,rlo,rhi):
 rr=np.sqrt(rlo*rlo+(rhi*rhi-rlo*rlo)*(np.arange(nr)+.5)/nr);ph=np.arange(nt)*2*np.pi/nt
 return np.array([[r*np.cos(a),r*np.sin(a)] for r in rr for a in ph])
core=disk(4,8,0,.1);accepted=disk(4,12,0,.22*math.sqrt(.4));rejected=disk(4,12,.22*math.sqrt(.4),.22)
allang=np.concatenate([accepted,rejected]);af=np.r_[np.full(48,.4/48),np.full(48,.6/48)]
srcall=[];dall=[];fiall=[];walls=[];passall=[];coreall=[];uvall=[]
for k in range(1,6):
 for c in core:
  for j,uv in enumerate(allang):
   uvout=uv/M;srcall.append(S+M*c[0]*ex+M*((k-3)*.45+c[1])*ey)
   dall.append(uvout[0]*ex+uvout[1]*ey+math.sqrt(1-float(uvout@uvout))*axis)
   fiall.append(k);walls.append(af[j]/len(core));passall.append(j<48);coreall.append(c);uvall.append(uv)
srcall=np.array(srcall);dall=np.array(dall);fiall=np.array(fiall);walls=np.array(walls);passall=np.array(passall);src=srcall[passall];ds=dall[passall];fid=fiall[passall];lam=2e6*math.sin(math.radians(76))/(79*61)
np.savez_compressed(T/"review/full_source_single_lambda_probe_v1.npz",source_positions_mm=srcall,source_directions=dall,fiber_id=fiall,full_source_weight=walls,ideal_front_stop_accept=passall,input_core_xy_mm=coreall,input_angular_sine_xy=uvall)
r=RealRays(x=src[:,0],y=src[:,1],z=src[:,2],L=ds[:,0],M=ds[:,1],N=ds[:,2],intensity=np.ones(len(src)),wavelength=np.full(len(src),lam/1000))
o=optic.Optic(name="Independent finite native upstream smoke, not executor B result");o.surfaces.add(index=0,surface_type="standard",z=f,material="air");o.surfaces.add(index=1,surface_type="standard",z=0,radius=2*f,conic=-1,material="mirror",aperture=OffsetRadialAperture(100,offset_x=off,offset_y=0));mirror=o.surfaces[1]
a=math.radians(76);rot=Rotation.from_euler('x',math.radians(.5)).as_matrix();N=rot@np.array([math.sin(a),0,math.cos(a)]);X=rot@np.array([math.cos(a),0,-math.sin(a)]);Y=np.cross(N,X);G=P+np.array([0,0,500.]);angles=Rotation.from_matrix(np.column_stack([X,Y,N])).as_euler('xyz')
g=optic.Optic(name="Independent native echelle");g.surfaces.add(index=0,surface_type="standard",material="air",z=-100);g.surfaces.add(index=1,surface_type="standard",x=G[0],y=G[1],z=G[2],rx=angles[0],ry=angles[1],rz=angles[2],material="mirror",interaction_type="phase",phase_profile=LinearGratingPhaseProfile(period=1/79,order=61),aperture=RectangularAperture(-250,250,-100,100))
ps=[src.copy()];directions=[ds.copy()];stats=[]
for name,s in [('collimator_forward',mirror),('echelle',g.surfaces[1]),('collimator_return',mirror)]:
 before,d0=state(r);s.trace(r);p,d=state(r);t=np.sum((p-before)*d0,axis=1);line=np.linalg.norm(p-before-t[:,None]*d0,axis=1)
 stats.append(dict(name=name,min_forward_t_mm=float(t.min()),max_line_residual_mm=float(line.max()),alive=int(np.sum(np.asarray(r.i)>0)),position_bbox_mm=[p.min(0).tolist(),p.max(0).tolist()]));ps.append(p.copy());directions.append(d.copy())
p,d=state(r);tt=(f-p[:,2])/d[:,2];q=p+tt[:,None]*d
out=dict(task_id="TASK_OPTILAND_MAROONX_UNSLICED_20261116_01",wavelength_nm=lam,order=61,fiber_centres_only=False,spatial_samples=32,accepted_angular_samples=48,rejected_angular_samples=48,full_source_count=len(srcall),native_accepted_source_count=len(src),input_weight_per_fiber=[float(walls[fiall==k].sum()) for k in range(1,6)],ideal_front_stop_fraction_per_fiber=[float(walls[(fiall==k)&passall].sum()) for k in range(1,6)],mirror_clear_diameter_mm=200,grating_clear_mm=[500,200],grating_fixed_global_rx_deg=.5,stages=stats,intermediate_plane_z_mm=f,intermediate_bbox_mm=[q.min(0).tolist(),q.max(0).tolist()],fiber_intermediate_centers_mm=[q[np.array(fid)==k].mean(0).tolist() for k in range(1,6)],scope="Independent upstream probe with stratified full-core/full-NA source and ideal 40% stop. Rejected source records retained separately; only 7680 accepted records are propagated. Finite quadrature, no source/angle convergence. No relay/cross/camera/global-body clearance or efficiency qualification.")
np.savez_compressed(T/"review/native_upstream_full_source_probe_v1.npz",fiber_id=fid,positions=np.stack(ps,axis=1),directions=np.stack(directions,axis=1),intermediate_positions=q)
(T/"review/native_upstream_full_source_probe_v1.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(out,ensure_ascii=False))
