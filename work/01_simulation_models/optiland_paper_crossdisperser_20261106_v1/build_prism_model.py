from __future__ import annotations
import csv, hashlib, importlib.metadata, json, math, sys, warnings
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.spatial.transform import Rotation
import optiland
from optiland import optic, backend as be
from optiland.rays import RealRays
from optiland.materials import BaseMaterial
from optiland.physical_apertures import RectangularAperture

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
PAPER=ROOT/"work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1"
STEP1=ROOT/"work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1"
sys.path.insert(0,str(STEP1))
from project_grating_interaction import ProjectReflectiveGratingInteraction
PARAM_FILE=PAPER/"results_v3/system_parameters_v3.json"
INTERVAL_FILE=PAPER/"results_v3/order_intervals_v3.csv"
MATERIAL_FILE=PAPER/"material_caf2_2014.json"
DESIGN_FILE=PAPER/"design_model_v3.py"
MAP_FILE=STEP1/"model_coordinate_mapping.json"
GRATING_FILE=STEP1/"project_grating_interaction.py"
EXPECTED={
 "results_v3/system_parameters_v3.json":"7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95",
 "results_v3/order_intervals_v3.csv":"f8fe0c6030a0a1e8939b8549e9f01e3dc5a24a9849d90fb691f540814dd51bcf",
 "material_caf2_2014.json":"82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6",
 "design_model_v3.py":"2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555",
}
SRCZ=-20.0
GROOVE=np.pi/2
QFRACS=(0.0,0.25,0.5,0.75,1.0)


def sha(path):
 return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_inputs():
 for rel,expected in EXPECTED.items():
  if sha(PAPER/rel)!=expected: raise RuntimeError(f"Frozen input hash mismatch: {rel}")
 data=json.loads(PARAM_FILE.read_text(encoding="utf-8"))
 material=json.loads(MATERIAL_FILE.read_text(encoding="utf-8"))
 mapping=json.loads(MAP_FILE.read_text(encoding="utf-8"))
 with INTERVAL_FILE.open(encoding="utf-8-sig",newline="") as f:
  intervals=[{"m":int(r["order"]),"lo":float(r["lambda_min_nm"]),"center":float(r["lambda_center_nm"]),"hi":float(r["lambda_max_nm"])} for r in csv.DictReader(f)]
 return data["parameters"],data,material,mapping,intervals


class CaF2Sellmeier(BaseMaterial):
 def __init__(self,coeff_a,coeff_b):
  super().__init__();self.coeff_a=np.asarray(coeff_a,float);self.coeff_b=np.asarray(coeff_b,float)
 def _calculate_n(self,wavelength,**kwargs):
  w=np.asarray(wavelength,dtype=float);w2=w*w
  n2=1.0+sum(a*w2/(w2-b) for a,b in zip(self.coeff_a,self.coeff_b))
  return np.sqrt(n2)
 def _calculate_k(self,wavelength,**kwargs):
  return np.zeros_like(np.asarray(wavelength,dtype=float))
 def to_dict(self):
  result=super().to_dict();result.update({"model":"Corning Code9575 2014 four-term Sellmeier","A":self.coeff_a.tolist(),"B_um2":self.coeff_b.tolist(),"relative_to":"nitrogen at 20 C"});return result


class ConstantIndex(BaseMaterial):
 def __init__(self,index):
  super().__init__();self.index=float(index)
 def _calculate_n(self,wavelength,**kwargs):
  return np.ones_like(np.asarray(wavelength,dtype=float))*self.index
 def _calculate_k(self,wavelength,**kwargs):
  return np.zeros_like(np.asarray(wavelength,dtype=float))
 def to_dict(self):
  result=super().to_dict();result.update({"model":"constant index control","n":self.index});return result


def unit(v):
 v=np.asarray(v,float);return v/np.linalg.norm(v)


def dot(a,b): return float(np.dot(a,b))


def cross(a,b): return np.cross(a,b)


def refract(s,n,h,n1,n2):
 c=dot(s,h)
 if c<=0: raise ValueError(f"Expected forward normal, dot={c}")
 t=(np.asarray(s)-c*np.asarray(h))*(n1/n2)
 q=1.0-dot(t,t)
 if q < -2e-12: raise ValueError(f"Total internal reflection, radicand={q}")
 return t+math.sqrt(max(0.0,q))*np.asarray(h)


def sellmeier_nm(wavelength_nm,material):
 w2=(float(wavelength_nm)/1000.0)**2
 return math.sqrt(1.0+sum(a*w2/(w2-b) for a,b in zip(material["A"],material["B_um2"])))


def pupil_pattern(n_mid=8,n_edge=16):
 points=[(0.0,0.0,"center")]
 for radius,n,name in [(6.25,n_mid,"mid"),(12.5,n_edge,"edge")]:
  points.extend((radius*math.cos(2*math.pi*k/n),radius*math.sin(2*math.pi*k/n),f"{name}_{k:03d}") for k in range(n))
 return np.asarray([[x,y] for x,y,_ in points],float),[name for _,_,name in points]


def build_frames(mapping,data):
 H=np.asarray(mapping["optiland_to_design_rotation"],float)
 R=np.asarray(mapping["surface_local_to_optiland_rotation"],float)
 if abs(np.linalg.det(H)-1)>1e-10 or abs(np.linalg.det(R)-1)>1e-10: raise RuntimeError("Frame matrix is not a proper rotation")
 si=np.asarray(data["collimated_incident_direction"],float)
 if np.max(np.abs(H@np.array([0.0,0.0,1.0])-si))>2e-11: raise RuntimeError("Optiland input axis mapping changed")
 return {"H":H,"R":R,"si":si,"N":np.asarray(data["grating_normal"],float),"T":np.asarray(data["grating_periodicity"],float),"sg":np.asarray(data["reference_grating_out"],float),"h1":np.asarray(data["prism_forward_normals"][0],float),"h2":np.asarray(data["prism_forward_normals"][1],float),"main":np.asarray(data["camera_main"],float),"cross_hint":np.asarray(data["camera_cross"],float)}


def prism_pose(P,F,material):
 n400=sellmeier_nm(400.0,material)
 s1=refract(F["sg"],F["h1"],F["h1"],1.0,n400)
 c1=80.0*F["sg"]
 c2=c1+45.0*s1
 return c1,c2,n400,s1


def face_frame(normal,main_axis,H):
 u=unit(main_axis-dot(main_axis,normal)*normal)
 v=unit(cross(normal,u))
 local_to_global=H.T@np.column_stack([u,v,normal])
 euler=Rotation.from_matrix(local_to_global).as_euler("xyz")
 if np.max(np.abs(Rotation.from_euler("xyz",euler).as_matrix()-local_to_global))>2e-12: raise RuntimeError("Prism face rotation reconstruction failed")
 return u,v,local_to_global,euler


def build_system(P,F,material,order,condition,entry_center,exit_center,n400):
 obj=optic.Optic(name=f"CaF2 cross-dispersed echelle {condition} order {order}")
 obj.surfaces.add(index=0,surface_type="standard",z=SRCZ,comment="25 mm collimated circular pupil object plane")
 e=Rotation.from_matrix(F["R"]).as_euler("xyz")
 obj.surfaces.add(index=1,surface_type="grating",z=0.0,rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),grating_order=int(order),grating_period=1000.0/P["line_density_per_mm"],groove_orientation_angle=GROOVE,material="mirror",aperture=RectangularAperture(-25,25,-20,20),comment="Ideal reflective echelle; retained Step1 interaction")
 obj.surfaces[1].interaction_model=ProjectReflectiveGratingInteraction(parent_surface=obj.surfaces[1],is_reflective=True,coating=None,bsdf=None)
 if condition!="no_prism":
  mat=CaF2Sellmeier(material["A"],material["B_um2"]) if condition=="dispersive_CaF2" else ConstantIndex(n400)
  for idx,(normal,center,surfmat,label) in enumerate([(F["h1"],entry_center,mat,"entrance"),(F["h2"],exit_center,"air","exit")],start=2):
   _,_,rotation,euler=face_frame(normal,F["main"],F["H"])
   center_opt=F["H"].T@center
   obj.surfaces.add(index=idx,surface_type="standard",x=float(center_opt[0]),y=float(center_opt[1]),z=float(center_opt[2]),rx=float(euler[0]),ry=float(euler[1]),rz=float(euler[2]),aperture=RectangularAperture(-25,25,-20,20),material=surfmat,comment=f"CaF2 prism {label} face; clear 50 x 40 mm")
 return obj


def build_entries(intervals):
 by_order={r["m"]:[] for r in intervals}
 for r in intervals:
  center=r["center"] if r["lo"]-1e-12<=r["center"]<=r["hi"]+1e-12 else 0.5*(r["lo"]+r["hi"])
  by_order[r["m"]].append({"id":f"band_m{r['m']}","kind":"band_edge","role":"low","lambda_nm":r["lo"],"q_nm":None,"fraction":None,"adjacent_m":None})
  by_order[r["m"]].append({"id":f"band_c{r['m']}","kind":"band_center","role":"center","lambda_nm":center,"q_nm":None,"fraction":None,"adjacent_m":None})
  by_order[r["m"]].append({"id":f"band_h{r['m']}","kind":"band_edge","role":"high","lambda_nm":r["hi"],"q_nm":None,"fraction":None,"adjacent_m":None})
 pairs=[]
 for lo,hi in zip(intervals,intervals[1:]):
  if hi["m"]!=lo["m"]+1: raise RuntimeError("Order interval list is not consecutive")
  qlo=max(lo["m"]*lo["lo"],hi["m"]*hi["lo"])
  qhi=min(lo["m"]*lo["hi"],hi["m"]*hi["hi"])
  if qhi<=qlo: raise RuntimeError(f"No common m*lambda interval for orders {lo['m']}/{hi['m']}")
  pair={"m":lo["m"],"m2":hi["m"],"q_lo_nm":qlo,"q_hi_nm":qhi,"samples":[]}
  for j,f in enumerate(QFRACS):
   q=qlo+f*(qhi-qlo);tag=f"pair_{lo['m']}_{hi['m']}_f{j}"
   pair["samples"].append({"id":tag,"fraction":f,"q_nm":q})
   for order in (lo["m"],hi["m"]):
    by_order[order].append({"id":tag,"kind":"matched_q","role":"interior" if 0<f<1 else "endpoint","lambda_nm":q/order,"q_nm":q,"fraction":f,"adjacent_m":lo["m"]})
  pairs.append(pair)
 return by_order,pairs


def affine_disk_bounds(pupil_xy,values,radius=12.5):
 X=np.column_stack([np.ones(len(pupil_xy)),pupil_xy])
 coef,_,_,_=np.linalg.lstsq(X,np.asarray(values,float),rcond=None)
 residual=float(np.max(np.abs(X@coef-np.asarray(values,float))))
 amp=radius*np.linalg.norm(coef[1:])
 return float(coef[0]-amp),float(coef[0]+amp),residual


def observation_basis(F,entry_center,exit_center,material):
 s1=refract(F["sg"],F["h1"],F["h1"],1.0,sellmeier_nm(400.0,material))
 refout=refract(s1,F["h2"],F["h2"],sellmeier_nm(400.0,material),1.0)
 em=unit(F["main"]-dot(F["main"],refout)*refout)
 ec=unit(cross(refout,em))
 if dot(ec,F["cross_hint"])<0: ec=-ec
 plane_center=exit_center+100.0*refout
 return {"ref_out":refout,"main":em,"cross":ec,"plane_center":plane_center,"normal":refout}


def plane_coordinates(points,directions,basis):
 denom=directions@basis["normal"]
 if np.any(denom<=0): raise RuntimeError(f"Some rays do not travel toward reference plane; min dot={float(denom.min())}")
 t=((basis["plane_center"]-points)@basis["normal"])/denom
 if np.any(t<=0): raise RuntimeError("Common observation plane is upstream of at least one ray")
 hit=points+t[:,None]*directions
 delta=hit-basis["plane_center"]
 return delta@basis["cross"],delta@basis["main"]


def trace_order(P,F,material,order,entries,condition,pupil_xy,pupil_names,entry_center,exit_center,n400,basis):
 model=build_system(P,F,material,order,condition,entry_center,exit_center,n400)
 npu=len(pupil_xy);wavelengths=np.array([e["lambda_nm"] for e in entries],float)
 rays=RealRays(x=np.tile(pupil_xy[:,0],len(entries)),y=np.tile(pupil_xy[:,1],len(entries)),z=np.full(npu*len(entries),SRCZ),L=np.zeros(npu*len(entries)),M=np.zeros(npu*len(entries)),N=np.ones(npu*len(entries)),intensity=np.ones(npu*len(entries)),wavelength=np.repeat(wavelengths/1000.0,npu))
 with warnings.catch_warnings():
  warnings.simplefilter("ignore",RuntimeWarning)
  model.surfaces[0].trace(rays)
  source=(F["H"]@np.column_stack([rays.x,rays.y,rays.z]).T).T
  model.surfaces[1].trace(rays)
 gpos=(F["H"]@np.column_stack([rays.x,rays.y,rays.z]).T).T
 gdir=(F["H"]@np.column_stack([rays.L,rays.M,rays.N]).T).T
 ig=np.asarray(rays.i,float).copy()
 if condition!="no_prism":
  model.surfaces[2].trace(rays)
  p1=(F["H"]@np.column_stack([rays.x,rays.y,rays.z]).T).T
  d1=(F["H"]@np.column_stack([rays.L,rays.M,rays.N]).T).T
  i1=np.asarray(rays.i,float).copy()
  model.surfaces[3].trace(rays)
  p2=(F["H"]@np.column_stack([rays.x,rays.y,rays.z]).T).T
  d2=(F["H"]@np.column_stack([rays.L,rays.M,rays.N]).T).T
  i2=np.asarray(rays.i,float).copy()
 else:
  p1=d1=p2=d2=np.full_like(gpos,np.nan);i1=i2=np.full(len(gpos),np.nan)
 dest=p2 if condition!="no_prism" else gpos
 outdir=d2 if condition!="no_prism" else gdir
 obs_cross,obs_main=plane_coordinates(dest,outdir,basis)
 grating_local_to_design=F["H"]@F["R"]
 glocal=gpos@grating_local_to_design
 u1,v1,_,_=face_frame(F["h1"],F["main"],F["H"])
 u2,v2,_,_=face_frame(F["h2"],F["main"],F["H"])
 local1=np.column_stack([(p1-entry_center)@u1,(p1-entry_center)@v1]) if condition!="no_prism" else p1
 local2=np.column_stack([(p2-exit_center)@u2,(p2-exit_center)@v2]) if condition!="no_prism" else p2
 d_um=1000.0/P["line_density_per_mm"]
 rows=[];summaries={};errors={"grating_direction":0.0,"face1_position":0.0,"face1_direction":0.0,"face2_position":0.0,"face2_direction":0.0}
 for j,e in enumerate(entries):
  sl=slice(j*npu,(j+1)*npu);lam=e["lambda_nm"];nref=sellmeier_nm(lam,material);nlam=n400 if condition=="constant_index" else nref;vec=gdir[sl]
  tangent=F["si"]-dot(F["si"],F["N"])*F["N"]+(order*(lam/1000.0)/d_um)*F["T"]
  expected_g=tangent+math.sqrt(max(0.0,1.0-dot(tangent,tangent)))*F["N"]
  errg=np.linalg.norm(vec-expected_g,axis=1);errors["grating_direction"]=max(errors["grating_direction"],float(errg.max()))
  if condition!="no_prism":
   for k in range(npu):
    gg=gpos[j*npu+k];gd=gdir[j*npu+k]
    t1=dot(entry_center-gg,F["h1"])/dot(gd,F["h1"]);ep1=gg+t1*gd
    ed1=refract(gd,F["h1"],F["h1"],1.0,nlam)
    t2=dot(exit_center-ep1,F["h2"])/dot(ed1,F["h2"]);ep2=ep1+t2*ed1
    ed2=refract(ed1,F["h2"],F["h2"],nlam,1.0)
    idx=j*npu+k
    errors["face1_position"]=max(errors["face1_position"],float(np.linalg.norm(p1[idx]-ep1)))
    errors["face1_direction"]=max(errors["face1_direction"],float(np.linalg.norm(d1[idx]-ed1)))
    errors["face2_position"]=max(errors["face2_position"],float(np.linalg.norm(p2[idx]-ep2)))
    errors["face2_direction"]=max(errors["face2_direction"],float(np.linalg.norm(d2[idx]-ed2)))
  gidx=j*npu+npu//len(pupil_names) if False else j*npu
  mainangles=np.arctan2(outdir[sl]@basis["main"],outdir[sl]@basis["normal"])
  crossangles=np.arctan2(outdir[sl]@basis["cross"],outdir[sl]@basis["normal"])
  crlo,crhi,crfit=affine_disk_bounds(pupil_xy,obs_cross[sl])
  mlo,mhi,mfit=affine_disk_bounds(pupil_xy,obs_main[sl])
  Xfit=np.column_stack([np.ones(npu),pupil_xy]);obs_coef=np.linalg.lstsq(Xfit,np.column_stack([obs_cross[sl],obs_main[sl]]),rcond=None)[0]
  ellipse_center=obs_coef[0].tolist();ellipse_matrix=obs_coef[1:,:].T.tolist()
  glo,ghi,gfit=affine_disk_bounds(pupil_xy,glocal[sl,0]);gvo,gvhi,gvfit=affine_disk_bounds(pupil_xy,glocal[sl,1])
  grating_pass=bool(glo>=-25-1e-8 and ghi<=25+1e-8 and gvo>=-20-1e-8 and gvhi<=20+1e-8)
  if condition!="no_prism":
   u1lo,u1hi,u1fit=affine_disk_bounds(pupil_xy,local1[sl,0]);v1lo,v1hi,v1fit=affine_disk_bounds(pupil_xy,local1[sl,1])
   u2lo,u2hi,u2fit=affine_disk_bounds(pupil_xy,local2[sl,0]);v2lo,v2hi,v2fit=affine_disk_bounds(pupil_xy,local2[sl,1])
   exact_aperture_pass=bool(u1lo>=-25-1e-8 and u1hi<=25+1e-8 and v1lo>=-20-1e-8 and v1hi<=20+1e-8 and u2lo>=-25-1e-8 and u2hi<=25+1e-8 and v2lo>=-20-1e-8 and v2hi<=20+1e-8)
  else:
   u1lo=u1hi=v1lo=v1hi=u2lo=u2hi=v2lo=v2hi=float("nan");u1fit=v1fit=u2fit=v2fit=float("nan");exact_aperture_pass=None
  summary={"condition":condition,"order":order,"entry_id":e["id"],"kind":e["kind"],"role":e["role"],"wavelength_nm":lam,"adjacent_m":e["adjacent_m"],"fraction":e["fraction"],"q_nm":e["q_nm"],"n_caf2_reference":nref,"n_used_for_trace":nlam,"n_native_face1":float(np.asarray(model.surfaces[2].material_post.n(np.array([lam/1000.0]))).ravel()[0]) if condition!="no_prism" else None,"grating_direction_residual_max":float(errg.max()),"grating_output_LMN":gdir[j*npu].tolist(),"grating_local_x_bounds_mm":[glo,ghi],"grating_local_y_bounds_mm":[gvo,gvhi],"grating_full_circle_aperture_pass":grating_pass,"output_LMN":outdir[j*npu].tolist(),"pupil_direction_spread":float(np.max(np.linalg.norm(outdir[sl]-outdir[j*npu],axis=1))),"main_angle_deg":float(np.degrees(mainangles[0])),"cross_angle_deg":float(np.degrees(crossangles[0])),"face1_u_bounds_mm":[u1lo,u1hi],"face1_v_bounds_mm":[v1lo,v1hi],"face2_u_bounds_mm":[u2lo,u2hi],"face2_v_bounds_mm":[v2lo,v2hi],"pupil_obs_cross_bounds_mm":[crlo,crhi],"pupil_obs_main_bounds_mm":[mlo,mhi],"observation_ellipse_center_cross_main_mm":ellipse_center,"observation_ellipse_matrix_mm_per_pupil_mm":ellipse_matrix,"affine_fit_max_residual_mm":max(crfit,mfit,u1fit,v1fit,u2fit,v2fit) if condition!="no_prism" else max(crfit,mfit),"full_circle_aperture_pass":exact_aperture_pass,"face1_positive_intensity_rays":int(np.sum(i1[sl]>0)) if condition!="no_prism" else None,"face2_positive_intensity_rays":int(np.sum(i2[sl]>0)) if condition!="no_prism" else None}
  summaries[e["id"]]=summary
  for k in range(npu):
   idx=j*npu+k
   row={"condition":condition,"order":order,"entry_id":e["id"],"sample_kind":e["kind"],"sample_role":e["role"],"adjacent_m":e["adjacent_m"],"q_fraction":e["fraction"],"q_nm":e["q_nm"],"wavelength_nm":lam,"pupil_id":pupil_names[k],"pupil_x_mm":float(pupil_xy[k,0]),"pupil_y_mm":float(pupil_xy[k,1]),"source_x_mm":float(source[idx,0]),"source_y_mm":float(source[idx,1]),"source_z_mm":float(source[idx,2]),"grating_x_mm":float(gpos[idx,0]),"grating_y_mm":float(gpos[idx,1]),"grating_z_mm":float(gpos[idx,2]),"grating_x_local_mm":float(glocal[idx,0]),"grating_y_local_mm":float(glocal[idx,1]),"grating_out_L":float(gdir[idx,0]),"grating_out_M":float(gdir[idx,1]),"grating_out_N":float(gdir[idx,2]),"intensity_after_grating":float(ig[idx]),"n_CaF2_reference":nref,"n_used_for_trace":nlam}
   for label,pos,direc,local,intens in [("face1",p1,d1,local1,i1),("face2",p2,d2,local2,i2)]:
    for axis,value in zip("xyz",pos[idx]):row[f"{label}_{axis}_mm"]=float(value) if condition!="no_prism" else ""
    for axis,value in zip("LMN",direc[idx]):row[f"{label}_out_{axis}"]=float(value) if condition!="no_prism" else ""
    for axis,value in zip("uv",local[idx]):row[f"{label}_{axis}_local_mm"]=float(value) if condition!="no_prism" else ""
    row[f"intensity_after_{label}"]=float(intens[idx]) if condition!="no_prism" else ""
   row["observation_cross_mm"]=float(obs_cross[idx]);row["observation_main_mm"]=float(obs_main[idx]);rows.append(row)
 return model,rows,summaries,errors


def pair_metrics(pairs,all_summaries,conditions):
 rows=[]
 for pair in pairs:
  m=pair["m"];m2=pair["m2"]
  for sample in pair["samples"]:
   for condition in conditions:
    a=all_summaries[condition][m][sample["id"]]
    b=all_summaries[condition][m2][sample["id"]]
    va=np.asarray(a["output_LMN"],float);vb=np.asarray(b["output_LMN"],float)
    sep=math.degrees(math.atan2(np.linalg.norm(cross(va,vb)),dot(va,vb)))
    dc=b["cross_angle_deg"]-a["cross_angle_deg"]
    dm=b["main_angle_deg"]-a["main_angle_deg"]
    ca0=sum(a["pupil_obs_cross_bounds_mm"])/2;cb0=sum(b["pupil_obs_cross_bounds_mm"])/2
    ha=(a["pupil_obs_cross_bounds_mm"][1]-a["pupil_obs_cross_bounds_mm"][0])/2
    hb=(b["pupil_obs_cross_bounds_mm"][1]-b["pupil_obs_cross_bounds_mm"][0])/2
    center_sep=abs(cb0-ca0);gap=center_sep-ha-hb
    rows.append({"condition":condition,"order_m":m,"order_m_plus_1":m2,"q_fraction":sample["fraction"],"m_lambda_nm":sample["q_nm"],"lambda_m_nm":a["wavelength_nm"],"lambda_m_plus_1_nm":b["wavelength_nm"],"pre_prism_angle_deg":float(math.degrees(math.atan2(np.linalg.norm(cross(np.asarray(a["grating_output_LMN"],float),np.asarray(b["grating_output_LMN"],float))),dot(np.asarray(a["grating_output_LMN"],float),np.asarray(b["grating_output_LMN"],float))))) if "grating_output_LMN" in a else None,"total_angular_separation_deg":sep,"cross_angle_m_plus_1_minus_m_deg":dc,"main_angle_m_plus_1_minus_m_deg":dm,"f300_cross_center_separation_mm":300.0*abs(math.tan(math.radians(dc))),"observation_plane_cross_center_separation_mm":center_sep,"beam_halfwidth_m_mm":ha,"beam_halfwidth_m_plus_1_mm":hb,"cross_envelope_gap_mm":gap,"cross_envelopes_disjoint":bool(gap>0),"beam_area_overlap_confirmed":bool(np.linalg.norm(np.linalg.solve(np.asarray(a["observation_ellipse_matrix_mm_per_pupil_mm"]),np.asarray(b["observation_ellipse_center_cross_main_mm"])-np.asarray(a["observation_ellipse_center_cross_main_mm"])))<=12.5 or np.linalg.norm(np.linalg.solve(np.asarray(b["observation_ellipse_matrix_mm_per_pupil_mm"]),np.asarray(a["observation_ellipse_center_cross_main_mm"])-np.asarray(b["observation_ellipse_center_cross_main_mm"])))<=12.5)})
 return rows


def reduce_pairs(rows,condition):
 q=[r for r in rows if r["condition"]==condition]
 if not q:return {"sample_count":0}
 worst_angle=min(q,key=lambda r:r["total_angular_separation_deg"])
 worst_cross=min(q,key=lambda r:abs(r["cross_angle_m_plus_1_minus_m_deg"]))
 worst_gap=min(q,key=lambda r:r["cross_envelope_gap_mm"])
 signs=sorted(set(0 if abs(r["cross_angle_m_plus_1_minus_m_deg"])<1e-12 else (1 if r["cross_angle_m_plus_1_minus_m_deg"]>0 else -1) for r in q))
 return {"sample_count":len(q),"adjacent_pairs":len(set(r["order_m"] for r in q)),"minimum_total_angle_deg":worst_angle["total_angular_separation_deg"],"maximum_total_angle_deg":max(r["total_angular_separation_deg"] for r in q),"minimum_total_angle_case":worst_angle,"minimum_abs_cross_angle_deg":abs(worst_cross["cross_angle_m_plus_1_minus_m_deg"]),"minimum_cross_case":worst_cross,"maximum_abs_cross_angle_deg":max(abs(r["cross_angle_m_plus_1_minus_m_deg"]) for r in q),"minimum_f300_cross_center_separation_mm":min(r["f300_cross_center_separation_mm"] for r in q),"maximum_f300_cross_center_separation_mm":max(r["f300_cross_center_separation_mm"] for r in q),"cross_signs":signs,"minimum_cross_envelope_gap_mm":worst_gap["cross_envelope_gap_mm"],"worst_cross_envelope_case":worst_gap,"disjoint_cross_envelope_samples":sum(r["cross_envelopes_disjoint"] for r in q),"cross_envelope_overlap_samples":sum(not r["cross_envelopes_disjoint"] for r in q),"confirmed_2d_beam_area_overlap_samples":sum(r["beam_area_overlap_confirmed"] for r in q)}


def save_csv(path,rows):
 if not rows: raise RuntimeError(f"No rows for {path.name}")
 with path.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def material_benchmark(material):
 refs=material["reference_points"];out=[]
 for lam,n_ref in refs:
  n_calc=sellmeier_nm(lam,material);out.append({"wavelength_nm":lam,"n_reference":n_ref,"n_calculated":n_calc,"residual":n_calc-n_ref})
 return {"count":len(out),"max_abs_n_residual":max(abs(x["residual"]) for x in out),"points":out}


def make_geometry_json(P,F,material,c1,c2,n400,basis,step1_hashes):
 faces=[]
 for name,h,c in [("entrance",F["h1"],c1),("exit",F["h2"],c2)]:
  u,v,R,e=face_frame(h,F["main"],F["H"])
  faces.append({"name":name,"center_design_mm":c.tolist(),"normal_design":h.tolist(),"local_u_design":u.tolist(),"local_v_design":v.tolist(),"rotation_local_to_optiland":(F["H"].T@np.column_stack([u,v,h])).tolist(),"rotation_euler_xyz_rad":e.tolist(),"clear_aperture_mm":[50.0,40.0]})
 return {"task_id":"TASK_OPTILAND_PAPER_PRISM_20261106_01","system":"25 mm collimated beam -> ideal reflective echelle -> CaF2 prism, two native planar refracting faces","software":{"optiland_distribution":importlib.metadata.version("optiland"),"optiland_module":optiland.__version__,"plotly":plotly.__version__},"grating":{"line_density_per_mm":P["line_density_per_mm"],"period_um":1000.0/P["line_density_per_mm"],"alpha_deg":46.0,"gamma_deg":7.5,"clear_aperture_mm":[50,40]},"beam_diameter_mm":25.0,"prism":{"material":"Corning CaF2 Code9575 2014 four-term Sellmeier, relative to nitrogen 20 C","n400":n400,"apex_deg":P["prism_apex_deg"],"entry_center_distance_mm":80.0,"internal_reference_path_mm":45.0,"faces":faces},"observation_plane":{"center_design_mm":basis["plane_center"].tolist(),"normal_design":basis["normal"].tolist(),"main_axis_design":basis["main"].tolist(),"cross_axis_design":basis["cross"].tolist(),"distance_after_reference_exit_mm":100.0,"role":"common free-space comparison plane; not detector"},"frame_mapping_optiland_to_design":F["H"].tolist(),"reused_step1_grating_interaction":"project_grating_interaction.py; project-local extension, no installed Optiland edits","step1_input_sha256":step1_hashes}


def draw_outputs(P,F,material,c1,c2,basis,pupil_names,all_rays,pairs,pair_rows,all_summaries):
 sample=min(pairs,key=lambda x:abs(x["m"]-65))["samples"][2]
 m=next(x["m"] for x in pairs if sample in x["samples"]);m2=m+1;sid=sample["id"]
 filt=[r for r in all_rays if r["condition"]=="dispersive_CaF2" and r["entry_id"]==sid and r["order"] in (m,m2)]
 grouped={(order):[r for r in filt if r["order"]==order] for order in (m,m2)}
 colors={m:"#168aad",m2:"#e76f51"}
 fig=make_subplots(rows=1,cols=2,specs=[[{"type":"scene"},{"type":"xy"}]],column_widths=[0.62,0.38],subplot_titles=["本原生模型选定相邻级次光路","同 mλ 相邻级次的交叉角差"])
 R=F["R"]
 rect=np.array([[-25,-20,0],[25,-20,0],[25,20,0],[-25,20,0],[-25,-20,0]],float)
 gr=(F["H"]@R@rect.T).T
 fig.add_trace(go.Scatter3d(x=gr[:,0],y=gr[:,1],z=gr[:,2],mode="lines",name="阶梯光栅面 50×40 mm",line=dict(color="#555555",width=6),hoverinfo="name"),row=1,col=1)
 for name,h,c,color in [("棱镜入射面",F["h1"],c1,"#43aa8b"),("棱镜出射面",F["h2"],c2,"#8e7dbe")]:
  u,v,_,_=face_frame(h,F["main"],F["H"])
  poly=np.array([c-25*u-20*v,c+25*u-20*v,c+25*u+20*v,c-25*u+20*v,c-25*u-20*v])
  fig.add_trace(go.Scatter3d(x=poly[:,0],y=poly[:,1],z=poly[:,2],mode="lines",name=f"{name} (50×40 mm)",line=dict(color=color,width=5),hoverinfo="name"),row=1,col=1)
  fig.add_trace(go.Mesh3d(x=poly[:4,0],y=poly[:4,1],z=poly[:4,2],i=[0,0],j=[1,2],k=[2,3],color=color,opacity=0.16,showscale=False,showlegend=False,hoverinfo="skip"),row=1,col=1)
 for order in (m,m2):
  rr=grouped[order];rr.sort(key=lambda x:pupil_names.index(x["pupil_id"]))
  for r in rr:
   pts=np.array([[r["source_x_mm"],r["source_y_mm"],r["source_z_mm"]],[r["grating_x_mm"],r["grating_y_mm"],r["grating_z_mm"]],[r["face1_x_mm"],r["face1_y_mm"],r["face1_z_mm"]],[r["face2_x_mm"],r["face2_y_mm"],r["face2_z_mm"]]])
   v=np.array([r["face2_out_L"],r["face2_out_M"],r["face2_out_N"]]);pts=np.vstack([pts,pts[-1]+35*v])
   fig.add_trace(go.Scatter3d(x=pts[:,0],y=pts[:,1],z=pts[:,2],mode="lines",showlegend=False,line=dict(color=colors[order],width=2),opacity=0.58,hovertemplate=f"m={order}, λ={r['wavelength_nm']:.6f} nm, pupil={r['pupil_id']}<extra></extra>"),row=1,col=1)
 fig.add_trace(go.Scatter3d(x=[None],y=[None],z=[None],mode="lines",name=f"级次 {m}; λ={grouped[m][0]['wavelength_nm']:.4f} nm",line=dict(color=colors[m],width=4)),row=1,col=1)
 fig.add_trace(go.Scatter3d(x=[None],y=[None],z=[None],mode="lines",name=f"级次 {m2}; λ={grouped[m2][0]['wavelength_nm']:.4f} nm",line=dict(color=colors[m2],width=4)),row=1,col=1)
 pair_plot={c:[r for r in pair_rows if r["condition"]==c] for c in ("no_prism","constant_index","dispersive_CaF2")}
 labels={"no_prism":"无棱镜","constant_index":"常折射率棱镜","dispersive_CaF2":"色散 CaF₂ 棱镜"}
 plotcolors={"no_prism":"#666666","constant_index":"#f4a261","dispersive_CaF2":"#168aad"}
 for c,vals in pair_plot.items():
  vals=sorted(vals,key=lambda r:(r["order_m"],r["q_fraction"]))
  fig.add_trace(go.Scatter(x=[r["order_m"]+0.5 for r in vals],y=[r["cross_angle_m_plus_1_minus_m_deg"] for r in vals],mode="markers",name=labels[c],marker=dict(color=plotcolors[c],size=5),customdata=[[r["q_fraction"],r["m_lambda_nm"],r["lambda_m_nm"],r["lambda_m_plus_1_nm"]] for r in vals],hovertemplate="相邻级次 %{x:.1f}<br>Δcross=%{y:.6g}°<br>q分位=%{customdata[0]:.2f}<br>mλ=%{customdata[1]:.2f} nm<br>λₘ=%{customdata[2]:.5f} nm<br>λₘ₊₁=%{customdata[3]:.5f} nm<extra></extra>"),row=1,col=2)
 fig.update_layout(title="阶梯光栅 + CaF₂ 交叉色散棱镜：原生光线与相邻级次角分离",scene=dict(xaxis_title="X (mm)",yaxis_title="Y (mm)",zaxis_title="Z (mm)",aspectmode="data"),xaxis_title="相邻级次 m / m+1",yaxis_title="交叉方向角差 Δθcross (deg)",legend=dict(orientation="h",yanchor="bottom",y=1.02,xanchor="left",x=0),height=760,margin=dict(l=10,r=10,t=100,b=10),annotations=[dict(text="右图比较同一 mλ；自由空间示例延长线仅用于显示方向，不是成像面。",xref="paper",yref="paper",x=0.52,y=-0.02,showarrow=False)])
 fig.write_html(OUT/"step2_prism_interactive.html",include_plotlyjs=True,full_html=True,auto_open=False)



def pupil_convergence(P,F,material,entry_center,exit_center,n400,basis,entries_by_order,pairs):
 small,nsmall=pupil_pattern(8,16);large,nlarge=pupil_pattern(16,56)
 worst_pair=None
 all_dummy={}
 for cond in ("no_prism","constant_index","dispersive_CaF2"):
  for pair in pairs:
   if pair["m"]==65:
    e=pair["samples"][2]
    _,_,ss,_=trace_order(P,F,material,pair["m"],[next(x for x in entries_by_order[pair["m"]] if x["id"]==e["id"])],cond,small,nsmall,entry_center,exit_center,n400,basis)
    if cond=="dispersive_CaF2":
     a=ss[e["id"]];worst_pair={"pair":pair,"sample":e}
  if cond!="dispersive_CaF2": continue
 cases=[(44,"band_h44","long_band_edge"),(131,"band_m131","short_band_edge")]
 if worst_pair: cases.extend([(worst_pair["pair"]["m"],worst_pair["sample"]["id"],"representative_matched_q"),(worst_pair["pair"]["m2"],worst_pair["sample"]["id"],"representative_matched_q")])
 cases=list(dict.fromkeys(cases));out=[]
 for condition in ("no_prism","constant_index","dispersive_CaF2"):
  for order,entry_id,label in cases:
   entry=next(x for x in entries_by_order[order] if x["id"]==entry_id)
   _,_,s25,_=trace_order(P,F,material,order,[entry],condition,small,nsmall,entry_center,exit_center,n400,basis)
   _,_,s73,_=trace_order(P,F,material,order,[entry],condition,large,nlarge,entry_center,exit_center,n400,basis)
   a=s25[entry_id];b=s73[entry_id]
   extent_names=["pupil_obs_cross_bounds_mm","pupil_obs_main_bounds_mm","grating_local_x_bounds_mm","grating_local_y_bounds_mm"]
   if condition!="no_prism": extent_names += ["face1_u_bounds_mm","face1_v_bounds_mm","face2_u_bounds_mm","face2_v_bounds_mm"]
   changes={key:max(abs(x-y) for x,y in zip(a[key],b[key])) for key in extent_names}
   out.append({"condition":condition,"order":order,"entry_id":entry_id,"case":label,"pupil_points_coarse":len(small),"pupil_points_refined":len(large),"max_bound_change_mm":max(changes.values()),"bound_changes_mm":changes,"coarse_affine_residual_mm":a["affine_fit_max_residual_mm"],"refined_affine_residual_mm":b["affine_fit_max_residual_mm"],"direction_change_deg":math.degrees(math.atan2(np.linalg.norm(cross(a["output_LMN"],b["output_LMN"])),dot(a["output_LMN"],b["output_LMN"]))),"coarse_full_circle_aperture_pass":a["full_circle_aperture_pass"],"refined_full_circle_aperture_pass":b["full_circle_aperture_pass"]})
 return out


def save_static_figure(P,F,c1,c2,pupil_names,all_rays,pair_rows):
 from mpl_toolkits.mplot3d.art3d import Poly3DCollection
 pair=next(x for x in pair_rows if x["condition"]=="dispersive_CaF2" and x["order_m"]==65 and abs(x["q_fraction"]-0.5)<1e-12)
 entry_id=f"pair_65_66_f2";orders=(65,66);colors={65:"#168aad",66:"#e76f51"}
 rays=[r for r in all_rays if r["condition"]=="dispersive_CaF2" and r["entry_id"]==entry_id and r["order"] in orders]
 fig=plt.figure(figsize=(15,7),constrained_layout=True);ax=fig.add_subplot(121,projection="3d");ax2=fig.add_subplot(122)
 R=F["H"]@F["R"];rect=np.array([[-25,-20,0],[25,-20,0],[25,20,0],[-25,20,0],[-25,-20,0]])
 g=(R@rect.T).T;ax.plot(g[:,0],g[:,1],g[:,2],color="#555555",lw=2,label="echelle")
 for name,h,c,color in [("prism entrance",F["h1"],c1,"#43aa8b"),("prism exit",F["h2"],c2,"#8e7dbe")]:
  u,v,_,_=face_frame(h,F["main"],F["H"]);poly=np.array([c-25*u-20*v,c+25*u-20*v,c+25*u+20*v,c-25*u+20*v]);ax.add_collection3d(Poly3DCollection([poly],facecolor=color,edgecolor=color,alpha=.18));ax.plot(*np.vstack([poly,poly[0]]).T,color=color,lw=2,label=name)
 for order in orders:
  rr=sorted([r for r in rays if r["order"]==order],key=lambda x:pupil_names.index(x["pupil_id"]))
  for j,r in enumerate(rr):
   pts=np.array([[r["source_x_mm"],r["source_y_mm"],r["source_z_mm"]],[r["grating_x_mm"],r["grating_y_mm"],r["grating_z_mm"]],[r["face1_x_mm"],r["face1_y_mm"],r["face1_z_mm"]],[r["face2_x_mm"],r["face2_y_mm"],r["face2_z_mm"]]])
   v=np.array([r["face2_out_L"],r["face2_out_M"],r["face2_out_N"]]);pts=np.vstack([pts,pts[-1]+35*v])
   ax.plot(pts[:,0],pts[:,1],pts[:,2],color=colors[order],alpha=.32,lw=.8)
  ax.plot([],[],[],color=colors[order],label=f"order {order}, λ={rr[0]['wavelength_nm']:.3f} nm")
 ax.set_title("Native ray trace: 25 mm collimated pupil")
 ax.set_xlabel("X design (mm)");ax.set_ylabel("Y design (mm)");ax.set_zlabel("Z design (mm)");ax.legend(fontsize=8,loc="upper left")
 for cond,label,color in [("no_prism","no prism","#666666"),("constant_index","constant n","#f4a261"),("dispersive_CaF2","CaF₂ Sellmeier","#168aad")]:
  vals=sorted([r for r in pair_rows if r["condition"]==cond],key=lambda r:(r["order_m"],r["q_fraction"]))
  ax2.scatter([r["order_m"]+0.5 for r in vals],[r["cross_angle_m_plus_1_minus_m_deg"] for r in vals],s=9,alpha=.7,label=label,color=color)
 ax2.axhline(0,color="#777777",lw=.8);ax2.set_xlabel("Adjacent order pair m / m+1");ax2.set_ylabel("Cross-angle difference (deg)");ax2.set_title("Matched q=mλ at five samples in all 87 pairs");ax2.grid(alpha=.2);ax2.legend()
 fig.suptitle("Echelle + CaF₂ cross-disperser | 3D geometry and matched-order comparison")
 fig.savefig(OUT/"step2_prism_model.png",dpi=160);plt.close(fig)



def main():
 P,D,material,mapping,intervals=load_inputs()
 if len(intervals)!=88 or intervals[0]["m"]!=44 or intervals[-1]["m"]!=131: raise RuntimeError("Frozen work-order allocation changed")
 F=build_frames(mapping,D);c1,c2,n400,sinternal=prism_pose(P,F,material);basis=observation_basis(F,c1,c2,material)
 entries,pairs=build_entries(intervals);pupil_xy,pupil_names=pupil_pattern()
 if len(pairs)!=87 or sum(len(x["samples"]) for x in pairs)!=435: raise RuntimeError("Adjacent matched-order grid is incomplete")
 conditions=("no_prism","constant_index","dispersive_CaF2")
 all_rays=[];all_summaries={};condition_errors={};models={}
 for condition in conditions:
  print(f"Tracing {condition} ...",flush=True)
  all_summaries[condition]={};condition_errors[condition]={"grating_direction":0.0,"face1_position":0.0,"face1_direction":0.0,"face2_position":0.0,"face2_direction":0.0}
  for j,interval in enumerate(intervals):
   order=interval["m"]
   model,rayrows,summaries,errors=trace_order(P,F,material,order,entries[order],condition,pupil_xy,pupil_names,c1,c2,n400,basis)
   all_summaries[condition][order]=summaries;all_rays.extend(rayrows)
   for key,value in errors.items():condition_errors[condition][key]=max(condition_errors[condition][key],value)
   if order==87:
    model_dict=model.to_dict()
    (OUT/f"optiland_model_{condition}.json").write_text(json.dumps(model_dict,indent=2,ensure_ascii=False,default=lambda x:float(np.asarray(x)) if np.asarray(x).ndim==0 else np.asarray(x).tolist()),encoding="utf-8")
   if (j+1)%22==0: print(f"  {order=}: {j+1}/{len(intervals)} orders",flush=True)
  print(f"  max residuals: {condition_errors[condition]}",flush=True)
 pair_rows=pair_metrics(pairs,all_summaries,conditions)
 pair_summary={c:reduce_pairs(pair_rows,c) for c in conditions}
 save_csv(OUT/"ray_traces_all_conditions.csv",all_rays)
 save_csv(OUT/"matched_adjacent_order_separation.csv",pair_rows)
 band_rows=[]
 for cond in conditions:
  for interval in intervals:
   for entry in entries[interval["m"]]:
    if not entry["kind"].startswith("band_"): continue
    s=all_summaries[cond][interval["m"]][entry["id"]]
    band_rows.append({"condition":cond,"order":interval["m"],"sample_role":entry["role"],"wavelength_nm":entry["lambda_nm"],"grating_local_x_bounds_mm":s["grating_local_x_bounds_mm"],"grating_local_y_bounds_mm":s["grating_local_y_bounds_mm"],"face1_u_bounds_mm":s["face1_u_bounds_mm"],"face1_v_bounds_mm":s["face1_v_bounds_mm"],"face2_u_bounds_mm":s["face2_u_bounds_mm"],"face2_v_bounds_mm":s["face2_v_bounds_mm"],"observation_cross_bounds_mm":s["pupil_obs_cross_bounds_mm"],"observation_main_bounds_mm":s["pupil_obs_main_bounds_mm"],"full_circle_aperture_pass":s["full_circle_aperture_pass"],"affine_fit_max_residual_mm":s["affine_fit_max_residual_mm"],"face1_positive_intensity_rays":s["face1_positive_intensity_rays"],"face2_positive_intensity_rays":s["face2_positive_intensity_rays"]})
 save_csv(OUT/"order_band_footprints.csv",band_rows)
 convergence=pupil_convergence(P,F,material,c1,c2,n400,basis,entries,pairs)
 save_csv(OUT/"pupil_convergence.csv",convergence)
 geometry=make_geometry_json(P,F,material,c1,c2,n400,basis,{"project_grating_interaction.py":sha(GRATING_FILE),"model_coordinate_mapping.json":sha(MAP_FILE)})
 (OUT/"optical_geometry.json").write_text(json.dumps(geometry,indent=2,ensure_ascii=False),encoding="utf-8")
 material_check=material_benchmark(material)
 nvals=[sellmeier_nm(l,material) for l in (200,400,600)]
 aperture_summary={}
 for cond in conditions:
  summaries=[v for order in all_summaries[cond].values() for v in order.values()]
  prism_s=[s for s in summaries if cond!="no_prism"]
  margins=[]
  for s in prism_s:
   for key,half in [("face1_u_bounds_mm",25.0),("face2_u_bounds_mm",25.0),("face1_v_bounds_mm",20.0),("face2_v_bounds_mm",20.0)]:
    lo,hi=s[key];margins.append(min(lo+half,half-hi))
  aperture_summary[cond]={"sampled_order_wavelength_entries":len(summaries),"grating_full_circle_aperture_all_pass":all(s["grating_full_circle_aperture_pass"] for s in summaries),"minimum_grating_aperture_margin_mm":min(min(s["grating_local_x_bounds_mm"][0]+25,25-s["grating_local_x_bounds_mm"][1],s["grating_local_y_bounds_mm"][0]+20,20-s["grating_local_y_bounds_mm"][1]) for s in summaries),"prism_full_circle_aperture_all_pass":all(s["full_circle_aperture_pass"] for s in prism_s) if prism_s else None,"minimum_prism_face_margin_mm":min(margins) if margins else None,"minimum_positive_face1_ray_count_per_bundle":min((s["face1_positive_intensity_rays"] for s in prism_s),default=None),"minimum_positive_face2_ray_count_per_bundle":min((s["face2_positive_intensity_rays"] for s in prism_s),default=None)}
 max_affine=max(s["affine_fit_max_residual_mm"] for cond in conditions[1:] for byorder in all_summaries[cond].values() for s in byorder.values())
 zero_controls={c:max(abs(r["cross_angle_m_plus_1_minus_m_deg"]) for r in pair_rows if r["condition"]==c) for c in ("no_prism","constant_index")}
 control_total_angles={c:max(r["total_angular_separation_deg"] for r in pair_rows if r["condition"]==c) for c in ("no_prism","constant_index")}
 checks={"frozen_source_hashes_match":True,"88_assigned_orders_44_to_131":len(intervals)==88,"87_adjacent_pairs_have_common_q":len(pairs)==87,"all_435_q_samples_traced_for_each_condition":len(pair_rows)==len(pairs)*len(QFRACS)*len(conditions),"no_prism_and_constant_index_controls_coincident":max(zero_controls.values())<1e-10 and max(control_total_angles.values())<1e-10,"dispersive_caF2_changes_cross_direction":pair_summary["dispersive_CaF2"]["minimum_abs_cross_angle_deg"]>max(zero_controls.values())+1e-8,"grating_direction_matches_independent_vector_law":max(x["grating_direction"] for x in condition_errors.values())<2e-10,"native_snell_positions_and_directions_match_independent_vectors":max(max(v for k,v in e.items() if k!="grating_direction") for e in condition_errors.values())<2e-10,"native_material_matches_frozen_sellmeier":max(abs(s["n_native_face1"]-s["n_used_for_trace"]) for c in conditions[1:] for byorder in all_summaries[c].values() for s in byorder.values())<2e-12,"all_full_circular_pupils_pass_grating_and_prism_clear_apertures":all(v["grating_full_circle_aperture_all_pass"] and (v["prism_full_circle_aperture_all_pass"] is not False) for v in aperture_summary.values()),"planar_pupil_map_affine_residual_below_1e-8mm":max_affine<1e-8,"refined_pupil_bounds_change_below_0p001mm":max(r["max_bound_change_mm"] for r in convergence)<1e-3,"area_overlap_test_recorded_for_all_matched_order_samples":all("beam_area_overlap_confirmed" in r for r in pair_rows)}
 if not all(checks.values()): raise RuntimeError(f"Prism model check failed: {checks}")
 summary={"task_id":"TASK_OPTILAND_PAPER_PRISM_20261106_01","scope":"25 mm collimated parallel beam -> ideal reflective plane echelle -> CaF2 prism with native planar refraction; no imaging lens, detector, slit, or fiber model","validation_level":"L2 native geometric trace plus exact independent vector Snell and analytic affine full-pupil footprint checks; not spectrograph L3 or resolution acceptance","software":{"optiland_distribution":importlib.metadata.version("optiland"),"optiland_module":optiland.__version__,"plotly":plotly.__version__},"parameters":{"band_nm":P["band_nm"],"orders":[44,131],"order_count":len(intervals),"adjacent_pair_count":len(pairs),"q_fraction_samples":list(QFRACS),"q_samples_per_adjacent_pair":len(QFRACS),"pupil_points_per_native_bundle":len(pupil_xy),"beam_diameter_mm":P["beam_diameter_mm"],"prism_apex_deg":P["prism_apex_deg"],"reference_prism_incidence_deg":41.74168511043255,"n_CaF2_200_400_600":nvals,"Sellmeier_reference_point_max_abs_n_residual":material_check["max_abs_n_residual"],"common_observation_plane_distance_after_exit_mm":100.0,"observation_plane_role":"free-space comparison only; not a detector"},"ray_counts":{"unique_order_sample_entries_per_condition":sum(len(x) for x in entries.values()),"pupil_rays_per_entry":len(pupil_xy),"native_rays_per_condition":sum(len(x) for x in entries.values())*len(pupil_xy),"all_conditions_rays":len(all_rays),"matched_order_samples_per_condition":len(pair_rows)//len(conditions),"native_face1_sample_ray_min_positive":min(aperture_summary[c]["minimum_positive_face1_ray_count_per_bundle"] for c in conditions[1:]),"native_face2_sample_ray_min_positive":min(aperture_summary[c]["minimum_positive_face2_ray_count_per_bundle"] for c in conditions[1:])},"native_vs_independent_max_residuals":condition_errors,"aperture_and_full_pupil_checks":aperture_summary,"matched_order_comparison":pair_summary,"control_max_total_angle_deg":control_total_angles,"material_benchmark":material_check,"pupil_refinement":{"levels":[25,73],"max_bound_change_mm":max(r["max_bound_change_mm"] for r in convergence),"max_affine_fit_residual_mm":max_affine,"results_file":"pupil_convergence.csv"},"checks":checks,"interpretation":{"angular_order_sorting":"PASS in the sampled ideal geometric model: the dispersive CaF2 condition separates adjacent same-mλ order rays; both no-prism and constant-index controls remain coincident.","free_space_full_beams":"The exact 2D full-disk ellipses at the 100 mm reference plane are tested by center-in-ellipse containment; spatial overlap is reported separately from angular separation.","f300_projection":"Analytical 300 mm focal-length equivalent only; no actual camera, detector, PSF, resolution or throughput was modeled."},"limits":["The grating is an ideal planar reflective echelle with project-local direction interaction; no blaze efficiency, polarization or physical groove profile.","The prism material model uses Corning 2014 coefficients relative to nitrogen at 20 C; ambient index n=1 is the boundary approximation.","Full-band performance between sampled wavelengths is not certified; this stage checks order-band edge/center points and five matched-mλ samples for all 87 adjacent pairs.","A common free-space observation plane is not an image plane and does not establish pixel-level order separation or instrument resolution."]}
 (OUT/"material_benchmark.json").write_text(json.dumps(material_check,indent=2,ensure_ascii=False),encoding="utf-8")
 (OUT/"step2_prism_validation_summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
 save_static_figure(P,F,c1,c2,pupil_names,all_rays,pair_rows)
 draw_outputs(P,F,material,c1,c2,basis,pupil_names,all_rays,pairs,pair_rows,all_summaries)
 html=(OUT/"step2_prism_interactive.html").read_text(encoding="utf-8")
 import re
 external=re.findall(r'<script[^>]+src=["\']([^"\']+)',html,re.I)
 html_check={"exists":True,"bytes":len(html.encode("utf-8")),"plotly_newplot_present":"Plotly.newPlot" in html,"scene_traces_present":"scatter3d" in html.lower() and "mesh3d" in html.lower(),"external_script_src_urls":external,"no_external_script_src":not external}
 if not html_check["plotly_newplot_present"] or not html_check["no_external_script_src"]:raise RuntimeError(f"Interactive HTML static check failed: {html_check}")
 (OUT/"html_static_check.json").write_text(json.dumps(html_check,indent=2),encoding="utf-8")
 input_files=[PARAM_FILE,INTERVAL_FILE,MATERIAL_FILE,DESIGN_FILE,MAP_FILE,GRATING_FILE,STEP1/"build_step1.py",STEP1/"step1_validation_summary.json"]
 outputs=[{"path":p.name,"bytes":p.stat().st_size,"sha256":sha(p)} for p in sorted(OUT.iterdir()) if p.is_file() and p.name not in {"manifest.json","build_stdout.log"}]
 manifest={"task_id":"TASK_OPTILAND_PAPER_PRISM_20261106_01","created_utc":__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds"),"run_log":"build_stdout.log (excluded from hash list because it is written by the parent shell)","source_code":{"path":"build_prism_model.py","sha256":sha(OUT/"build_prism_model.py")},"inputs":[{"path":str(x.relative_to(ROOT)),"bytes":x.stat().st_size,"sha256":sha(x)} for x in input_files],"outputs":outputs,"summary_checks":checks}
 (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
 print(json.dumps({"checks":checks,"n400":n400,"pair_summary":pair_summary,"aperture":aperture_summary,"max_residuals":condition_errors,"html":html_check},indent=2,ensure_ascii=False),flush=True)


if __name__=="__main__":
 main()
