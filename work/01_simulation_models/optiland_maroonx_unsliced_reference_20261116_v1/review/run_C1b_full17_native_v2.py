"""C1b frozen full17 native kernel,1445 targets;339 reuse and1106 new max.
One process, checkpoint by unique target, immutable native outputs and component execution history.
Camera/source quadrature/PSF not part of this native-only job.
"""
from pathlib import Path
import json,hashlib,importlib.util,sys,time,os,platform,importlib.metadata,numpy as np
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2];assert Path.cwd().resolve()==ROOT

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):
 # Only mutable task metadata is atomically replaced. Native data files are never overwritten.
 p=p.resolve();tmp=p.with_name(p.name+'.partial');assert p.is_relative_to(T) and tmp.is_relative_to(T);tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 for attempt in range(80):
  try:os.replace(tmp,p);return
  except PermissionError:
   if attempt==79:raise
   time.sleep(.05+min(attempt,20)*.01)
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
cfgpath=T/'dispatch/stage_C1B_full17_native_v1.json';cfg=read(cfgpath)
for p,h in cfg['frozen_inputs'].items():assert sha(T/p)==h,p
assert cfg['target_count']==1445 and cfg['new_native_max']==1106 and cfg['reuse_targets']==339
O=T/cfg['output']
for p in [O,O/'raw',O/'results',O/'logs',O/'models',O/'checkpoints']:p.mkdir(parents=True,exist_ok=True)
b2=load('c1b_frozen_B2',T/'executor/c1a/run_b2_c1a_v1.py');b3=load('c1b_frozen_B3',T/'executor/c1a/run_b3b_c1a_v1.py');N=load('c1b_native_auditor',T/'review/frozen_native_case_audit_v2.py');b2.OUT=O/'raw';b2.LOG=O/'logs';b2.CHECK=O/'checkpoints';b3.RAW=O/'raw';b3.RES=O/'results';b3.LOG=O/'logs';b3.MODELS=O/'models'
indexpath=O/'results/C1b_case_index_v1.json';done={r['target_case_id']:r for r in read(indexpath)['cases']} if indexpath.exists() else {};log=O/'logs/C1b_component_execution_history_v1.jsonl';run_id=f'{os.getpid()}_{int(time.time())}'
def event(kind,**data):
 with log.open('a',encoding='utf-8') as f:f.write(json.dumps(dict(run_id=run_id,event=kind,utc_unix=time.time(),**data),ensure_ascii=False)+'\n');f.flush()
manifest=dict(task_id=cfg['task_id'],run_id=run_id,pid=os.getpid(),cwd=str(ROOT),script=str(Path(__file__).relative_to(T)),script_sha256=sha(Path(__file__)),config_sha256=sha(cfgpath),environment=dict(python=sys.version,platform=platform.platform(),packages={k:importlib.metadata.version(k) for k in ['numpy','scipy','optiland']},numeric_threads={k:os.environ.get(k) for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS']}),frozen_inputs=cfg['frozen_inputs'],target_count=1445,new_native_max=1106,reuse_targets=339)
write(O/'logs'/f'C1b_run_manifest_{run_id}.json',manifest);event('RUN_START',existing_index_targets=len(done))

def checkpoint(state,last=None,error=None):
 rows=[done[x['target_case_id']] for x in cfg['targets'] if x['target_case_id'] in done];write(indexpath,dict(task_id=cfg['task_id'],state=state,target_count=1445,completed_targets=len(rows),unique_new_completed=sum(r['status']=='new_native' for r in rows),reused_completed=sum(r['status']=='reuse_validated' for r in rows),cases=rows));write(O/'checkpoints/C1b_progress_v1.json',dict(task_id=cfg['task_id'],state=state,pid=os.getpid(),run_id=run_id,completed_targets=len(rows),target_count=1445,last_target=last,error=error,config_sha256=sha(cfgpath),native_index=str(indexpath.relative_to(T)),native_index_sha256=sha(indexpath)))
for x in cfg['targets']:
 tid=x['target_case_id'];arm=x['arm'];order=x['order'];L=x['lambda_nm']
 if (O/'STOP_AFTER_CASE.flag').exists():checkpoint('STOPPED_REQUEST',last=tid);event('STOP_REQUEST',before_target=tid);sys.exit(0)
 if tid in done:
  r=done[tid];assert sha(ROOT/r['native_B3_raw'])==r['native_B3_sha256']
  if r.get('native_B2_raw'):assert sha(ROOT/r['native_B2_raw'])==r['native_B2_sha256']
  continue
 t0=time.perf_counter()
 try:
  if x['status']=='reuse_validated':
   v=x['validated_source'];p3=ROOT/v['native_B3_raw'];pm=ROOT/v['mapped_raw'];assert sha(p3)==v['native_B3_sha256'] and sha(pm)==v['mapped_sha256'];r=dict(target_case_id=tid,arm=arm,order=order,node_index_17=x['node_index_17'],requested_lambda_nm=L,actual_lambda_nm=v['lambda_nm'],status='reuse_validated',native_B3_raw=v['native_B3_raw'],native_B3_sha256=v['native_B3_sha256'],native_B2_raw=v['native_B2_raw'],native_B2_sha256=v['native_B2_sha256'],mapped_raw=v['mapped_raw'],mapped_sha256=v['mapped_sha256'],source_case_id=v['source_case_id'],native_audit='inherited by exact hash from validated350 source catalog; no native execution');event('REUSE_VALIDATED',target_case_id=tid)
  else:
   p2=O/'raw'/f'B2_{tid}_m{order:03d}_l{L:.9f}nm_v5.npz';p3=O/'raw'/f'B3b_selected_{arm}_q-1_{tid}_v1.npz';new2=not p2.exists();new3=not p3.exists()
   if new2:
    event('B2_START',target_case_id=tid);s2,p2,j2=b2.run_case(tid,L,order);event('B2_COMPLETE',target_case_id=tid,raw_sha256=sha(p2),elapsed_s=s2['case_elapsed_s'])
   else:event('ADOPT_EXISTING_B2',target_case_id=tid,raw_sha256=sha(p2))
   if new3:
    event('B3_START',target_case_id=tid);b3.locate_input=lambda c,_p=p2:_p;p3,j3,s3=b3.run(dict(case_id=tid,wavelength_nm=L,order=order),next(a for a in b3.GEOM['arms'] if a['name']==arm),-1,'selected');event('B3_COMPLETE',target_case_id=tid,raw_sha256=sha(p3),elapsed_s=s3['elapsed_s'])
   else:event('ADOPT_EXISTING_B3',target_case_id=tid,raw_sha256=sha(p3))
   a=N.audit_case(p2,p3,arm,order,L);r=dict(target_case_id=tid,arm=arm,order=order,node_index_17=x['node_index_17'],lambda_nm=L,status='new_native',native_B2_raw=str(Path(p2).relative_to(ROOT)).replace('\\','/'),native_B2_sha256=sha(p2),native_B3_raw=str(Path(p3).relative_to(ROOT)).replace('\\','/'),native_B3_sha256=sha(p3),audit=a,passed_native=a['passed'],records=23445,source_population=dict(science=15360,geometry_controls=8085),native_elapsed_total_s=time.perf_counter()-t0,new_B2_executed_this_run=new2,new_B3_executed_this_run=new3)
   if not a['passed']:done[tid]=r;checkpoint('STOP_NATIVE_FAILURE',tid,a['tests']);event('NATIVE_AUDIT_FAILURE',target_case_id=tid,tests=a['tests']);raise RuntimeError(f'Native audit failed {tid}')
  done[tid]=r;checkpoint('RUNNING',tid)
  if len(done)%25==0:print(json.dumps(dict(task_id=cfg['task_id'],completed=len(done),of=1445,last=tid,new_completed=sum(q['status']=='new_native' for q in done.values()),elapsed_last_s=round(time.perf_counter()-t0,3))),flush=True)
 except Exception as ex:
  checkpoint('STOP_ERROR',tid,dict(type=type(ex).__name__,message=str(ex)));event('ERROR',target_case_id=tid,error=str(ex));raise
assert len(done)==1445;checkpoint('NATIVE_COMPLETE');event('RUN_NATIVE_COMPLETE',targets=1445);summary=dict(task_id=cfg['task_id'],state='C1B_NATIVE_READY_FOR_ROOT_REVIEW',targets=1445,unique_new=1106,validated_reused=339,native_count_per_case=23445,source_quad='unchanged32core/48accepted+48rejected,8085control',scope='Native physical/source/declared-body component checks only; fixed CCD postprocessing, source/angle convergence, linewidth/PSF not yet complete.');write(O/'results/C1b_native_summary_v1.json',summary);print(json.dumps(summary),flush=True)
