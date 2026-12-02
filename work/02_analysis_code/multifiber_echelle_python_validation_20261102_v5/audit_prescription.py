"""Read-only OpticStudio ZMX prescription audit and coordinate reconstruction.

No OpticStudio/ZOS-API interaction. Parses UTF-16 ZMX surface blocks and
reconstructs sequential coordinate-break poses using intrinsic XYZ rotations.
"""
from __future__ import annotations
import hashlib, json, math, re
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
TASK_ID="TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT_ID="REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
MODELS={
 "v20":ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v20/native_conical_echelle_fixed_finite_prisms.zmx",
 "v57":ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx",
 "v71":ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v71/fixed_v57_181node_full_core_400nm_order56.zmx",
}
V20_REPORT=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20/native_p1_seed_report.json"
V20_TABLE=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20/surface_table.json"
V57_REPORT=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/field_shift_validation.json"
V71_REPORT=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71/continuation.json"
OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v5/prescription_audit.json"

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def rot(axis,deg):
 a=math.radians(deg);c=math.cos(a);s=math.sin(a)
 if axis==0:return np.array([[1,0,0],[0,c,-s],[0,s,c]])
 if axis==1:return np.array([[c,0,s],[0,1,0],[-s,0,c]])
 return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def parse_model(path):
 text=path.read_text(encoding="utf-16"); blocks=[];cur=[]
 for line in text.splitlines():
  if line.startswith("SURF ") and cur:blocks.append(cur);cur=[]
  cur.append(line)
 if cur:blocks.append(cur)
 surfaces=[]
 for block in blocks:
  s={"index":int(block[0].split()[1]),"comment":"","parameters":{},"raw":[]}
  for line in block:
   q=line.split()
   if not q:continue
   if q[0]=="COMM":s["comment"]=" ".join(q[1:])
   elif q[0]=="TYPE":s["type"]=q[1]
   elif q[0]=="CURV":s["curvature_per_mm"]=float(q[1])
   elif q[0]=="CONI":s["conic"]=float(q[1])
   elif q[0]=="DISZ":s["thickness_mm"]=float(q[1])
   elif q[0]=="PARM":s["parameters"][int(q[1])]=float(q[2])
   elif q[0] in ("DIAM","MEMA","CLAP","SQAP","GLAS","MIRR","OBDC","OBDS","OBDC","OBDS","OBDA","OBDB","OBDP","OBDR","OBDX","OBDY","OBDZ","OBDC","OBDX","OBDY","OBDZ"):
    s.setdefault("surface_data",[]).append(line.strip())
  surfaces.append(s)
 p=np.zeros(3);R=np.eye(3);named={};poses=[]
 for s in surfaces:
  if s.get("type")=="COORDBRK":
   q=s["parameters"]
   p=p+R@np.array([q.get(1,0.0),q.get(2,0.0),s.get("thickness_mm",0.0)])
   R=R@rot(0,q.get(3,0.0))@rot(1,q.get(4,0.0))@rot(2,q.get(5,0.0))
  else:
   s["origin_global_mm"]=p.tolist();s["rotation_local_to_global"]=R.tolist()
   if s.get("comment"):named[s["comment"]]=s
 return surfaces,named

def unit(v):
 v=np.asarray(v,dtype=float);return v/np.linalg.norm(v)
def conic_hit(origin,direction,pose,curv,conic):
 R=np.asarray(pose["rotation_local_to_global"],float);P=np.asarray(pose["origin_global_mm"],float)
 o=R.T@(np.asarray(origin)-P);d=R.T@unit(direction);c=float(curv);k=float(conic)
 if abs(c)<1e-18:t=-o[2]/d[2]
 else:
  A=-0.5*c*(d[0]**2+d[1]**2);B=d[2]-c*(o[0]*d[0]+o[1]*d[1]);C=o[2]-0.5*c*(o[0]**2+o[1]**2)
  roots=np.roots([A,B,C]) if abs(A)>1e-18 else np.array([-C/B])
  valid=[float(q.real) for q in roots if abs(q.imag)<1e-10 and q.real>1e-8]
  if not valid:raise ValueError("no forward conic intersection")
  t=min(valid)
 q=o+t*d;rad=1-(1+k)*c*c*(q[0]**2+q[1]**2)
 if rad<0:raise ValueError("conic outside real aperture")
 sag=c*(q[0]**2+q[1]**2)/(1+math.sqrt(rad)) if abs(c)>1e-18 else 0.0
 if abs(q[2]-sag)>1e-7:raise ValueError("conic root/sag mismatch")
 nloc=unit(np.array([-c*q[0],-c*q[1],1.0]));nhit=P+R@q;ng=unit(R@nloc)
 return nhit,ng
def reflect(d,n):
 d=unit(d);n=unit(n);return unit(d-2*np.dot(d,n)*n)
def refract(d,n,n1,n2):
 d=unit(d);n=unit(n)
 if np.dot(d,n)<0:n=-n
 tangent=(n1/n2)*(d-np.dot(d,n)*n);q=1-np.dot(tangent,tangent)
 if q< -1e-12:raise ValueError("total internal reflection")
 return unit(tangent+math.sqrt(max(0,q))*n)
def grating(d,pose,m,lam_um,density):
 R=np.asarray(pose["rotation_local_to_global"],float);dl=unit(R.T@unit(d));t=dl[:2].copy();t[1]+=m*lam_um*density;u=float(t@t)
 if u>=1:raise ValueError("evanescent grating order")
 return unit(R@np.array([t[0],t[1],-math.copysign(math.sqrt(1-u),dl[2])]))
def trace_small_v20(v20,table,named):
 case=next(c for c in v20["cases"] if c["wavelength_um"]==0.400 and c["order"]==56)
 material=v20["geometry"]["material"]; coeff=material["coefficients"];lam=0.400;x=lam*lam
 nmat=math.sqrt(1+sum(coeff[i]*x/(x-coeff[i+1]) for i in (0,2,4)))
 names=["R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Echelle_79lpm","P1_entry","P1_exit","P2_entry","P2_exit","P3_entry","P3_exit","Camera_OAP","Fixed_8192_detector"]
 poses={name:{"origin_global_mm":named[name]["origin_global_mm"],"rotation_local_to_global":named[name]["rotation_local_to_global"]} for name in names};tab={a["name"]:a for a in table};rows=[]
 for fiber in range(5):
  native={name:np.asarray(case["rays"][name][fiber],float) for name in names}
  # Launch at the saved R1 hit and infer only the outgoing segment direction
  # from the saved R1->R2 chord. After R2 every hit is independently predicted.
  p=native[names[0]][3:6].copy();p2=native[names[1]][3:6].copy();d=unit(p2-p);observations=[]
  for idx,name in enumerate(names):
   pose=poses[name];spec=named[name]
   if idx==0:
    nhit=p.copy();R=np.asarray(pose["rotation_local_to_global"]);P=np.asarray(pose["origin_global_mm"]);q=R.T@(p-P);n=unit(R@np.array([-spec.get("curvature_per_mm",0)*q[0],-spec.get("curvature_per_mm",0)*q[1],1.0]))
   else:
    nhit,n=conic_hit(p,d,pose,spec.get("curvature_per_mm",0.0),spec.get("conic",0.0))
   obs=native[name];poserr=float(np.linalg.norm(nhit-obs[3:6]))
   chord_err=None
   if idx>0:
    previous_native=native[names[idx-1]][3:6]
    native_chord=unit(obs[3:6]-previous_native)
    chord_err=float(math.atan2(np.linalg.norm(np.cross(unit(d),native_chord)),np.dot(unit(d),native_chord)))
   observations.append({"surface":name,"hit_position_error_mm":poserr,"incoming_direction_vs_native_intersection_chord_error_rad":chord_err})
   if idx>0 and name in ("R2_relay_OAP","C_spectrometer_OAP","Camera_OAP"):d=reflect(d,n)
   elif name=="Echelle_79lpm":d=grating(d,pose,56,lam,0.079)
   elif name.endswith("_entry"):d=refract(d,n,1.0,nmat)
   elif name.endswith("_exit"):d=refract(d,n,nmat,1.0)
   p=nhit
  rows.append({"fiber":fiber+1,"wavelength_nm":400,"order":56,"surfaces":observations,"max_position_error_mm":max(a["hit_position_error_mm"] for a in observations),"max_direction_error_rad":max(a["incoming_direction_vs_native_intersection_chord_error_rad"] or 0.0 for a in observations),"independent_after_surface":"R1_relay_OAP (R1->R2 chord from native hitpoints seeds outgoing direction; all subsequent surfaces/interactions computed independently)"})
 return {"initialization":"native R1 and R2 global hitpoints define the initial outgoing direction at R1; all subsequent ray/surface intersections plus reflection, grating and Snell interactions for R2 through detector are computed independently", "rays":rows}

def trace_v57_detector(v20,v57,named):
 case=next(c for c in v20["cases"] if c["wavelength_um"]==0.400 and c["order"]==56)
 mat=v20["geometry"]["material"];coeff=mat["coefficients"];lam=0.400;x=lam*lam;nmat=math.sqrt(1+sum(coeff[i]*x/(x-coeff[i+1]) for i in (0,2,4)))
 names=["R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Echelle_79lpm","P1_entry","P1_exit","P2_entry","P2_exit","P3_entry","P3_exit","Camera_OAP","Fixed_8192_detector"]
 poses={name:{"origin_global_mm":named[name]["origin_global_mm"],"rotation_local_to_global":named[name]["rotation_local_to_global"]} for name in names}
 fields=v57["fixed_configuration"]["assigned_fields"][:5];rows=[]
 for i,field in enumerate(fields):
  p1=np.asarray(case["rays"][names[0]][i][3:6],float);p2=np.asarray(case["rays"][names[1]][i][3:6],float);p=p1.copy();d=unit(p2-p1);hits=[]
  for idx,name in enumerate(names):
   pose=poses[name];spec=named[name]
   if idx==0:
    hit=p.copy();R=np.asarray(pose["rotation_local_to_global"]);P=np.asarray(pose["origin_global_mm"]);q=R.T@(p-P);normal=unit(R@np.array([-spec.get("curvature_per_mm",0)*q[0],-spec.get("curvature_per_mm",0)*q[1],1.0]))
   else:hit,normal=conic_hit(p,d,pose,spec.get("curvature_per_mm",0),spec.get("conic",0))
   hits.append(hit)
   if idx>0 and name in ("R2_relay_OAP","C_spectrometer_OAP","Camera_OAP"):d=reflect(d,normal)
   elif name=="Echelle_79lpm":d=grating(d,pose,56,lam,0.079)
   elif name.endswith("_entry"):d=refract(d,normal,1.0,nmat)
   elif name.endswith("_exit"):d=refract(d,normal,nmat,1.0)
   p=hit
  detpose=poses["Fixed_8192_detector"];pred_local=np.asarray(detpose["rotation_local_to_global"],float).T@(hits[-1]-np.asarray(detpose["origin_global_mm"],float))
  target=np.asarray(field["chief_ray_detector_local_mm"],float);rows.append({"field":field["label"],"predicted_detector_local_mm":pred_local.tolist(),"native_detector_local_mm":target.tolist(),"position_error_mm":float(np.linalg.norm(pred_local-target)),"per_surface_predicted_hits_global_mm":[q.tolist() for q in hits]})
 return {"wavelength_nm":400,"order":56,"initialization":"first R1-to-R2 segment direction is derived from saved v20 native center-ray hits; upstream R1/R2/C geometry is shared by v57; remaining trajectory uses parsed v57/v71 ZMX surface poses and independent interactions","rows":rows,"max_detector_local_position_error_mm":max(r["position_error_mm"] for r in rows)}

def run():
 for x in (V20_REPORT,V20_TABLE,V57_REPORT,V71_REPORT,*MODELS.values()):
  if not x.is_file():raise FileNotFoundError(x)
 v20=load(V20_REPORT);v20_table=load(V20_TABLE);v57=load(V57_REPORT);v71=load(V71_REPORT)
 models={};pose_checks=[]
 for v,path in MODELS.items():
  surfaces,named=parse_model(path)
  models[v]={"path":str(path.relative_to(ROOT)),"sha256":sha(path),"surface_count":len(surfaces),"surfaces":surfaces,
             "wavelength_slots_um":[float(x) for x in re.findall(r"WAVM\s+([0-9.Ee+-]+)",path.read_text(encoding="utf-16"))],
             "named_surface_count":len(named)}
  if v=="v20":
   for expected in v20["poses"]:
    actual=named[expected["name"]]; dp=float(np.linalg.norm(np.array(actual["origin_global_mm"])-expected["target_origin_source_mm"]))
    dr=float(np.linalg.norm(np.array(actual["rotation_local_to_global"])-expected["target_rotation_source"]))
    pose_checks.append({"surface":expected["name"],"position_error_mm":dp,"rotation_frobenius_error":dr,"pass":dp<1e-8 and dr<1e-10})
 # Exact equality of fixed v57 and v71 prescription blocks excluding fields/metadata.
 def surface_signature(model):
  return [{k:s.get(k) for k in ("index","comment","type","curvature_per_mm","conic","thickness_mm","parameters","surface_data","origin_global_mm","rotation_local_to_global")} for s in model["surfaces"]]
 v57v71_same=surface_signature(models["v57"])==surface_signature(models["v71"])
 v57v71_active_same=all(surface_signature(models["v57"])[i]==surface_signature(models["v71"])[i] for i in range(37))
 # Compare 12 physical surface centers with frozen v20 table; this exposes version drift.
 tab={s["name"]:s for s in v20_table}; diffs=[]
 for name in tab:
  if name in models["v57"]["surfaces"]:
   continue
  s=models["v57"]
  act=next(x for x in s["surfaces"] if x.get("comment")==name)
  ref=tab[name]
  diffs.append({"surface":name,"v57_minus_v20_origin_mm":(np.array(act["origin_global_mm"])-np.array(ref["P"])).tolist(),"v20_table_origin_mm":ref["P"],"v57_origin_mm":act["origin_global_mm"]})
 # v57 and v71 deliver only final detector-chief data, not per-surface ray hit arrays.
 result={"task_id":TASK_ID,"report_id":REPORT_ID,"phase":"v5 independent native-prescription parse and coordinate reconstruction",
  "validation_level":"L2 geometry-frame reconstruction against saved v20 native poses; no independent ray trace yet",
  "inputs_sha256":{str(p.relative_to(ROOT)):sha(p) for p in (V20_REPORT,V20_TABLE,V57_REPORT,V71_REPORT,*MODELS.values())},
  "models":models,"v20_pose_checks":pose_checks,"v20_pose_checks_pass":all(x["pass"] for x in pose_checks),
  "v20_small_ray_trace":trace_small_v20(v20,v20_table,{s["comment"]:s for s in models["v20"]["surfaces"] if s.get("comment")}),
  "v57_current_model_center_ray_trace":trace_v57_detector(v20,v57,{s["comment"]:s for s in models["v57"]["surfaces"] if s.get("comment")}),
  "v57_v71_all_surface_blocks_equal":v57v71_same,"v57_v71_active_surfaces_0_to_36_equal":v57v71_active_same,"v20_to_v57_surface_origin_differences":diffs,
  "saved_ray_data_availability":{"v20":"27 wavelength/order cases; named surface ray rows contain status, global hit xyz, post-surface direction xyz for 5 channel-center rays per case.",
   "v43":"native NPZ contains 11,285 rays and per-surface hit/direction arrays, but it is a different optical geometry (three camera mirrors vs single v57/v71 Camera_OAP), so not a direct current-model comparator.",
   "v53":"native replay report contains surface-success/vignetting/law summaries and geometry table but no per-ray hitpoint array.",
   "v57":"six fields have final detector chief-ray rows and Huygens PSFs; no per-surface chief-ray rows persisted in report.",
   "v71":"310 sampled source-node rows in continuation (not all 905); saved per-node final detector coordinates and PSF files; no per-surface hitpoint/direction arrays."},
  "reconstruction_gaps":["The .ZMX stores material names/catalog references, not a self-contained glass dispersion table. The v20 native report does preserve the exact SUPRASIL_1_2A Sellmeier coefficients/catalog validity; use that versioned record for reconstruction.",
   "The 400 nm v57 report persists detector-chief rows but not per-surface actual ray hits/directions; a direct per-surface v57/v71 native comparison is unavailable from saved reports.",
   "The v20 ray table is a different downstream geometry from v57/v71 (notably grating-to-prism and camera layout positions); do not treat v20 ray footprints as the v57/v71 answer.",
   "The source launch direction needed for forward source-to-detector tracing is not explicitly stored in v57/v71 field reports. ZMX object/field/OBNA definitions and v20 source rotation exist, but exact initial ray construction must be inferred and validated before claiming full independent replay."],
  "limits":["The small five-ray 400 nm/order 56 geometric trace begins at saved native R1 hit points; it is not an independent source launch trace.","No OpticStudio, ZOS-API, fullband scan, PSF or LSF was run."]}
 OUT.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 print(json.dumps({"out":str(OUT),"poses":len(pose_checks),"all_pose_checks_pass":result["v20_pose_checks_pass"],"v57_v71_active_equal":v57v71_active_same,"max_position_error_mm":max(x["position_error_mm"] for x in pose_checks),"max_rotation_error":max(x["rotation_frobenius_error"] for x in pose_checks)},ensure_ascii=False))
if __name__=="__main__":run()
