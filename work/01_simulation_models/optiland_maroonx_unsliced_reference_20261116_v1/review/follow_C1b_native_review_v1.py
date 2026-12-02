"""Current-task native audit follower; no native solve, no messaging, no other task recovery."""
from pathlib import Path
import json,subprocess,sys,time,os
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2];O=T/'executor/c1b_full17';review=T/'review/C1b_native_stream_audit_v1.json';source=O/'results/C1b_case_index_v1.json';progress=O/'checkpoints/C1b_progress_v1.json';trace=T/'review/C1b_native_review_follower_log_v1.jsonl';iterations=0
with trace.open('a',encoding='utf-8') as f:f.write(json.dumps(dict(event='START',pid=os.getpid(),utc_unix=time.time(),task_id='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01'))+'\n')
while True:
 if not source.exists():time.sleep(5);continue
 idx=json.loads(source.read_text(encoding='utf-8'));r=json.loads(review.read_text(encoding='utf-8')) if review.exists() else dict(audited_targets=0,subset_passed=True,passed=False)
 if not r['subset_passed']:print('REVIEW_FAILED',flush=True);raise SystemExit(2)
 if r.get('complete') and r['passed']:print('FULL1445_NATIVE_REVIEW_PASSED',flush=True);break
 if len(idx['cases'])>r['audited_targets']:
  result=subprocess.run([sys.executable,'-B','-X','utf8',str(T/'review/audit_C1b_native_stream_v1.py'),'--limit','75'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8');iterations+=1
  with trace.open('a',encoding='utf-8') as f:f.write(json.dumps(dict(event='BATCH',utc_unix=time.time(),iteration=iterations,exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr),ensure_ascii=False)+'\n')
  if result.returncode:print(result.stderr,flush=True);raise SystemExit(result.returncode)
  r=json.loads(review.read_text(encoding='utf-8'));print(json.dumps(dict(audited=r['audited_targets'],new=r['new_native_audited'],reuse=r['validated_prior_reused'],subset_passed=r['subset_passed'],complete=r['complete'])),flush=True);continue
 state=json.loads(progress.read_text(encoding='utf-8'))['state'] if progress.exists() else ''
 if state in ['STOP_ERROR','STOPPED_REQUEST','STOP_NATIVE_FAILURE']:
  print('PRODUCER_STOPPED_'+state,flush=True);break
 time.sleep(5)
with trace.open('a',encoding='utf-8') as f:f.write(json.dumps(dict(event='END',utc_unix=time.time(),iterations=iterations))+'\n')
