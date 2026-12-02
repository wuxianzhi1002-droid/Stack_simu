"""Independent Snell-law audit of native prism control trajectories."""
from pathlib import Path
import json,hashlib,math,csv
import numpy as np
p=Path(__file__).resolve().parent;task=p.parent
f=json.loads((task/"frozen_prescription.json").read_text(encoding="utf-8"))
log=task/"stage1/stage1_prism_control_v2_stdout.log";text=log.read_text(errors="replace")
groups={}
for line in text.splitlines():
 if line.startswith("TRACE,"):
  r=next(csv.reader([line]));case=int(r[1]);lam=float(r[2])
  groups.setdefault((case,lam),[]).append(list(map(float,r[4:7])))
def unit(x):return x/np.linalg.norm(x)
def snell(s,n,ratio):
 t=ratio*(s-n*np.dot(s,n));return t+n*math.sqrt(1-np.dot(t,t))
c1=np.asarray(f["prism"]["entry"]["center_design_mm"]);c2=np.asarray(f["prism"]["exit"]["center_design_mm"])
h1=np.asarray(f["prism"]["entry"]["forward_normal_design"]);h2=np.asarray(f["prism"]["exit"]["forward_normal_design"])
mat=f["caf2"]["material"];rows=[]
for (case,lam),points in sorted(groups.items()):
 a=np.asarray(points);d1=(a-c1)@h1;d2=(a-c2)@h2
 regions=[d1<-.5,(d1>.5)&(d2<-.5),d2>.5]
 actual=[]
 for keep in regions:
  q=a[keep]
  if len(q)<2:raise ValueError("insufficient straight-segment samples")
  actual.append(unit(q[-1]-q[0]))
 w=(lam/1000)**2
 index=1.0 if case==3 else math.sqrt(1+sum(A*w/(w-B) for A,B in zip(mat["A"],mat["B_um2"])))
 expected0=unit(np.asarray(f["prism"]["entry"]["center_design_mm"]))
 expected1=snell(expected0,h1,1/index);expected2=snell(expected1,h2,index)
 errors=[float(np.linalg.norm(x-y)) for x,y in zip(actual,[expected0,expected1,expected2])]
 rows.append({"case":case,"lambda_nm":lam,"material_n":index,"actual_segment_directions":[x.tolist() for x in actual],"direction_errors":errors,"max_direction_error":max(errors),"pass":max(errors)<1e-9})
ok=len(rows)==4 and all(x["pass"] for x in rows) and "PRISM_CONTROL_COMPLETE" in text
report={"task_id":f["task_id"],"status":"PASS_PRELIMINARY_SNELL_CONTROLS" if ok else "FAIL_PRELIMINARY_SNELL_CONTROLS",
"cases":rows,"log_sha256":hashlib.sha256(log.read_bytes()).hexdigest(),"code_sha256":hashlib.sha256((task/"stage1/Stage1PrismControlV2.java").read_bytes()).hexdigest(),
"scope":"Three-wavelength and n=1 single-prism chief-ray controls only; no full instrument or power-model acceptance."}
out=p/"stage1_prelim_prism_audit_v1.json"
if out.exists():raise FileExistsError(str(out))
out.write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps({"status":report["status"],"cases":len(rows),"max_direction_error":max(x["max_direction_error"] for x in rows),"output":str(out)}))
raise SystemExit(0 if ok else 1)
