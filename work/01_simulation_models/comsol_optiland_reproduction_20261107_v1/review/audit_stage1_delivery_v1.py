"""Bind stage1 delivery files, independent native reload, and external-aperture control."""
from pathlib import Path
import json,hashlib
import numpy as np
p=Path(__file__).resolve().parent;task=p.parent;root=p.parents[3];stage=task/"stage1"
def load(x):return json.loads(x.read_text(encoding="utf-8"))
def sha(x):
 h=hashlib.sha256()
 with x.open("rb") as f:
  for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
 return h.hexdigest()
m=load(stage/"stage1_manifest.json");f=load(task/"frozen_prescription.json");checks={};bad=[]
for name,r in m["inventory"].items():
 q=(stage/name).resolve()
 if q.parent!=stage.resolve():raise ValueError("out-of-scope inventory")
 ok=q.is_file() and q.stat().st_size==r["bytes"] and sha(q)==r["sha256"]
 checks["inventory:"+name]=ok
 if not ok:bad.append(name)
for name,r in m["frozen_inputs"].items():
 checks["frozen:"+name]=sha(root/r["path"])==r["expected_sha256"]==r["actual_sha256"]
checks["frozen_prescription"]=sha(task/"frozen_prescription.json")==m["parent_frozen_prescription_sha256"]
checks["frozen_manifest"]=sha(task/"frozen_inputs_manifest.json")==m["parent_frozen_manifest_sha256"]
checks["old_anchor_reference"]=sha(root/m["anchor_044"]["path"])==m["anchor_044"]["sha256"]
native=load(p/"review_stage1_v2_native_result.json")
checks["independent_native_reload"]=native["status"]=="PASS_INDEPENDENT_STAGE1_NATIVE_RELOAD" and native["model_unchanged"]
checks["independent_native_model_identity"]=native["model_sha256"]==m["inventory"]["stage1_full_400nm_solved_v3.mph"]["sha256"]
text=(p/"review_stage1_v2_read_stdout.log").read_text(errors="replace");rows=[]
for line in text.splitlines():
 if line.startswith("REVIEW_STAGE1_RAY,"):rows.append(list(map(float,line.split(",")[1:])))
a=np.array(rows);a=a[np.argsort(a[:,0])]
checks["native_4704_ids"]=a.shape==(4704,11) and np.array_equal(a[:,0],np.arange(4704))
checks["native_actual_wavelength"]=np.max(abs(a[:,1]-400))<1e-8
D=f["detector"]["geometry"];C=np.array(D["center_design_mm"]);N=np.array(D["normal_design"]);U=np.array(D["main_axis_design"]);V=np.array(D["cross_axis_design"])
end=a[:,8:11];d=end-C;uv=np.column_stack([d@U,d@V])
z=np.load(stage/"stage1_optiland_400nm_65_native_v1.npz",allow_pickle=False);err=np.linalg.norm(uv-np.column_stack([z["u_mm"],z["v_mm"]]),axis=1)
checks["native_final_plane"]=np.max(abs(d@N))<1e-7
checks["native_final_bounds"]=np.all(abs(uv)<=D["active_side_mm"]/2)
checks["native_frozen_endpoint"]=np.max(np.linalg.norm(end-a[:,5:8],axis=1))<1e-8
checks["native_reference_endpoint"]=err.max()<=.00135
cam=f["camera"]["native_geometry"];axis=np.array(cam["axis"]);center=np.array(cam["vertex_design_mm"])+35*np.array(cam["ex"])-500*axis
path=stage/"stage1_aperture_reopen_audit_v1_stdout.log";text=path.read_text(errors="replace");outside=[]
for line in text.splitlines():
 if not line.startswith("APERTURE_RAY,"):continue
 r=np.array(list(map(float,line.split(",")[1:])));i=int(r[0]);q=r[1:4];prev=r[4:7];last=r[7:10]
 if not np.isfinite(q).all():raise ValueError("unreleased slot incorrectly included")
 rad=np.linalg.norm((q-center)-np.dot(q-center,axis)*axis)
 if not np.isfinite(last).all():state="released_then_nonfinite"
 else:
  d=last-prev;d/=np.linalg.norm(d);dot=float(d@axis)
  state="reflected" if dot<-.5 else "forward_missed_support" if dot>.5 else "other"
 outside.append({"ray_id":i,"radius_mm":float(rad),"classification":state})
counts={k:sum(x["classification"]==k for x in outside) for k in ["reflected","released_then_nonfinite","forward_missed_support","other"]}
checks["aperture_37_released"]=len(outside)==37 and sorted(x["ray_id"] for x in outside)==list(range(37))
checks["aperture_completion_marker"]="APERTURE_REOPEN_COMPLETE" in text
checks["aperture_classification"]=counts=={"reflected":19,"released_then_nonfinite":6,"forward_missed_support":12,"other":0}
checks["aperture_inside_reflected"]=all(x["classification"]=="reflected" for x in outside if x["radius_mm"]<34)
checks["aperture_outside_not_reflected"]=all(x["classification"]!="reflected" for x in outside if x["radius_mm"]>34)
checks={k:bool(v) for k,v in checks.items()}
report={"task_id":f["task_id"],"status":"PASS_STAGE1_DELIVERY_BINDING" if all(checks.values()) else "FAIL_STAGE1_DELIVERY_BINDING","checks":checks,"manifest_sha256":sha(stage/"stage1_manifest.json"),"inventory_files":len(m["inventory"]),"inventory_bytes":sum(x["bytes"] for x in m["inventory"].values()),"independent_native_model_sha256":native["model_sha256"],"independent_native_endpoint_max_error_mm":float(err.max()),"aperture_counts":counts,"aperture_raw_log_sha256":sha(path),"aperture_classification":outside,
"scope":"File identity, fixed-source native read and isolated aperture control. No CCD existed in the isolated external-aperture test; no claim on downstream detector hits of its12 forward rays. Six nonfinite finals are consistent with configured Disappear but not directly event-classified."}
out=p/"stage1_delivery_audit_v1.json"
if out.exists():raise FileExistsError(str(out))
out.write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps({"status":report["status"],"checks":len(checks),"failed":[k for k,v in checks.items() if not v],"inventory_files":report["inventory_files"],"inventory_bytes":report["inventory_bytes"],"independent_native_endpoint_max_mm":float(err.max()),"aperture_counts":counts},indent=2))
raise SystemExit(0 if all(checks.values()) else 1)
