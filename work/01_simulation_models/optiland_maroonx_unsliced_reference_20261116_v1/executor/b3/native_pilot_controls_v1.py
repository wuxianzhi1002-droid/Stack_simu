from pathlib import Path
import json, math, numpy as np
from scipy.spatial.transform import Rotation
from optiland import optic
from optiland.rays import RealRays
from optiland.physical_apertures import RectangularAperture
from optiland.materials import IdealMaterial
from optiland.phase import LinearGratingPhaseProfile
ROOT=Path(__file__).resolve().parents[5]
TASK=ROOT/"work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1"
G=json.loads((TASK/"dispatch/stage_B3_fixed_routing_candidate_v1.json").read_text(encoding="utf-8"))
MAT=json.loads((TASK/"executor/caf2_source_reference.json").read_text(encoding="utf-8-sig"))
def unit(x): x=np.asarray(x,dtype=np.float64); return x/np.linalg.norm(x)
def add(o,i,C,F,material,ap,**kw):
    e=Rotation.from_matrix(F).as_euler("xyz")
    o.surfaces.add(index=i,surface_type="standard",x=C[0],y=C[1],z=C[2],rx=e[0],ry=e[1],rz=e[2],material=material,aperture=ap,**kw)
def ca_index(lam):
    w=(float(lam)/1000.)**2
    return math.sqrt(1+sum(a*w/(w-b) for a,b in zip(MAT["A"],MAT["B_um2"])))
def run_splitter_reflection():
    J=np.asarray(G["joint_reference_plane"],dtype=np.float64); n=unit(G["splitter"]["normal_global"])
    u=unit(np.array([1.,0.,0.])-np.dot([1.,0.,0.],n)*n);v=np.cross(n,u);F=np.column_stack([u,v,n])
    d=unit([0.05,-0.9988,0.]);p=J-100*d
    rays=RealRays(x=[p[0]],y=[p[1]],z=[p[2]],L=[d[0]],M=[d[1]],N=[d[2]],intensity=[1.],wavelength=[0.4])
    o=optic.Optic(name="B3 ideal thin splitter native blue reflection probe")
    o.surfaces.add(index=0,surface_type="standard",z=-10000,material="air")
    add(o,1,J,F,"mirror",RectangularAperture(-250,250,-150,150))
    o.surfaces[1].trace(rays);out=np.array([rays.L[0],rays.M[0],rays.N[0]])
    rt=RealRays(x=[p[0]],y=[p[1]],z=[p[2]],L=[d[0]],M=[d[1]],N=[d[2]],intensity=[1.],wavelength=[0.4])
    ot=optic.Optic(name="B3 ideal thin splitter native red air-air transmission probe");ot.surfaces.add(index=0,surface_type="standard",z=-10000,material="air");add(ot,1,J,F,"air",RectangularAperture(-250,250,-150,150));ot.surfaces[1].trace(rt);tout=np.array([rt.L[0],rt.M[0],rt.N[0]])
    return {"input_direction":d.tolist(),"native_output_direction":out.tolist(),"native_i":float(rays.i[0]),"target_primary_axis":"+X","native_reflection_verified":bool(out[0]>0 and np.dot(out,d)<0.5),"reflection_normal_equation_residual":float(np.linalg.norm(out-(d-2*np.dot(d,n)*n))),"splitter_local_hit_uv_mm":[float(np.dot(J-p,u)),float(np.dot(J-p,v))],"splitter_inside_fixed_clear":bool(abs(np.dot(J-p,u))<=250 and abs(np.dot(J-p,v))<=150),"transmission_output_direction":tout.tolist(),"native_air_air_transmission_residual":float(np.linalg.norm(tout-d))}
def run_arm_axis(arm):
    A=unit(arm["axis_global"]);U=unit(arm["u_global"]);N1=unit(arm["entry_normal_global"]);N2=unit(arm["exit_normal_global"])
    F1=np.column_stack([U,np.cross(N1,U),N1]);F2=np.column_stack([U,np.cross(N2,U),N2]);C1=np.asarray(arm["entry_center_mm"],dtype=np.float64);lam=float(arm["exit_center_reference_lambda_nm"]);n=ca_index(lam)
    tang=A-np.dot(A,N1)*N1;di=unit((1/n)*tang+math.sqrt(1-float(np.dot(tang,tang))/(n*n))*N1);C2=C1+float(arm["fixed_internal_reference_length_mm"])*di
    p=C1-100*A;r=RealRays(x=[p[0]],y=[p[1]],z=[p[2]],L=[A[0]],M=[A[1]],N=[A[2]],intensity=[1.],wavelength=[lam/1000.])
    o=optic.Optic(name=f"B3 {arm['name']} native grism pilot control");o.surfaces.add(index=0,surface_type="standard",z=-10000,material="air")
    ap=RectangularAperture(-180,180,-180,180);add(o,1,C1,F1,IdealMaterial(n),ap);o.surfaces[1].trace(r);d1=np.array([r.L[0],r.M[0],r.N[0]])
    add(o,2,C2,F2,"air",ap,interaction_type="phase",phase_profile=LinearGratingPhaseProfile(period=1/float(arm["cross_density_per_mm"]),angle=float(arm["phase_angle_in_exit_frame_rad"]),order=int(arm["selected_q"]),efficiency=1.0));o.surfaces[2].trace(r);d2=np.array([r.L[0],r.M[0],r.N[0]])
    return {"arm":arm["name"],"reference_lambda_nm":lam,"n_CaF2":n,"entry_native_direction":d1.tolist(),"exit_native_direction":d2.tolist(),"native_i":float(r.i[0]),"entry_CaF2_chain":bool(o.surfaces[2].material_pre is o.surfaces[1].material_post),"both_surfaces_propagate":bool(np.isfinite(d2).all() and abs(np.linalg.norm(d2)-1)<1e-12 and r.i[0]>0)}
if __name__=="__main__":
    out={"splitter":run_splitter_reflection(),"arms":[run_arm_axis(a) for a in G["arms"]]}
    path=TASK/"executor/b3/results/native_pilot_controls_v1.json";path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps(out,ensure_ascii=False))
