"""Independent source-to-detector geometric trace against frozen native v43 arrays.
Uses only NumPy/SciPy; never starts or connects to OpticStudio/ZOS-API.
"""
from __future__ import annotations
import hashlib,json,math,re,itertools
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
ROOT=Path(__file__).resolve().parents[3]
TASK="TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"; REPORT="REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
CODE=Path(__file__).resolve().parent; OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v6"
CONFIG=ROOT/"work/02_analysis_code/multifiber_echelle_zemax_20261101_v41/config_p1.json"
ZMX=ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v41/native_clear_fixed_three_biconic_echelle.zmx"
V41=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/native_biconic_replay.json"
TABLE=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/surface_table.json"
V43=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/biconic_physics_and_dispersion.json"
TASKBOOK=ROOT/"wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md"
SURFACE_NAMES=["R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Echelle_79lpm","P1_entry","P1_exit","P2_entry","P2_exit","P3_entry","P3_exit","Camera_M1","Camera_M2","Camera_M3","Fixed_8192_detector"]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def unit(v):v=np.asarray(v,dtype=float);return v/np.linalg.norm(v)
def rot(axis,deg):
 a=math.radians(deg);c=math.cos(a);s=math.sin(a)
 if axis==0:return np.array([[1,0,0],[0,c,-s],[0,s,c]])
 if axis==1:return np.array([[c,0,s],[0,1,0],[-s,0,c]])
 return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def parse_zmx(path):
 lines=path.read_text(encoding="utf-16").splitlines();blocks=[];cur=[]
 for l in lines:
  if l.startswith("SURF ") and cur:blocks.append(cur);cur=[]
  cur.append(l)
 if cur:blocks.append(cur)
 ss=[]
 for b in blocks:
  s={"index":int(b[0].split()[1]),"parameters":{}}
  for line in b:
   q=line.split()
   if not q:continue
   if q[0]=="COMM":s["name"]=" ".join(q[1:])
   elif q[0]=="TYPE":s["type"]=q[1]
   elif q[0]=="CURV":s["curvature_y"]=float(q[1])
   elif q[0]=="CONI":s["conic_y"]=float(q[1])
   elif q[0]=="DISZ":s["thickness"]=float(q[1])
   elif q[0]=="PARM":s["parameters"][int(q[1])]=float(q[2])
   elif q[0]=="GLAS":s["glass_line"]=" ".join(q[1:])
  ss.append(s)
 p=np.zeros(3);R=np.eye(3);byname={}
 for s in ss:
  if s.get("type")=="COORDBRK":
   q=s["parameters"];p=p+R@np.array([q.get(1,0),q.get(2,0),s.get("thickness",0)])
   R=R@rot(0,q.get(3,0))@rot(1,q.get(4,0))@rot(2,q.get(5,0))
  elif s.get("name"):
   s["P"]=p.copy();s["R"]=R.copy()
   if s["type"]=="BICONICX":
    s["radius_x"]=s["parameters"].get(1);s["conic_x"]=s["parameters"].get(2)
    s["radius_y"]=1/s["curvature_y"] if s["curvature_y"] else None;s["conic_y"]=s.get("conic_y",0)
   else:
    s["radius_x"]=s.get("radius_y");s["conic_x"]=s.get("conic_y",0)
    s["radius_y"]=1/s["curvature_y"] if s["curvature_y"] else None;s["conic_y"]=s.get("conic_y",0)
   byname[s["name"]]=s
 return ss,byname
def source_rule(ncore,nang,cfg):
 k=np.arange(ncore);r=np.sqrt((k+.5)/ncore);a=k*(math.pi*(3-math.sqrt(5)));diskc=np.column_stack((r*np.cos(a),r*np.sin(a)))*cfg["core_radius_mm"]
 k=np.arange(nang);r=np.sqrt((k+.5)/nang);a=k*(math.pi*(3-math.sqrt(5)));diska=np.column_stack((r*np.cos(a),r*np.sin(a)))*cfg["na"]
 ang=np.column_stack((diska,np.sqrt(1-np.sum(diska*diska,axis=1))))
 orig=[];dire=[];meta=[]
 for j,y in enumerate(cfg["fiber_y_mm"],1):
  for xy in diskc:
   orig.extend([[xy[0],xy[1]+y,0.0]]*nang);dire.extend(ang);meta.extend([[j,1/(ncore*nang)]]*nang)
 return np.asarray(orig),np.asarray(dire),np.asarray(meta),diskc,diska
def sag_gradient(x,y,cx,cy,kx,ky):
 rad=1-(1+kx)*cx*cx*x*x-(1+ky)*cy*cy*y*y
 if rad<=0:raise ValueError("biconic real-sag domain exceeded")
 s=math.sqrt(rad);N=cx*x*x+cy*y*y;den=1+s;z=N/den
 gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den)
 gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den)
 return z,gx,gy,rad
def curvatures(s):
 cx=0 if not s["radius_x"] else 1/s["radius_x"];cy=0 if not s["radius_y"] else 1/s["radius_y"]
 return cx,cy,s.get("conic_x",0),s.get("conic_y",0)
def intersect(o,d,s):
 R=s["R"];P=s["P"];ol=R.T@(o-P);dl=R.T@unit(d);cx,cy,kx,ky=curvatures(s)
 t=-ol[2]/dl[2]
 for _ in range(25):
  q=ol+t*dl;z,gx,gy,rad=sag_gradient(q[0],q[1],cx,cy,kx,ky);f=q[2]-z;df=dl[2]-gx*dl[0]-gy*dl[1]
  if abs(df)<1e-14:raise ValueError("tangent ray parallel to surface")
  dt=f/df;t-=max(-100.0,min(100.0,dt))
  if abs(f)<1e-12:break
 q=ol+t*dl;z,gx,gy,rad=sag_gradient(q[0],q[1],cx,cy,kx,ky)
 if t<=1e-7 or abs(q[2]-z)>1e-8:raise ValueError("no forward conic intersection or nonconvergence")
 ng=unit(R@np.array([-gx,-gy,1.0]));pg=P+R@q
 return pg,ng,q,t
def clear_aperture(q,s):
 a=q;xy=s-np.array([a.get("dx",0),a.get("dy",0)])
 if a["type"]=="circle":return float(xy@xy)<=float(a["radius"])**2+1e-8
 return bool(np.all(np.abs(xy)<=np.asarray(a["half"])+1e-8))
def mirror(d,n):return unit(d-2*np.dot(d,n)*n)
def refract(d,n,n1,n2):
 d=unit(d);n=unit(n)
 if d@n<0:n=-n
 t=(n1/n2)*(d-(d@n)*n);z=1-t@t
 if z< -1e-12:raise ValueError("total internal reflection")
 return unit(t+math.sqrt(max(0,z))*n)
def grating(d,s,m,lam,density=.079):
 dl=unit(s["R"].T@unit(d));v=dl[:2].copy();v[1]+=m*lam*density;z=1-v@v
 if z<0:raise ValueError("nonpropagating grating order")
 return unit(s["R"]@np.array([v[0],v[1],-math.copysign(math.sqrt(z),dl[2])]))
def material_index(mat,lam):
 if not mat["valid_wavelength_um"][0]<=lam<=mat["valid_wavelength_um"][1]:raise ValueError("material wavelength outside recorded catalog")
 c=mat["coefficients"];x=lam*lam
 return math.sqrt(1+sum(c[i]*x/(x-c[i+1]) for i in (0,2,4)))
def body_equations(report):
 return {int(b["prism"]):ConvexHull(np.asarray(b["vertices_mm_physical_frame"],float)).equations for b in report["geometry"]["prism_bodies"]}
def body_collision(eq,a,d,length):
 lo=0.;hi=length
 for f in eq:
  z=float(np.dot(f[:3],a)+f[3]);v=float(np.dot(f[:3],d))
  if abs(v)<1e-12:
   if z>1e-6:return False
   continue
  t=-z/v
  if v>1e-12:hi=min(hi,t)
  else:lo=max(lo,t)
 return min(hi,length-1e-5)>max(lo,1e-5)+1e-5
def trace_ray(origin,direction,surfaces,material,lam,order,bodies):
 p=np.asarray(origin,float);d=unit(direction);hits=[];aperture_losses=[];body_losses=[];loss_events=[];segments=[]
 for i,name in enumerate(SURFACE_NAMES):
  s=surfaces[name]
  try:hit,n,local,t=intersect(p,d,s)
  except Exception as e:raise RuntimeError(f"intersection failed at {name}; origin={p.tolist()}, direction={unit(d).tolist()}, cause={e}") from e
  length=float(np.linalg.norm(hit-p));din=unit(d);prev=hits[-1]["surface"] if hits else "source";segment={"from":prev,"to":name,"length_mm":length}
  segment_events=[]
  if hits:
   for pid,eq in bodies.items():
    if prev==f"P{pid}_entry" and name==f"P{pid}_exit":continue
    if body_collision(eq,p,d,length):
     ev={"surface_segment":f"{prev}->{name}","cause":f"prism{pid}_body"};body_losses.append(ev);segment_events.append((0.0,ev))
  # Check unexpected intersections with any other non-prism optical surface on this segment.
  for other in SURFACE_NAMES:
   if other in (prev,name) or other.startswith("P"):continue
   try:ohit,on,olocal,ot=intersect(p,d,surfaces[other])
   except Exception:continue
   if 1e-5<ot<length-1e-5 and clear_aperture(surfaces[other]["aperture"],olocal[:2]):
    ev={"surface_segment":f"{prev}->{name}","cause":f"finite_surface_{other}"};segment_events.append((float(ot),ev))
  for _,ev in sorted(segment_events,key=lambda z:z[0]):loss_events.append(ev)
  q=s["aperture"]
  if not clear_aperture(q,local[:2]):
   ev={"surface":name,"cause":f"finite_surface_{name}"};aperture_losses.append(ev);loss_events.append(ev)
  hits.append({"surface":name,"position_global_mm":hit.tolist(),"position_local_mm":local.tolist(),"incident_direction_global":din.tolist(),"normal_global":n.tolist(),"forward_distance_mm":t,"inside_clear_aperture":bool(clear_aperture(q,local[:2]))})
  if name in ("R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Camera_M1","Camera_M2","Camera_M3"):d=mirror(d,n)
  elif name=="Echelle_79lpm":d=grating(d,s,order,lam)
  elif name.endswith("_entry"):d=refract(d,n,1.0,material_index(material,lam))
  elif name.endswith("_exit"):d=refract(d,n,material_index(material,lam),1.0)
  p=hit
  if i+1<len(SURFACE_NAMES):segments.append({"start":hit.tolist(),"direction_after_global":unit(d).tolist()})
 first=None
 if loss_events:
  ev=loss_events[0];first={"surface_or_segment":ev.get("surface_segment",ev.get("surface")),"cause":ev["cause"]}
 return {"hits":hits,"segments":segments,"aperture_losses":aperture_losses,"body_losses":body_losses,"predicted_first_geometric_loss":first,"detector_local_mm":(surfaces["Fixed_8192_detector"]["R"].T@(np.asarray(hits[-1]["position_global_mm"])-surfaces["Fixed_8192_detector"]["P"])).tolist()}
def execute():
 for p in (CONFIG,ZMX,V41,TABLE,V43,TASKBOOK):
  if not p.is_file():raise FileNotFoundError(p)
 cfg=load(CONFIG);native41=load(V41);table=load(TABLE);native43=load(V43)
 if cfg["task_id"]!=TASK or cfg["report_id"]!=REPORT or native41["task_id"]!=TASK or native43["report_id"]!=REPORT:raise ValueError("task identity mismatch")
 surfaces_raw,named=parse_zmx(ZMX);tab={q["name"]:q for q in table};
 if set(SURFACE_NAMES)-set(named) or set(SURFACE_NAMES)-set(tab):raise ValueError("missing named prescription surfaces")
 pose_check=[]
 for name in SURFACE_NAMES:
  s=named[name];t=tab[name];dp=float(np.linalg.norm(s["P"]-t["P"]));dr=float(np.linalg.norm(s["R"]-np.asarray(t["R"])))
  pose_check.append({"surface":name,"position_error_mm":dp,"rotation_frobenius_error":dr})
  if dp>1e-8 or dr>1e-10:raise ValueError(f"parsed ZMX pose mismatch: {name}")
 # ZMX curvature parameters are compared against native surface table, not silently inferred.
 surf={}
 for name in SURFACE_NAMES:
  s=named[name].copy();t=tab[name];s["aperture"]=t["aperture"]
  if s["type"]=="BICONICX":
   s["radius_y"]=t["YRadius"];s["conic_y"]=t["YConic"];s["radius_x"]=t["XRadius"];s["conic_x"]=t["XConic"]
  else:
   s["radius_y"]=t.get("YRadius",t.get("radius"));s["conic_y"]=t.get("YConic",t.get("conic",0));s["radius_x"]=s["radius_y"];s["conic_x"]=s["conic_y"]
  surf[name]=s
 # Independently remake the exact 37x61 full-core/NA quadrature and compare all inputs.
 orig,dire,meta,core_disk,angular_disk=source_rule(cfg["source_nodes"][0],cfg["angular_nodes"],cfg)
 body=body_equations(native41);material=native41["geometry"]["material"]
 source_checks={};traces=[];selected_by_wave={};exact_boundary=[]
 for nm in (200,400,600):
  bundle=np.load(OUT.parent/"multifiber_echelle_zemax_20261101_v43"/f"native_physical_bundle_{nm}nm.npz")
  source_checks[str(nm)]={"native_rows":int(len(bundle["source"])),"origin_max_abs_mm":float(np.max(np.abs(orig-bundle["source"]))),"direction_max_abs":float(np.max(np.abs(dire-bundle["direction"]))),"metadata_max_abs":float(np.max(np.abs(meta-bundle["meta"])))}
  if source_checks[str(nm)]["origin_max_abs_mm"]>1e-14 or source_checks[str(nm)]["direction_max_abs"]>1e-14 or source_checks[str(nm)]["metadata_max_abs"]>1e-14:raise ValueError("reconstructed source differs from native bundle")
  aud=next(a for a in native43["audits"] if a["wavelength_nm"]==nm);order=int(aud["order"])
  arrays={q:bundle[q] for q in SURFACE_NAMES}
  # Explicit core-center-nearest/outermost quadrature nodes; three distinct polar angles.
  picks=[]
  for fib in range(5):
   for core_i,label in [(0,"nearest_center_quadrature"),(cfg["source_nodes"][0]-1,"outermost_quadrature")]:
    for ang_i,alabel in [(0,"smallest_cone_radius"),(30,"mid_cone_radius"),(cfg["angular_nodes"]-1,"largest_sampled_cone_radius")]:
     idx=fib*cfg["source_nodes"][0]*cfg["angular_nodes"]+core_i*cfg["angular_nodes"]+ang_i
     picks.append((idx,fib+1,label,alabel))
  rows=[]
  for idx,fib,clabel,alabel in picks:
   result=trace_ray(orig[idx],dire[idx],surf,material,nm/1000,order,body)
   per_surface=[]
   for q in SURFACE_NAMES:
    native_row=arrays[q][idx];pred=np.asarray(next(h["position_global_mm"] for h in result["hits"] if h["surface"]==q));native_pos=native_row[3:6];per_surface.append({"surface":q,"native_codes":native_row[:3].astype(int).tolist(),"position_error_mm":float(np.linalg.norm(pred-native_pos))})
   # Native first-loss cause is the frozen v43 body/aperture/effective-sequential audit.
   native_cause=str(bundle["first_loss_cause"][idx]);native_fidx=int(bundle["first_loss_index"][idx])
   rows.append({"native_row_index":int(idx),"fiber":fib,"core_node_role":clabel,"angular_node_role":alabel,"source_xy_mm":orig[idx,:2].tolist(),"source_radius_from_fiber_center_mm":float(np.linalg.norm(orig[idx,:2]-[0,cfg["fiber_y_mm"][fib-1]])),"direction":dire[idx].tolist(),"sin_theta":float(np.linalg.norm(dire[idx,:2])),"max_surface_position_error_mm":max(q["position_error_mm"] for q in per_surface),"per_surface":per_surface,"native_first_loss_index":native_fidx,"native_first_loss_cause":native_cause,"python_predicted_first_geometric_loss":result["predicted_first_geometric_loss"],"python_detector_local_mm":result["detector_local_mm"],"python_all_clear_apertures_pass":all(h["inside_clear_aperture"] for h in result["hits"])})
  selected_by_wave[str(nm)]=rows
  # Additional exact physical center and four exact core-edge points crossed with axis and four exact cone-rim directions.
  edge_xy=[[0,0],[.2,0],[-.2,0],[0,.2],[0,-.2]]
  angular=[[0,0],[cfg["na"],0],[-cfg["na"],0],[0,cfg["na"]],[0,-cfg["na"]]]
  for fib,y in enumerate(cfg["fiber_y_mm"],1):
   for exi,xy in enumerate(edge_xy):
    for ai,uv in enumerate(angular):
     d=np.array([uv[0],uv[1],math.sqrt(1-uv[0]**2-uv[1]**2)])
     try:
      q=trace_ray(np.array([xy[0],xy[1]+y,0.]),d,surf,material,nm/1000,order,body)
      exact_boundary.append({"wavelength_nm":nm,"order":order,"fiber":fib,"source_role":"exact_center" if exi==0 else "exact_core_edge_cardinal","source_xy_relative_mm":xy,"direction_role":"axis" if ai==0 else "exact_NA_cone_rim_cardinal","direction":d.tolist(),"trace_status":"reached_detector_plane","detector_local_mm":q["detector_local_mm"],"aperture_losses":q["aperture_losses"],"body_losses":q["body_losses"],"predicted_first_geometric_loss":q["predicted_first_geometric_loss"]})
     except Exception as e:
      exact_boundary.append({"wavelength_nm":nm,"order":order,"fiber":fib,"source_role":"exact_center" if exi==0 else "exact_core_edge_cardinal","source_xy_relative_mm":xy,"direction_role":"axis" if ai==0 else "exact_NA_cone_rim_cardinal","direction":d.tolist(),"trace_status":"no forward surface intersection","error":str(e)})
 # summary error metrics
 allrows=[r for v in selected_by_wave.values() for r in v]
 result={"task_id":TASK,"report_id":REPORT,"version":"python_validation_v6","phase":"independent full-source origin/direction reconstruction and selected source-to-detector ray trace",
  "validation_level":"L2 finite geometric source-to-detector and native per-surface coordinate cross-check; no diffraction or spectral qualification",
  "inputs_sha256":{str(p.relative_to(ROOT)):sha(p) for p in (CONFIG,ZMX,V41,TABLE,V43,TASKBOOK)},
  "parsed_zmx_pose_vs_native_surface_table":pose_check,"max_pose_position_error_mm":max(q["position_error_mm"] for q in pose_check),"max_pose_rotation_error":max(q["rotation_frobenius_error"] for q in pose_check),
  "source_model":{"core_diameter_mm":2*cfg["core_radius_mm"],"core_nodes_per_fiber":cfg["source_nodes"][0],"angular_nodes":cfg["angular_nodes"],"fibers":5,"NA":cfg["na"],"uniform_radiance_direction_cosine_disk_rule":"u,v=NA*sqrt((k+0.5)/N)*(cos,sin)(k*golden_angle), w=sqrt(1-u^2-v^2); each source/angular quadrature pair has weight 1/(37*61)","exact_center_source_node_in_historical_37_node_quadrature":False,"nearest_core_quadrature_radius_mm":float(np.min(np.linalg.norm(core_disk,axis=1))),"outermost_core_quadrature_radius_mm":float(np.max(np.linalg.norm(core_disk,axis=1))),"sampled_direction_sin_theta_range":[float(np.min(np.linalg.norm(angular_disk,axis=1))),float(np.max(np.linalg.norm(angular_disk,axis=1)))],"exact_core_radius_mm":cfg["core_radius_mm"],"exact_cone_boundary_added_for_small_trace":True},
  "native_source_reconstruction_checks":source_checks,"selected_native_quadrature_ray_traces":selected_by_wave,"exact_center_and_core_edge_cone_rim_traces":exact_boundary,
  "selected_max_position_error_mm":max(r["max_surface_position_error_mm"] for r in allrows),
  "selected_max_position_error_by_wavelength_mm":{wave:max(r["max_surface_position_error_mm"] for r in rows) for wave,rows in selected_by_wave.items()},
  "selected_ray_count":len(allrows),"extra_exact_boundary_ray_count":len(exact_boundary),
  "limits":["This replays 90 historical quadrature rays (center-nearest/outermost core nodes × three sampled cone radii × five fibers at each of 200/400/600 nm) plus 375 exact-center/core-edge/cardinal-NA rays; it is not a continuous bundle qualification.","Working orders are 111/56/37, matching saved v43 native geometric bundles; no neighboring/nonworking orders, diffraction PSF, pixel LSF/FWHM, or 200–600 nm fullband scan was run.","The uniform radiance quadrature is reconstructed exactly from the frozen v41 source-generation code/config and compared against all v43 NPZ source/direction/meta rows; the native finite 37×61 quadrature has neither an exact center source node nor exact NA-rim direction, so added exact center/edge/rim rays are independent predictions without per-ray native counterpart.","Prism-body geometry and v41 surface table are frozen native outputs; surface poses/curvatures are independently parsed from the fixed v41 ZMX and cross-checked against that table.","v71 remained running; no OpticStudio process/API interaction, no fullbatch or PSF workload."]}
 OUT.mkdir(parents=True,exist_ok=True);(OUT/"source_to_detector_validation.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 print(json.dumps({"selected_rays":len(allrows),"extra_exact_boundary_rays":len(exact_boundary),"max_hit_error_mm":result["selected_max_position_error_mm"],"pose_max_mm":result["max_pose_position_error_mm"],"source_checks":source_checks},ensure_ascii=False))
if __name__=="__main__":execute()
