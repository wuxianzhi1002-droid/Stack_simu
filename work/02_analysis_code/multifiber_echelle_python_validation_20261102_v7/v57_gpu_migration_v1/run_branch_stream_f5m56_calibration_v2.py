from __future__ import annotations
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path.cwd(); OUT=Path(os.environ["V57_CAL_OUT_ROOT"]).resolve(); INPUT=Path(os.environ["V57_CAL_INPUT_ROOT"]).resolve()
PYTHON=os.environ.get("V57_PYTHON","/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/venv/bin/python")
PRODUCER=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fullcore_response_producer_v1.py"
CONSUMER=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_fixed_extraction_v1.py"
OP=INPUT/"operator_manifest_v1.json"; BASE=OUT.parent; EXISTING=BASE/"gpu_full37_p201"
CONTEXTS=[(1,391.5,"handoff_left_calibration",681,"context_f5_m56_391p5.json","E34329DF9F67F5F0A108F45FC8E806D0349E5C86C8C59B930E3CBE60974BAA09"),(2,391.75,"handoff_right_calibration",681,"context_f5_m56_391p75.json","B43F6F2398B0FA37D100CA91EF1C2DE2630E6951B8E15DC0A2F5B26546CE80DA"),(4,406.25,"handoff_left_calibration",686,"context_f5_m56_406p25.json","AB8CAF2CB7E2423ED4DE916F43BF4E789C805200560527402130749B194A0A6E"),(5,406.5,"handoff_right_calibration",686,"context_f5_m56_406p5.json","")]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def write_json(path,obj):
 path=Path(path);tmp=path.with_suffix(path.suffix+".tmp");tmp.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+"\n",encoding="utf-8");os.replace(tmp,path)
def verify_400():
 rp=EXISTING/"response.json";cp=EXISTING/"checkpoint.json";pp=EXISTING/"profile.npz"
 r=json.loads(rp.read_text(encoding="utf-8"));c=json.loads(cp.read_text(encoding="utf-8"))
 assert sha(rp)=="890D245F09FCE277B86493C009C2C3166E0A1B9D1CC819103A0BD0FC1C2AE419"
 assert sha(cp)=="C11F17C3B18C2009D163A9DF6673CE7DF7A631E4D88B2F86D4BA09E792888B5F"
 assert sha(pp)=="79C93B79E8672FE0F07B4B08BBB50AAC339057412A7A0CEFCD32AC178908FE8F"
 assert c["status"]=="COMPLETE_COMPACT_RESPONSE" and c["completed_nodes"]==list(range(1,38)) and c["response_sha256"]==sha(rp) and c["profile_npz_sha256"]==sha(pp)
 assert r["node_count"]==37 and sorted(int(x["node"]) for x in r["node_hashes"])==list(range(1,38))
 assert r["operator_manifest_sha256"]=="4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4"
 assert r["operator_context_sha256"]==sha(INPUT/"context_f5_m56_400nm.json")
 return {"row":3,"wavelength_nm":400.0,"status":"REUSED_HASH_VERIFIED","response_sha256":sha(rp),"checkpoint_sha256":sha(cp),"profile_sha256":sha(pp),"node_count":37,"W90_um":r["W90_i_um"],"fwhm_nm":r.get("profile_fwhm",{}).get("fwhm_nm")}
if len(sys.argv)!=1: raise SystemExit("no positional args accepted")
assert PRODUCER.is_file() and CONSUMER.is_file() and OP.is_file() and INPUT.is_dir()
producer_sha=sha(PRODUCER);consumer_sha=sha(CONSUMER);op_sha=sha(OP);schedule_sha=os.environ["V57_SCHEDULE_SHA256"].upper()
assert producer_sha=="1239DF8B909BD8A5C48B70F022D48654EAA1FB7A3E83E4D7A6C3F37B7509F336"
assert op_sha=="4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4"
assert schedule_sha=="C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238"
reused=verify_400();manifest_path=OUT/"calibration_manifest.json"
if not OUT.exists(): OUT.mkdir(parents=True)
elif not manifest_path.exists(): raise SystemExit("OUTPUT_ROOT_EXISTS_WITHOUT_OWN_MANIFEST; refusing reuse")
if manifest_path.exists():
 manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
 assert manifest["runner_sha256"]==sha(__file__) and manifest["operator_sha256"]==op_sha and manifest["schedule_sha256"]==schedule_sha
else:
 manifest={"status":"RUNNING_F5_M56_CALIBRATION_ROWS","created_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"runner_sha256":sha(__file__),"producer_sha256":producer_sha,"consumer_sha256":consumer_sha,"operator_sha256":op_sha,"schedule_sha256":schedule_sha,"grid":{"NR":64,"NPHI":128,"patch":201,"GL":3,"backend":"gpu","nodes":37},"row_records":[reused],"branch_frozen_W_um":None,"note":"Four missing calibration responses run sequentially; W_branch=max W90 across five calibration responses; holdouts excluded."}
 write_json(manifest_path,manifest)
for ordinal,wavelength,role,handoff,ctx_name,expected_ctx_sha in CONTEXTS:
 ctx=INPUT/ctx_name
 if not ctx.is_file(): raise SystemExit("missing_context "+str(ctx))
 ctx_sha=sha(ctx)
 if expected_ctx_sha and ctx_sha!=expected_ctx_sha: raise SystemExit("context_hash_mismatch "+ctx_name)
 context=json.loads(ctx.read_text(encoding="utf-8"))
 assert (context["fiber"],context["order"],float(context["wavelength_nm"]))==(5,56,wavelength)
 assert context["role"]==role and context["handoff_id"]==handoff and context["operator_manifest_sha256"]==op_sha
 row_id=f"row{ordinal:04d}_{str(wavelength).replace('.','p')}";row_out=OUT/row_id
 old=next((x for x in manifest["row_records"] if x.get("row")==ordinal),None)
 if old and old.get("status")=="COMPLETE_HASH_VERIFIED":
  assert old["response_sha256"]==sha(row_out/"response.json");continue
 log=OUT/(row_id+".log");env=os.environ.copy()
 env.update({"V57_STREAM_OUT_DIR":str(row_out),"V57_OPERATOR_CONTEXT_JSON":str(ctx),"V57_RESPONSE_ROLE":role,"V57_KEEP_RESPONSE_MAP":"0"})
 cmd=[PYTHON,str(PRODUCER),"64","128","201","3","gpu","all",str(wavelength),"56","5"];started=time.time()
 with log.open("a",encoding="utf-8") as fh:
  fh.write(json.dumps({"event":"ROW_START","row":ordinal,"wavelength_nm":wavelength,"role":role,"context_sha256":ctx_sha,"command":cmd,"utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())})+"\n");fh.flush()
  proc=subprocess.run(cmd,cwd=ROOT,env=env,stdout=fh,stderr=subprocess.STDOUT,text=True)
 if proc.returncode!=0: raise SystemExit(f"ROW_FAILED row={ordinal} returncode={proc.returncode}; preserve artifacts/log and resume after diagnosis")
 rp=row_out/"response.json";pp=row_out/"profile.npz";cp=row_out/"checkpoint.json"
 r=json.loads(rp.read_text(encoding="utf-8"));c=json.loads(cp.read_text(encoding="utf-8"))
 assert c["status"]=="COMPLETE_COMPACT_RESPONSE" and c["completed_nodes"]==list(range(1,38)) and c["response_sha256"]==sha(rp) and c["profile_npz_sha256"]==sha(pp)
 assert r["node_count"]==37 and sorted(int(x["node"]) for x in r["node_hashes"])==list(range(1,38)) and r["operator_context_sha256"]==ctx_sha and r["operator_manifest_sha256"]==op_sha
 record={"row":ordinal,"wavelength_nm":wavelength,"role":role,"handoff_id":handoff,"status":"COMPLETE_HASH_VERIFIED","context_sha256":ctx_sha,"response_sha256":sha(rp),"profile_sha256":sha(pp),"checkpoint_sha256":sha(cp),"node_hash_set_sha256":r["node_hash_set_sha256"],"W90_um":r["W90_i_um"],"EE90":r.get("EE90_at_W90"),"fwhm_nm":r.get("profile_fwhm",{}).get("fwhm_nm"),"elapsed_s":round(time.time()-started,2),"log":str(log)}
 manifest["row_records"]=[x for x in manifest["row_records"] if x.get("row")!=ordinal]+[record];manifest["row_records"].sort(key=lambda x:x.get("row",0));write_json(manifest_path,manifest)
 print(json.dumps({"event":"ROW_VERIFIED","record":record,"manifest_sha256":sha(manifest_path)},ensure_ascii=False),flush=True)
rows=[x for x in manifest["row_records"] if x.get("status") in ("REUSED_HASH_VERIFIED","COMPLETE_HASH_VERIFIED")]
if len(rows)!=5: raise SystemExit(f"expected 5 verified calibration rows; got {len(rows)}")
manifest["branch_frozen_W_um"]=max(float(x["W90_um"]) for x in rows);manifest["status"]="CALIBRATION_5_OF_5_VERIFIED_W_FROZEN_HOLDOUT_PENDING";manifest["frozen_W_rule"]="max_i(W90_i) over five branch calibration responses; holdout excluded"
write_json(manifest_path,manifest)
print(json.dumps({"event":"CALIBRATION_COMPLETE_W_FROZEN","W_branch_um":manifest["branch_frozen_W_um"],"rows":rows,"manifest_sha256":sha(manifest_path)},ensure_ascii=False),flush=True)

