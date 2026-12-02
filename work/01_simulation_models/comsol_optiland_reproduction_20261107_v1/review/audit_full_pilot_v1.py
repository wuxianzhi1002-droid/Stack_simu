"""Independent raw-log audit of the eight full-instrument pilot cases."""
from pathlib import Path
import json,csv,hashlib
import numpy as np
p=Path(__file__).resolve().parent;task=p.parent;stage=task/"stage1"
f=json.loads((task/"frozen_prescription.json").read_text(encoding="utf-8"))
D=f["detector"]["geometry"];center=np.asarray(D["center_design_mm"]);normal=np.asarray(D["normal_design"])
main=np.asarray(D["main_axis_design"]);cross=np.asarray(D["cross_axis_design"]);half=D["active_side_mm"]/2
source=np.loadtxt(stage/"stage1_source_science_v1.csv",delimiter=",",skiprows=1)
cases={};logs=[]
path=stage/"stage1_full_eval_v1_stdout.log";logs.append(path)
rows=[]
for line in path.read_text(errors="replace").splitlines():
 if line.startswith("RAY,"):
  r=line.split(",");i=int(r[1]);lam=float(r[2]);points=np.array(list(map(float,r[3:]))).reshape(-1,3)
  rows.append([i,lam,*points[0],*points[-2],*points[-1]])
cases[(65,400.)]=np.array(rows)
path=stage/"stage1_full_cases_v1_stdout.log";logs.append(path);groups={}
for line in path.read_text(errors="replace").splitlines():
 if line.startswith("CASE_RAY,"):
  r=line.split(",");m=int(r[2]);i=int(r[3]);lam=float(r[4]);coords=list(map(float,r[5:]))
  groups.setdefault((m,lam),[]).append([i,lam,*coords])
for key,rows in groups.items():cases[key]=np.array(rows)
results=[]
for (m,lam),a in sorted(cases.items(),key=lambda x:x[0][1]):
 a=a[np.argsort(a[:,0])];init=a[:,2:5];prev=a[:,5:8];end=a[:,8:11]
 delta=end-center;uv=np.column_stack([delta@main,delta@cross])
 checks={"4704_unique_ray_ids":a.shape==(4704,11) and np.array_equal(a[:,0],np.arange(4704)),
         "finite_released_endpoints":np.isfinite(a).all(),
         "initial_source_match":np.max(np.linalg.norm(init-source[:,1:4],axis=1))<1e-8,
         "CCD_plane":np.max(np.abs(delta@normal))<1e-7,
         "CCD_active_square":np.all(np.abs(uv)<=half),
         "frozen_last_samples":np.max(np.linalg.norm(prev-end,axis=1))<1e-8}
 ref=stage/("stage1_optiland_400nm_65_native_v1.npz" if abs(lam-400)<1e-9 else f"stage1_optiland_{lam:.9f}nm_{m}_native_v1.npz")
 result={"order":m,"lambda_nm":lam,"native_rows":len(a),"checks":{k:bool(v) for k,v in checks.items()},"max_CCD_plane_residual_mm":float(np.max(np.abs(delta@normal))),
         "reference":ref.name,"reference_present":ref.exists()}
 if ref.exists():
  z=np.load(ref,allow_pickle=False);refstart=z["positions"][0];refend=z["positions"][-1]
  result["reference_sha256"]=hashlib.sha256(ref.read_bytes()).hexdigest()
  source_error=float(np.max(np.linalg.norm(init-refstart,axis=1)));err=np.linalg.norm(end-refend,axis=1)
  result.update(reference_initial_max_error_mm=source_error,max_position_error_mm=float(err.max()),rms_position_error_mm=float(np.sqrt(np.mean(err**2))),worst_ray_id=int(err.argmax()))
  result["checks"]["reference_initial_source_match"]=source_error<1e-8
  result["checks"]["reference_all_valid"]=bool(np.all(z["inside"]) and np.all(z["intensity"][-1]>0))
  result["checks"]["max_position_le_0p1px"]=bool(err.max()<=.00135)
 results.append(result)
allref=all(x["reference_present"] for x in results)
passed=len(results)==8 and allref and all(all(x["checks"].values()) for x in results)
report={"task_id":f["task_id"],"status":"PASS_PRELIMINARY_FULL_PILOT_ENDPOINTS" if passed else "PARTIAL_OR_FAILED_FULL_PILOT_ENDPOINTS",
"scope":"Independent raw native-log and same-input reference endpoint checks only; does not cover corner-source diagnostics, native event IDs or geometry/solver convergence; not stage1 acceptance.",
"cases":results,"raw_logs":[{"path":x.name,"sha256":hashlib.sha256(x.read_bytes()).hexdigest()} for x in logs]}
out=p/"stage1_full_pilot_audit_v1.json"
if out.exists():raise FileExistsError(str(out))
out.write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps({"status":report["status"],"cases":[{"order":x["order"],"lambda_nm":x["lambda_nm"],"rows":x["native_rows"],"max_position_error_mm":x.get("max_position_error_mm"),"ref_present":x["reference_present"],"failed_checks":[k for k,v in x["checks"].items() if not v]} for x in results]},indent=2))
