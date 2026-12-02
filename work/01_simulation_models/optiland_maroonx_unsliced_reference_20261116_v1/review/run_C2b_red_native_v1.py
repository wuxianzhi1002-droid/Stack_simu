from pathlib import Path
import json,hashlib,importlib.util,os,time,traceback,sys
import numpy as np
TASK=Path(__file__).resolve().parents[1]
ROOT=TASK.parents[2]
OUT=TASK/'executor/c2b';RAW=OUT/'raw';RES=OUT/'results';CHECK=OUT/'checkpoints';LOG=OUT/'logs'
CFG_PATH=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C2B_red_refinements_v1.json'
CFG=json.loads(CFG_PATH.read_text(encoding='utf-8-sig'))

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def atomic_json(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.partial');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 for attempt in range(80):
  try:os.replace(tmp,p);return
  except PermissionError:
   if attempt==79:raise
   time.sleep(min(.05+.01*attempt,.25))
def append_jsonl(p,d):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('a',encoding='utf-8') as f:f.write(json.dumps(d,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod
def frozen_gate():
 assert TASK.resolve()==(ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1').resolve()
 assert CFG['task_id']=='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01' and CFG['prep_only'] is True
 for rel,expected in CFG['frozen_inputs'].items():assert sha(TASK/rel)==expected,rel
 closure=json.loads((TASK/'review/C1b_final_closure_v1.json').read_text(encoding='utf-8-sig'));assert closure['passed']
 source=TASK/'review/refined_source_quadrature_v1.py';assert sha(source)==CFG['frozen_inputs']['review/refined_source_quadrature_v1.py']
 return sha(source)
def prepare_interfaces():
 source_hash=frozen_gate();sampler=load('c2a_parent_sampler',TASK/'review/refined_source_quadrature_v1.py')
 b2=load('c2a_b2',TASK/'review/run_b2_c2a_v2.py');b3=load('c2a_b3',TASK/'review/run_b3b_c2a_v2.py')
 checker=load('c2a_checker',TASK/'review/refined_native_case_audit_v1.py')
 # Correct the one legacy hard-coded source lookup without touching any geometry/physics function.
 old=b3.locate_input
 b3.locate_input=lambda case:(RAW/f"B2_{case['case_id']}_m{int(case['order']):03d}_l{float(case['wavelength_nm']):.9f}nm_v5.npz")
 for d in [OUT,RAW,RES,CHECK,LOG,OUT/'models']:d.mkdir(parents=True,exist_ok=True)
 b2.OUT=RAW;b2.LOG=LOG;b2.CHECK=CHECK;b3.RAW=RAW;b3.RES=RES;b3.LOG=LOG;b3.MODELS=OUT/'models'
 return source_hash,sampler,b2,b3,checker
def expected_row_count(nc,na):return 10*int(nc)*int(na)+5*(int(nc)+1)*(int(na)+1)
def run_batch(grant_path):
 source_hash,sampler,b2,b3,checker=prepare_interfaces()
 grant=json.loads(Path(grant_path).read_text(encoding='utf-8-sig'))
 assert grant.get('task_id')==CFG['task_id'] and grant.get('stage')=='C2b_NATIVE_EXECUTION' and grant.get('approved') is True
 assert grant.get('config_sha256')==sha(CFG_PATH) and grant.get('source_sampler_sha256')==source_hash
 for rel,h in grant['frozen_code'].items():assert sha(TASK/rel)==h,rel
 target=CFG['base_case'];lam=float(target['actual_lambda_nm']);order=int(target['order']);arm='red';caseid=target['target_case_id']
 assert caseid=='C1_red_m041_n00' and abs(lam-591.891889820279)<1e-10 and order==41
 levels=CFG['quadratures'];assert len(levels)==4 and len({x['sampling_config_id'] for x in levels})==4
 index_path=RES/'C2b_red_m041_reference_case_index_v1.json';history=LOG/'C2b_component_execution_history_v1.jsonl';manifest_path=RES/'C2b_native_manifest_v1.json'; checkpoint=CHECK/'C2b_progress_v1.json'
 old=json.loads(index_path.read_text(encoding='utf-8-sig')) if index_path.exists() else {'task_id':CFG['task_id'],'cases':[]}
 done={x['sampling_config_id']:x for x in old['cases']}
 assert len(done)==len(old['cases'])
 for level in levels:
  nc=int(level['ncore']);na=int(level['nangle']);sid=level['sampling_config_id'];expected=int(level['expected_source_rows']);targetid=caseid+'__'+sid
  assert expected==expected_row_count(nc,na)
  b3.EXPECTED_COUNT=expected
  existing=done.get(sid)
  if existing:
   assert existing['target_case_id']==targetid and existing['source_sampler_sha256']==source_hash and existing['config_sha256']==sha(CFG_PATH)
   for stem in ('native_B2','native_B3'):
    path=ROOT/existing[stem+'_raw'];assert path.exists() and sha(path)==existing[stem+'_sha256']
   continue
  b2path=RAW/f"B2_{targetid}_m{order:03d}_l{lam:.9f}nm_v5.npz";b3path=RAW/f"B3b_selected_red_q-1_{targetid}_v1.npz"
  if not b2path.exists():
   append_jsonl(history,dict(event='B2_START',target_case_id=targetid,sampling_config_id=sid,utc_unix=time.time()))
   s2,p2,j2=b2.run_case(targetid,lam,order,nc,na,sampler);append_jsonl(history,dict(event='B2_COMPLETE',target_case_id=targetid,path=p2.relative_to(ROOT).as_posix(),sha256=sha(p2),rows=int(s2['ray_records_total']),utc_unix=time.time()))
  else:
   p2=b2path;s2=json.loads(b2path.with_suffix('.json').read_text(encoding='utf-8-sig'));assert s2['sampling_config_id']==sid and int(s2['ray_records_total'])==expected
  case={'case_id':targetid,'wavelength_nm':lam,'order':order};arm_spec=next(a for a in b3.GEOM['arms'] if a['name']==arm)
  if not b3path.exists():
   append_jsonl(history,dict(event='B3_START',target_case_id=targetid,sampling_config_id=sid,utc_unix=time.time()))
   p3,j3,s3=b3.run(case,arm_spec,-1,'selected');append_jsonl(history,dict(event='B3_COMPLETE',target_case_id=targetid,path=p3.relative_to(ROOT).as_posix(),sha256=sha(p3),rows=int(s3['source_records']),utc_unix=time.time()))
  else:
   p3=b3path;s3=json.loads(b3path.with_suffix('.json').read_text(encoding='utf-8-sig'));assert s3['sampling_config_id']==sid and int(s3['source_records'])==expected
  audit=checker.audit_case(p2,p3,arm,order,lam,nc,na);assert audit['passed'],(sid,audit)
  with np.load(p2) as z:
   assert len(z['ray_id'])==expected and len(np.unique(z['ray_id']))==expected and len(np.unique(z['source_row_id']))==expected
   assert np.unique(z['sampling_config_id']).tolist()==[sid]
   ctrl=z['is_geometry_control'].astype(bool);science=~ctrl;fib=z['fiber_id'];w=z['source_weight'];branch=z['accepted_branch'].astype(bool)
   assert int(science.sum())==10*nc*na and int(ctrl.sum())==5*(nc+1)*(na+1)
   for fi in range(1,6):assert abs(float(w[(fib==fi)&science].sum())-1.)<1e-12 and abs(float(w[(fib==fi)&science&branch].sum())-.4)<1e-12 and abs(float(w[(fib==fi)&science&~branch].sum())-.6)<1e-12
  row={'target_case_id':targetid,'base_case_id':caseid,'arm':arm,'order':order,'lambda_nm':lam,'ncore':nc,'nangle':na,'sampling_config_id':sid,'records':expected,'science_records':10*nc*na,'geometry_controls':5*(nc+1)*(na+1),'source_sampler_sha256':source_hash,'config_sha256':sha(CFG_PATH),'B2_adapter_sha256':sha(TASK/'review/run_b2_c2a_v2.py'),'B3_adapter_sha256':sha(TASK/'review/run_b3b_c2a_v2.py'),'native_B2_raw':p2.relative_to(ROOT).as_posix(),'native_B2_sha256':sha(p2),'native_B3_raw':p3.relative_to(ROOT).as_posix(),'native_B3_sha256':sha(p3),'B2_seconds':float(s2['case_elapsed_s']),'B3_seconds':float(s3['elapsed_s']),'checker':audit,'camera_and_CCD_postprocessing':'not part of C2b native runner'}
  done[sid]=row;ordered=[done[x['sampling_config_id']] for x in levels if x['sampling_config_id'] in done]
  print(json.dumps(dict(sampling_config_id=sid,completed=len(ordered),of=4,native_passed=audit['passed'])),flush=True)
  atomic_json(index_path,dict(task_id=CFG['task_id'],cases=ordered));atomic_json(checkpoint,dict(task_id=CFG['task_id'],state='RUNNING',completed=len(ordered),target_count=4,last_target=targetid,cases=ordered))
 atomic_json(checkpoint,dict(task_id=CFG['task_id'],state='NATIVE_COMPLETE',completed=4,target_count=4))
 rows=[done[x['sampling_config_id']] for x in levels];files=[Path(__file__),TASK/'review/run_b2_c2a_v2.py',TASK/'review/run_b3b_c2a_v2.py',Path(grant_path).resolve(),CFG_PATH,index_path,checkpoint,history]+[ROOT/r[k+'_raw'] for r in rows for k in ('native_B2','native_B3')]
 atomic_json(manifest_path,dict(task_id=CFG['task_id'],cases=4,files=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in files]))
 return dict(task_id=CFG['task_id'],cases=4,new_cases=sum(not x.get('reused',False) for x in rows),index=str(index_path.relative_to(ROOT)),manifest=str(manifest_path.relative_to(ROOT)),state='C2b_NATIVE_READY_FOR_ROOT_REVIEW')
def main():
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');ap.add_argument('--grant');a=ap.parse_args()
 if not a.execute or not a.grant:raise SystemExit('PREP_ONLY: provide both --execute and a parent-issued grant after code review; no native run was authorized in this prep stage.')
 print(json.dumps(run_batch(a.grant),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
