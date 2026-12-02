"""Analytic audit of preliminary native grating chief-ray controls, not full stage acceptance."""
from pathlib import Path
import hashlib,json,csv,math
import numpy as np
p=Path(__file__).resolve().parent;task=p.parent
f=json.loads((task/"frozen_prescription.json").read_text(encoding="utf-8"))
log=task/"stage1/stage1_grating_control_v2_stdout.log"
s=np.asarray(f["source"]["incident_direction_design"],float)
n=np.asarray(f["grating"]["normal_design"],float);n/=np.linalg.norm(n)
g=np.asarray(f["grating"]["physical_period_direction_design"],float);g/=np.linalg.norm(g)
d=f["grating"]["period_um"];rows=[]
for line in log.read_text(errors="replace").splitlines():
 if not line.startswith("CHIEF,"):continue
 v=next(csv.reader([line]));m=int(v[1]);lam=float(v[2]);a=np.array(list(map(float,v[3:6])));b=np.array(list(map(float,v[6:9])))
 actual=(b-a)/np.linalg.norm(b-a)
 tangent=s-n*np.dot(s,n)+(m*lam/1000/d)*g
 normal=-math.copysign(math.sqrt(1-np.dot(tangent,tangent)),np.dot(s,n))
 expected=tangent+normal*n
 err=float(np.linalg.norm(actual-expected))
 rows.append({"order":m,"lambda_nm":lam,"actual_outgoing_direction":actual.tolist(),"expected_direction":expected.tolist(),"direction_vector_error":err,"pass":err<1e-10})
ok=len(rows)==4 and all(x["pass"] for x in rows) and "GRATING_CONTROL_COMPLETE" in log.read_text(errors="replace")
r={"task_id":"TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01","status":"PASS_PRELIMINARY_GRATING_DIRECTION_CONTROLS" if ok else "FAIL_PRELIMINARY_GRATING_DIRECTION_CONTROLS","cases":rows,
"log_sha256":hashlib.sha256(log.read_bytes()).hexdigest(),"code_sha256":hashlib.sha256((task/"stage1/Stage1GratingControlV2.java").read_bytes()).hexdigest(),
"scope":"Analytic audit of m=0/44/65/127 chief rays only. Not a full 4704-ray source, prism, OAP, real CCD or stage-1 acceptance."}
out=p/"stage1_prelim_grating_audit_v1.json"
if out.exists():raise FileExistsError(str(out))
out.write_text(json.dumps(r,indent=2),encoding="utf-8")
print(json.dumps(r,indent=2))
raise SystemExit(0 if ok else 1)
