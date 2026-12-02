"""Audit the common 4704-ray input and four actual COMSOL release-probe trajectories."""
from pathlib import Path
import numpy as np,json,hashlib,csv
p=Path(__file__).resolve().parent;task=p.parent
f=json.loads((task/"frozen_prescription.json").read_text(encoding="utf-8"));s=f["source"];checks={}
path=task/"stage1/stage1_source_science_v1.csv";a=np.loadtxt(path,delimiter=",",skiprows=1)
b=np.loadtxt(task/"stage1/stage1_source_science_v1.txt",comments="%")
expected_pos=np.tile(s["pupil_positions_design_mm"],(49,1));expected_dir=np.repeat(s["directions_design_per_slit"],96,axis=0)
expected_weight=np.repeat(s["slit_weights"],96)*np.tile(s["pupil_weights"],49)
checks["4704_rows"]=a.shape==(4704,8) and b.shape==(4704,6)
checks["stable_ray_id"]=np.array_equal(a[:,0],np.arange(4704))
checks["positions_match"]=np.allclose(a[:,1:4],expected_pos,rtol=0,atol=1e-13)
checks["directions_match"]=np.allclose(a[:,4:7],expected_dir,rtol=0,atol=1e-14)
checks["weights_match"]=np.allclose(a[:,7],expected_weight,rtol=0,atol=1e-16)
checks["unit_direction"]=np.max(abs(np.linalg.norm(a[:,4:7],axis=1)-1))<1e-13
checks["weight_sum_one"]=abs(a[:,7].sum()-1)<1e-13
checks["txt_matches_csv"]=np.allclose(b,a[:,1:7],rtol=0,atol=1e-15)
log=task/"stage1/stage1_file_release_probe_v2_stdout.log";txt=log.read_text(errors="replace");errors=[]
for line in txt.splitlines():
 if not line.startswith("RAY,"):continue
 r=next(csv.reader([line]));i=int(r[1]);v=np.array(list(map(float,r[2:])))
 start=v[:3];end=v[3:];expected_end=a[i,1:4]+50*a[i,4:7]
 errors.append({"ray_id":i,"start_error_mm":float(np.linalg.norm(start-a[i,1:4])),"end_error_mm":float(np.linalg.norm(end-expected_end))})
checks["four_actual_native_release_probes"]=len(errors)==4 and max(max(x["start_error_mm"],x["end_error_mm"]) for x in errors)<1e-8
checks["native_completion_marker"]="FILE_RELEASE_COMPLETE" in txt
checks={k:bool(v) for k,v in checks.items()}
r={"task_id":f["task_id"],"status":"PASS_COMMON_INPUT_AND_NATIVE_RELEASE_PROBES" if all(checks.values()) else "FAIL_COMMON_INPUT_OR_RELEASE_PROBES","checks":checks,"native_probe_errors":errors,
"source_csv_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"native_probe_log_sha256":hashlib.sha256(log.read_bytes()).hexdigest(),
"scope":"All4704 input records checked against frozen source. Only4 actual native free-flight start/end records exported by the probe, not all4704 native tracks or full optics."}
out=p/"stage1_source_audit_v1.json"
if out.exists():raise FileExistsError(str(out))
out.write_text(json.dumps(r,indent=2),encoding="utf-8")
print(json.dumps({"status":r["status"],"checks":len(checks),"failed":[k for k,v in checks.items() if not v],"native_probe_errors":errors},indent=2))
raise SystemExit(0 if all(checks.values()) else 1)
