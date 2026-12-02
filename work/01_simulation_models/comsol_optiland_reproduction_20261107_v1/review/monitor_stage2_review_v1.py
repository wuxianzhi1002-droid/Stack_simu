"""Monitor only the authorized stage2 job and run saved independent read-only audits.
Stops before native reload and before stage3. No optical solves or external messages.
"""
from pathlib import Path
import json,time,subprocess,sys,hashlib,traceback
from datetime import datetime,timezone
p=Path(__file__).resolve().parent;s=p.parent/'stage2';root=p.parents[3];wiki=root/'wiki/01_Projects/COMSOL_Optiland_Review_20261107'
state=p/'stage2_review_monitor_status_v1.json';records=[]
def save(status,**kw):
 state.write_text(json.dumps({'status':status,'observed_utc':datetime.now(timezone.utc).isoformat(),'runs':records,**kw},indent=2),encoding='utf8')
def read(f):
 try:return json.loads(f.read_text(encoding='utf8'))
 except (OSError,json.JSONDecodeError):return {}
def audit(cmd,out):
 log=p/(out+'.stdout.log')
 if log.exists():raise FileExistsError(log)
 print('INDEPENDENT_AUDIT_START',out,flush=True);start=time.time()
 with log.open('xb') as h:r=subprocess.run([sys.executable,'-X','utf8',*cmd],cwd=p,stdout=h,stderr=subprocess.STDOUT)
 record={'argv':[sys.executable,'-X','utf8',*cmd],'exit_code':r.returncode,'elapsed_s':time.time()-start,'stdout_log':log.name,'report':out}
 records.append(record);print('INDEPENDENT_AUDIT_END',json.dumps(record),flush=True)
 if r.returncode:raise RuntimeError('Independent audit failed: '+out)
 report=read(p/out)
 if 'checks' in report and not all(report['checks'].values()):raise RuntimeError('Independent report contains failed checks: '+out)
 with (wiki/'log.md').open('a',encoding='utf8') as h:h.write('\n'+datetime.now(timezone.utc).isoformat()+'：实际独立运行'+out+'，exit0；'+str(len(report.get('checks',{})))+'项检查通过。\n')
 return report
try:
 reviewed={}
 for f in sorted(p.glob('stage2_*audit_v*.json')):
  r=read(f)
  if r.get('status')=='PASS_SELECTED_STAGE2_NATIVE_ORDERS':
   if not all(r['checks'].values()):raise RuntimeError('Inconsistent earlier PASS')
   for x in r['orders']:
    if x['order'] in reviewed:raise RuntimeError('Duplicate prior order reviews')
    reviewed[x['order']]=x
 while True:
  live=read(s/'stage2_live_checkpoint_v1.json');post=read(s/'stage2_postprocess_status_v1.json')
  if live.get('status')=='needs_diagnosis' or post.get('status') in ['blocked_before_postprocessing','postprocess_failed']:raise RuntimeError('Executor stage2 requires diagnosis: '+json.dumps({'live':live,'post':post}))
  ready=[]
  for m in range(61,132):
   if m in reviewed:continue
   d=read(s/f'order_{m:03d}_checkpoint_v4p3.json')
   if d.get('science_valid')==84672 and d.get('calibration_valid')==8640:ready.append(m)
  allnative=live.get('status')=='base_orders_complete'
  if len(ready)>=4 or (ready and allnative):
   out=f'stage2_orders{min(ready):03d}_{max(ready):03d}_audit_v1.json'
   rr=audit(['audit_stage2_orders_v1.py','--orders',','.join(map(str,ready)),'--version','v4p3','--output',out],out)
   for x in rr['orders']:reviewed[x['order']]=x
  save('monitoring',independently_reviewed_orders=sorted(reviewed),native_live_status=live.get('status'),native_current_order=live.get('current_order'),postprocess_status=post.get('status'))
  print('PROGRESS',json.dumps({'utc':datetime.now(timezone.utc).isoformat(),'native_current':live.get('current_order'),'native_done_count':len(live.get('completed_orders',[])),'independently_reviewed':len(reviewed),'postprocess_status':post.get('status')}),flush=True)
  if post.get('status')=='ready_for_independent_review':
   if set(reviewed)!=set(range(44,132)):raise RuntimeError('Native complete but independent order reviews incomplete')
   break
  time.sleep(45)
 for code,out in [('audit_stage2_calibration_v1.py','stage2_calibration_audit_v1.json'),('audit_stage2_paths_v1.py','stage2_paths_audit_v1.json'),('audit_stage2_envelopes_v1.py','stage2_envelopes_audit_v1.json'),('audit_stage2_delivery_v1.py','stage2_delivery_audit_v1.json')]:
  save('running_final_readonly_audits',independently_reviewed_orders=sorted(reviewed),current_audit=code)
  audit([code,'--output',out],out)
 save('readonly_audits_complete_native_reload_pending',independently_reviewed_orders=sorted(reviewed),stage3_started=False)
 print('ROOT_STAGE2_READONLY_AUDITS_COMPLETE_NATIVE_RELOAD_PENDING',flush=True)
except Exception:
 save('needs_root_diagnosis',traceback=traceback.format_exc());print(traceback.format_exc(),flush=True);raise
