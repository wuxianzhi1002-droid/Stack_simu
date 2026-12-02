"""Compile and run independent COMSOL stage-0 saved-model inspection."""
from pathlib import Path
import subprocess, json, hashlib, time, sys
p=Path(__file__).resolve().parent
bindir=Path(r"D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64")
records=[]
for name,cmd in [
 ("compile",[str(bindir/"comsolcompile.exe"),"ReviewStage0V1.java"]),
 ("read",[str(bindir/"comsolbatch.exe"),"-np","4","-inputfile","ReviewStage0V1.class","-batchlog","review_stage0_native.log","-batchlogout","-nosave"])
]:
 out=p/("review_stage0_"+name+"_stdout.log");err=p/("review_stage0_"+name+"_stderr.log")
 if out.exists() or err.exists(): raise FileExistsError("Keep prior audit logs; version the runner before another execution.")
 start=time.time()
 with out.open("wb") as fo,err.open("wb") as fe:
  done=subprocess.run(cmd,cwd=p,stdout=fo,stderr=fe,timeout=180)
 record={"step":name,"argv":cmd,"exit_code":done.returncode,"elapsed_s":time.time()-start}
 records.append(record)
 print(json.dumps(record),flush=True)
 if done.returncode: break
log=p/"review_stage0_read_stdout.log"
success=all(x["exit_code"]==0 for x in records) and len(records)==2 and log.exists() and "REVIEW_STAGE0_PASS," in log.read_text(errors="replace")
report={"task_id":"TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01","status":"PASS_INDEPENDENT_MINIMAL_MODEL_RELOAD" if success else "FAIL_INDEPENDENT_MINIMAL_MODEL_RELOAD","steps":records,
 "input_mph_sha256":hashlib.sha256((p.parent/"stage0_minimal_solved.mph").read_bytes()).hexdigest(),
 "scope":"Independent reader of new minimum model; no new solve, no overwrite of input mph, no full optics pass."}
(p/"review_stage0_native_result.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
sys.exit(0 if success else 1)
