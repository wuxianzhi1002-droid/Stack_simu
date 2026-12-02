"""Run the independent native reader after the executor's stage2 batch has stopped."""
from pathlib import Path
import subprocess,json,hashlib,time,sys
p=Path(__file__).resolve().parent;bindir=Path(r"D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64")
rel=(p/"stage2_model_to_review.txt").read_text(encoding="utf-8").strip();model=(p/rel).resolve()
if model.parent!=(p.parent/"stage2").resolve() or model.suffix!=".mph":raise ValueError("input outside stage2")
state=json.loads((p.parent/'stage2/stage2_postprocess_status_v1.json').read_text())
if state.get('status')!='ready_for_independent_review':raise RuntimeError('Wait for stage2 native runner and finalization to stop')
before=hashlib.sha256(model.read_bytes()).hexdigest();records=[]
for name,cmd in [("compile",[str(bindir/"comsolcompile.exe"),"ReviewStage2V2.java"]),("read",[str(bindir/"comsolbatch.exe"),"-np","4","-inputfile","ReviewStage2V2.class","-batchlog","review_stage2_v2_native.log","-batchlogout","-nosave"])]:
 out=p/("review_stage2_v2_"+name+"_stdout.log");err=p/("review_stage2_v2_"+name+"_stderr.log")
 if out.exists() or err.exists():raise FileExistsError("Version the audit instead of overwriting logs")
 start=time.time()
 with out.open("wb") as fo,err.open("wb") as fe:r=subprocess.run(cmd,cwd=p,stdout=fo,stderr=fe,timeout=180)
 records.append({"step":name,"argv":cmd,"exit_code":r.returncode,"elapsed_s":time.time()-start});print(json.dumps(records[-1]),flush=True)
 if r.returncode:break
 if name=="compile" and not (p/"ReviewStage2V2.class").is_file():raise RuntimeError("Compiler returned0 but no class generated; inspect compile log")
log=p/"review_stage2_v2_read_stdout.log"
ok=len(records)==2 and all(x["exit_code"]==0 for x in records) and log.exists() and "REVIEW_STAGE2_NATIVE_PASS" in log.read_text(errors="replace") and hashlib.sha256(model.read_bytes()).hexdigest()==before
report={"status":"PASS_INDEPENDENT_STAGE2_NATIVE_RELOAD" if ok else "FAIL_INDEPENDENT_STAGE2_NATIVE_RELOAD","model":str(model),"model_sha256":before,"model_unchanged":hashlib.sha256(model.read_bytes()).hexdigest()==before,"steps":records,"scope":"Native model configuration and5184 endpoint export; full endpoint/calibration acceptance is checked independently in Python."}
(p/"review_stage2_v2_native_result.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
sys.exit(0 if ok else 1)
