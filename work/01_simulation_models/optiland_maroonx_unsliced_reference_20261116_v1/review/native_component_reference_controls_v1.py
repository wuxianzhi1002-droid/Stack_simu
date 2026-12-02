from pathlib import Path
import json,math,hashlib,importlib.metadata
import numpy as np
from optiland import optic
from optiland.rays import RealRays
from optiland.materials import IdealMaterial
from optiland.phase import LinearGratingPhaseProfile
T=Path(__file__).resolve().parents[1]
def rr(pos,d,lam):
 pos=np.asarray(pos);d=np.asarray(d);return RealRays(x=pos[:,0],y=pos[:,1],z=pos[:,2],L=d[:,0],M=d[:,1],N=d[:,2],intensity=np.ones(len(d)),wavelength=np.full(len(d),lam/1000))
def state(r):return np.column_stack([r.x,r.y,r.z]),np.column_stack([r.L,r.M,r.N])
def plane(n1,n2,q,g,mirror=False):
 o=optic.Optic(name="Independent native component direction control")
 o.surfaces.add(index=0,surface_type="standard",z=-10,material=IdealMaterial(n1))
 o.surfaces.add(index=1,surface_type="standard",z=0,material="mirror" if mirror else IdealMaterial(n2),interaction_type="phase",phase_profile=LinearGratingPhaseProfile(period=1/g,angle=0,order=q,efficiency=1.0))
 return o.surfaces[1]
rows=[]
for lam in [200.,352.,600.]:
 for n1,n2,mirror,g in [(1.,1.,True,79.),(1.,1.5,False,1.),(1.5,1.,False,2000.)]:
  t=np.array([[-.2,.03],[.1,-.02],[.25,.01]]) if not mirror else np.array([[-math.sin(math.radians(76)),0],[-.96,.002],[-.97,-.001]])
  d=np.column_stack([t,np.sqrt(1-(t*t).sum(1))]);orders=[0,1,2,-1,-2] if not mirror else [0,round(2e6*math.sin(math.radians(76))/(g*lam))]
  for q in orders:
   outt=n1/n2*t+np.array([q*lam*1e-6*g/n2,0]);rad=1-(outt*outt).sum(1);valid=rad>=0
   r=rr(np.column_stack([np.zeros(3),np.zeros(3),-np.ones(3)]),d,lam);s=plane(n1,n2,q,g,mirror);s.trace(r);p,o=state(r)
   exp=np.column_stack([outt,np.sqrt(np.maximum(rad,0))*(-1 if mirror else 1)])
   rows.append(dict(lam_nm=lam,n1=n1,n2=n2,q=int(q),density=g,mirror=mirror,max_direction_residual=float(np.max(np.abs(o[valid]-exp[valid]))) if valid.any() else None,position_z_residual=float(np.max(np.abs(p[:,2]))),propagating=int(valid.sum()),alive=int((np.asarray(r.i)>0).sum()),expected_evanescent=int((~valid).sum())))
f=1082.5140258262793;xy=np.array([[0,0],[45,0],[-45,0],[0,45],[30,20]])
sag=(xy*xy).sum(1)/(4*f);p=np.column_stack([xy,sag]);src=np.tile([0,0,f],(len(xy),1));d=p-src;d/=np.linalg.norm(d,axis=1)[:,None]
o=optic.Optic(name="Native parent paraboloid on-axis focal control");o.surfaces.add(index=0,surface_type="standard",z=f,material="air");o.surfaces.add(index=1,surface_type="standard",z=0,radius=2*f,conic=-1,material="mirror")
r=rr(src,d,400);o.surfaces[1].trace(r);pn,dn=state(r);parabola=dict(position_residual_mm=float(np.max(np.abs(pn-p))),direction_residual=float(np.max(np.abs(dn-np.array([0,0,1])))))
passed=all(r["max_direction_residual"] is None or r["max_direction_residual"]<1e-10 for r in rows) and all(r["alive"]==r["propagating"] for r in rows) and parabola["position_residual_mm"]<1e-7 and parabola["direction_residual"]<1e-10
out=dict(task_id="TASK_OPTILAND_MAROONX_UNSLICED_20261116_01",optiland_version=importlib.metadata.version("optiland"),controls=rows,parent_paraboloid=parabola,pass_component_controls=passed,scope="Independent native local component controls only, not executor end-to-end model. Native phase efficiency=1 is numerical branch bookkeeping; physical efficiency unknown, no power qualification.")
(T/"review/native_component_reference_controls_v1.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"pass":passed,"version":out["optiland_version"],"rows":len(rows),"parabola":parabola}))
