"""Independent remaining stage1 gates: raw corners, tolerance runs, and stop-at-face diagnostics."""
from pathlib import Path
import csv,hashlib,json
import numpy as np
p=Path(__file__).resolve().parent;task=p.parent;stage=task/"stage1"
f=json.loads((task/"frozen_prescription.json").read_text(encoding="utf-8"))
L=[205.123,253.652,400.,546.079,588.2417337702772,588.389,599.271,600.]
M=[128,103,65,48,44,44,44,44]
D=f["detector"]["geometry"];C=np.array(D["center_design_mm"]);N=np.array(D["normal_design"]);U=np.array(D["main_axis_design"]);V=np.array(D["cross_axis_design"]);half=D["active_side_mm"]/2
checks={};sources={};results={}
def readlog(name,prefix,nkeys):
 path=stage/name;sources[name]=hashlib.sha256(path.read_bytes()).hexdigest();text=path.read_text(errors="replace");groups={}
 for line in text.splitlines():
  if line.startswith(prefix+","):
   a=np.array(list(map(float,line.split(",")[1:])))
   key=tuple(int(x) for x in a[:nkeys])
   groups.setdefault(key,[]).append(a[nkeys:])
 return {k:np.array(v) for k,v in groups.items()},text
def ordered(a,n,idcol=0):
 b=a[np.argsort(a[:,idcol])]
 if len(b)!=n or not np.array_equal(b[:,idcol],np.arange(n)):raise ValueError("wrong ray IDs")
 return b
def detector(end,prev):
 d=end-C;uv=np.column_stack([d@U,d@V]);valid=np.isfinite(end).all(axis=1)&(abs(d@N)<1e-7)&(np.max(abs(uv),axis=1)<=half)&(np.linalg.norm(end-prev,axis=1)<1e-8)
 return uv,valid
base={}
g,t=readlog("stage1_full_cases_v2_stdout.log","CASE_RAY",1)
checks["base_seven_complete"]="ALL_SEVEN_CASES_COMPLETE" in t
for (i,),a in g.items():
 a=ordered(a,4704,1);j=i if i<2 else i+1;base[j]=a[:,9:12]
path=stage/"stage1_full_eval_v2_stdout.log";text=path.read_text(errors="replace");sources[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
rows=[]
for line in text.splitlines():
 if line.startswith("RAY,"):
  a=np.array(list(map(float,line.split(",")[1:])));rows.append([a[0],*a[2:].reshape(-1,3)[-1]])
base[2]=ordered(np.array(rows),4704)[:,1:4]
checks["base_400_complete"]="FULL_EVAL_COMPLETE" in text
source=np.loadtxt(stage/"stage1_source_corner_v1.csv",delimiter=",",skiprows=1)
raw=np.array([[0,0],[-.01,-.015],[-.01,.015],[.01,-.015],[.01,.015]])
theta=np.deg2rad(-15);s=f["source"];rot=raw@np.array([[np.cos(theta),np.sin(theta)],[-np.sin(theta),np.cos(theta)]])
dirs=np.array(s["incident_direction_design"])+rot[:,0,None]/300*np.array(s["slit_main_direction_ai"])+rot[:,1,None]/300*np.array(s["slit_cross_direction_ci"])
dirs/=np.linalg.norm(dirs,axis=1)[:,None]
checks["480_corner_source"]=source.shape==(480,7) and np.array_equal(source[:,0],np.arange(480))
checks["corner_source_position"]=np.max(abs(source[:,1:4]-np.tile(s["pupil_positions_design_mm"],(5,1))))<1e-12
checks["corner_rotation_once"]=np.max(abs(source[:,4:7]-np.repeat(dirs,96,axis=0)))<1e-13
g,text=readlog("stage1_corner_cases_v1_stdout.log","CORNER_RAY",1)
checks["corners_complete"]="ALL_CORNER_CASES_COMPLETE" in text
corner=[]
for i in range(8):
 a=ordered(g[(i,)],480,1);end=a[:,9:12];prev=a[:,6:9];uv,valid=detector(end,prev)
 ref=stage/f"stage1_optiland_{L[i]:.9f}nm_{M[i]}_corners_v1.npz";z=np.load(ref,allow_pickle=False)
 err=np.linalg.norm(uv-np.column_stack([z["u_mm"],z["v_mm"]]),axis=1)
 checks[f"corner_{i}_all_valid"]=valid.all() and z["inside"].all() and (z["intensity"][-1]>0).all()
 checks[f"corner_{i}_source"]=np.max(np.linalg.norm(a[:,3:6]-source[:,1:4],axis=1))<1e-8 and np.max(abs(z["directions"][0]-source[:,4:7]))<1e-12
 checks[f"corner_{i}_order_lambda"]=np.all(a[:,0]==M[i]) and np.max(abs(a[:,2]-L[i]))<1e-8
 checks[f"corner_{i}_position_gate"]=err.max()<=.00135
 sources[ref.name]=hashlib.sha256(ref.read_bytes()).hexdigest()
 corner.append({"lambda_nm":L[i],"count":len(a),"valid":int(valid.sum()),"max_error_mm":float(err.max())})
results["corners"]=corner
g,text=readlog("stage1_convergence_v1_stdout.log","CONV_RAY",1)
checks["convergence_complete"]="ALL_CONVERGENCE_CASES_COMPLETE" in text
conv=[]
for i in range(8):
 a=ordered(g[(i,)],4704);uv,valid=detector(a[:,5:8],a[:,2:5])
 err=np.linalg.norm(a[:,5:8]-base[i],axis=1)
 checks[f"convergence_{i}_valid"]=valid.all() and np.max(abs(a[:,1]-L[i]))<1e-8
 checks[f"convergence_{i}_position_gate"]=err.max()<=.00027
 conv.append({"lambda_nm":L[i],"count":len(a),"valid":int(valid.sum()),"max_change_mm":float(err.max())})
results["convergence"]=conv
g,text=readlog("stage1_surface_stops_v1_stdout.log","STOP_RAY",2)
checks["32_stop_groups_complete"]=len(g)==32 and "ALL_STOP_CASES_COMPLETE" in text
science=np.loadtxt(stage/"stage1_source_science_v1.csv",delimiter=",",skiprows=1)
cam=f["camera"]["native_geometry"];vertex=np.array(cam["vertex_design_mm"]);ex=np.array(cam["ex"]);ey=np.array(cam["ey"]);axis=np.array(cam["axis"]);focal=cam["f_parent_mm"]
faces=[f["prism"]["entry"],f["prism"]["exit"]]
def crossings(a,b,face):
 c=np.array(face["center_design_mm"]);n=np.array(face["forward_normal_design"]);u=np.array(face["u_design"]);v=np.array(face["v_design"]);d=b-a;den=d@n
 t=np.divide((c-a)@n,den,out=np.full(len(a),np.inf),where=abs(den)>1e-14)
 hit=a+np.where(np.isfinite(t),t,0)[:,None]*d
 return (t>1e-8)&(t<1-1e-8)&(abs((hit-c)@u)<=25)&(abs((hit-c)@v)<=20)
surface=[]
for i in range(8):
 aa=[ordered(g[(i,j)],4704) for j in range(4)]
 hit=np.stack([a[:,4:7] for a in aa])
 frozen=np.logical_and.reduce([np.linalg.norm(a[:,4:7]-a[:,1:4],axis=1)<1e-8 for a in aa])
 positions=np.concatenate([science[None,:,1:4],hit,base[i][None,:,:]],axis=0)
 displacement=np.diff(positions,axis=0);length=np.linalg.norm(displacement,axis=2);directions=displacement/length[:,:,None]
 if i==2:ref=stage/"stage1_optiland_400nm_65_native_v1.npz"
 elif i in [4,7]:ref=stage/f"stage1_optiland_{L[i]:.12f}nm_{M[i]}_surface_native_v1.npz"
 else:ref=stage/f"stage1_optiland_{L[i]:.9f}nm_{M[i]}_native_v1.npz"
 z=np.load(ref,allow_pickle=False);pe=np.linalg.norm(positions[1:]-z["positions"][1:],axis=2);de=np.linalg.norm(directions-z["directions"][:-1],axis=2)
 local=hit[3]-vertex;x=local@ex;y=local@ey;zz=local@axis;radius=np.hypot(x-35,y)
 sag=zz+(x*x+y*y)/(4*focal)
 analytic=axis+x[:,None]/(2*focal)*ex+y[:,None]/(2*focal)*ey;analytic/=np.linalg.norm(analytic,axis=1)[:,None]
 inferred=directions[3]-directions[4];inferred/=np.linalg.norm(inferred,axis=1)[:,None]
 ne=np.minimum(np.linalg.norm(analytic-inferred,axis=1),np.linalg.norm(analytic+inferred,axis=1))
 # Independent finite-plane tests for incoming CCD obstruction and return prism encounters.
 start=hit[2];end=hit[3];d=end-start;den=d@N;tt=np.divide((C-start)@N,den,out=np.full(4704,np.inf),where=abs(den)>1e-14)
 q=start+np.where(np.isfinite(tt),tt,0)[:,None]*d-C
 blocked=(tt>1e-8)&(tt<1-1e-8)&(abs(q@U)<=half)&(abs(q@V)<=half)
 returns=[int(crossings(hit[3],base[i],face).sum()) for face in faces]
 checks[f"surface_{i}_all_native_stops"]=frozen.all() and min(length.ravel())>0
 checks[f"surface_{i}_aperture"]=np.all(radius<=34+1e-7)
 checks[f"surface_{i}_position_agreement"]=np.max(pe)<=.00135
 checks[f"surface_{i}_direction_agreement"]=np.max(de)<=1e-8
 checks[f"surface_{i}_no_obstruction"]=not blocked.any() and not any(returns)
 sources[ref.name]=hashlib.sha256(ref.read_bytes()).hexdigest()
 surface.append({"lambda_nm":L[i],"rays":4704,"frozen_all_four":int(frozen.sum()),"min_event_separation_mm":float(length.min()),"max_position_error_by_surface_mm":pe.max(axis=1).tolist(),"max_direction_error_by_segment":de.max(axis=1).tolist(),"mirror_rmax_mm":float(radius.max()),"max_sag_residual_mm":float(abs(sag).max()),"max_inferred_normal_error":float(ne.max()),"incoming_CCD_obstructions":int(blocked.sum()),"return_prism_hits":returns})
results["surfaces"]=surface
checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values())
report={"task_id":f["task_id"],"status":"PASS_REMAINING_STAGE1_NUMERIC_GATES" if ok else "FAIL_REMAINING_STAGE1_NUMERIC_GATES","checks":checks,"results":results,"source_sha256":sources,"scope":"Independent raw-log recomputation for fixed sampled source only. Does not itself approve external-aperture diagnostics, manifest completeness or saved-model reload. Stop-at-face diagnostic intersections and inferred directions/normals are labelled explicitly; no direct exported normal claim."}
out=p/"stage1_remaining_audit_v1.json"
if out.exists():raise FileExistsError(str(out))
out.write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps({"status":report["status"],"checks":len(checks),"failed":[k for k,v in checks.items() if not v],"corner_max_mm":max(x["max_error_mm"] for x in corner),"convergence_max_mm":max(x["max_change_mm"] for x in conv),"max_surface_position_mm":max(max(x["max_position_error_by_surface_mm"]) for x in surface),"max_inferred_normal_error":max(x["max_inferred_normal_error"] for x in surface),"obstructions":sum(x["incoming_CCD_obstructions"]+sum(x["return_prism_hits"]) for x in surface)},indent=2))
raise SystemExit(0 if ok else 1)
