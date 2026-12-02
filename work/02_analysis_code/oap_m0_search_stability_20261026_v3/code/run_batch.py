import argparse,datetime,hashlib,json,subprocess,sys,time,traceback
from pathlib import Path
from source_bridge import availability
def save(path,obj):
 path=Path(path); tmp=path.with_suffix(path.suffix+'.tmp'); tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8'); tmp.replace(path)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,required=True); ap.add_argument('--run-dir',type=Path,required=True); ap.add_argument('--soft-budget',type=float,default=3300); ap.add_argument('--hard-limit',type=float,default=3500); ap.add_argument('--launch-reserve',type=float,default=300); a=ap.parse_args()
 root=a.root.resolve(); run=a.run_dir.resolve(); cases=json.loads((root/'case_plan.json').read_text(encoding='utf-8'))
 if (run/'batch_progress.json').exists() or (run/'batch_manifest.json').exists(): raise FileExistsError('batch receipt already exists; refusing repeat/overwrite')
 run.mkdir(parents=True,exist_ok=True); started=time.monotonic(); wall=datetime.datetime.now(datetime.timezone.utc).isoformat()
 pkg=json.loads((root/'package_manifest.json').read_text(encoding='utf-8'))
 progress={'task':'TASK_M0_SEARCH_REPAIR_20261026_01','status':'running','started_utc':wall,'soft_budget_seconds':a.soft_budget,'hard_limit_seconds':a.hard_limit,'case_limit':8,'completed_cases':[],'failed_cases':[],'next_case_index':0,'current_case':None,'continuation':'none'}
 save(run/'batch_manifest.json',{'task':progress['task'],'started_utc':wall,'python':sys.version,'executable':sys.executable,'runtime':availability(),'remote_identity':(root/'remote_identity.txt').read_text(encoding='utf-8'),'package_manifest_sha256':sha(root/'package_manifest.json'),'case_plan':cases,'package_files_sha256':pkg['files'],'soft_budget_seconds':a.soft_budget,'hard_limit_seconds':a.hard_limit,'case_limit':8,'truth_access':'none'})
 save(run/'batch_progress.json',progress)
 for index,case in enumerate(cases):
  elapsed=time.monotonic()-started
  if elapsed+a.launch_reserve>a.soft_budget:
   progress.update(status='paused_soft_budget',next_case_index=index,current_case=None,continuation='next_case_not_started'); save(run/'batch_progress.json',progress); break
  case_dir=run/'cases'/case['case_id']; case_dir.mkdir(parents=True,exist_ok=False)
  rec={**case,'status':'running','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'output':str(case_dir/'result')}
  progress.update(current_case=rec,next_case_index=index,elapsed_seconds=elapsed); save(run/'batch_progress.json',progress)
  cmd=[sys.executable,'-u',str(root/'code/run_inverse_strategy.py'),'--root',str(root),'--output',str(case_dir/'result'),'--case-id',case['case_id'],'--stage',case['stage'],'--variant',case['variant'],'--observations',case['observations'],'--seed',str(case['seed'])]
  rec['command']=cmd; rec['observation_sha256_expected']=pkg['observations_sha256'][case['observations']]; save(case_dir/'case_record.json',rec)
  with (case_dir/'stdout_stderr.log').open('w',encoding='utf-8') as log:
   proc=subprocess.Popen(cmd,cwd=root,stdout=log,stderr=subprocess.STDOUT)
   try: rc=proc.wait(timeout=max(0.0,a.hard_limit-30-(time.monotonic()-started)))
   except subprocess.TimeoutExpired:
    proc.terminate()
    try: rc=proc.wait(timeout=15)
    except subprocess.TimeoutExpired: proc.kill(); rc=proc.wait()
    rec.update(status='interrupted_hard_limit',returncode=rc,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    progress['failed_cases'].append(rec); progress.update(status='needs_continuation',current_case=rec,next_case_index=index,continuation='partial_attempt_preserved_no_auto_retry')
    save(case_dir/'case_record.json',rec); save(run/'batch_progress.json',progress); return 75
  rec['returncode']=rc; rec['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat(); summary_path=case_dir/'result/summary.json'
  if rc==0 and summary_path.is_file():
   summary=json.loads(summary_path.read_text(encoding='utf-8')); rec.update(status='completed',best_RMSE=summary['best']['RMSE'],DE_success=summary['DE_success'],runtime_seconds=summary['total_seconds'])
   save(case_dir/'case_record.json',rec); progress['completed_cases'].append(rec); progress.update(next_case_index=index+1,current_case=None,elapsed_seconds=time.monotonic()-started); save(run/'batch_progress.json',progress)
  else:
   rec.update(status='failed',stdout_stderr=str(case_dir/'stdout_stderr.log')); progress['failed_cases'].append(rec); progress.update(status='failed',current_case=None,next_case_index=index,continuation='failure_preserved_no_auto_retry')
   save(case_dir/'case_record.json',rec); save(run/'batch_progress.json',progress); return rc if rc else 1
  if time.monotonic()-started>=a.soft_budget:
   progress.update(status='paused_soft_budget',current_case=None,next_case_index=index+1,continuation='next_case_not_started'); save(run/'batch_progress.json',progress); break
 else:
  progress.update(status='completed_all_8',current_case=None,next_case_index=8,continuation='none'); save(run/'batch_progress.json',progress)
 elapsed=time.monotonic()-started; progress['elapsed_seconds']=elapsed; progress['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 if progress['status']=='running': progress['status']='completed_all_8' if len(progress['completed_cases'])==8 else 'continuation_available'
 save(run/'batch_progress.json',progress)
 (run/'process_exit.json').write_text(json.dumps({'exit_code':0 if progress['status']=='completed_all_8' else 75,'elapsed_seconds':elapsed,'status':progress['status']},indent=2),encoding='utf-8')
 return 0 if progress['status']=='completed_all_8' else 75
if __name__=='__main__':
 try: raise SystemExit(main())
 except BaseException as e:
  print(json.dumps({'fatal':type(e).__name__,'error':str(e),'traceback':traceback.format_exc()},ensure_ascii=False),file=sys.stderr,flush=True); raise