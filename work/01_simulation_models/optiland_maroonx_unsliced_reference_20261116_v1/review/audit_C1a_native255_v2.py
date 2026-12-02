"""Complete native audit consumer for new_native_smoke_registered, reusing finished v1 checks."""
from pathlib import Path
import json,hashlib,importlib.util
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
spec=importlib.util.spec_from_file_location('native',T/'review/frozen_native_case_audit_v2.py');N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
prev=json.loads((T/'review/C1a_native255_independent_audit_v1.json').read_text(encoding='utf-8'));index=json.loads((T/'executor/c1a/results/C1a_case_index_v1.json').read_text(encoding='utf-8'));lookup={r['target_case_id']:r for r in index['cases']};out=[]
for old in prev['cases']:
 r=lookup[old['target_case_id']];p3=ROOT/r['native_B3_raw'];assert hashlib.sha256(p3.read_bytes()).hexdigest()==old['B3_sha256'];row=dict(old)
 if r['status']=='new_native_smoke_registered':
  p2=ROOT/r['native_B2_raw'];a=N.audit_case(p2,p3,r['arm'],r['order'],r['lambda_nm']);row['tests']=dict(old['tests']);row['tests'].pop('previous_review_binding',None);row['tests']['B2_hash']=hashlib.sha256(p2.read_bytes()).hexdigest()==r['native_B2_sha256'];row['tests']['native_physics_source_body']=a['passed'];row['physics']=a
 out.append(row)
res=dict(task_id=index['task_id'],cases=out,unique_native_new=227,prior_native_reused=28,unique_targets=255,known_duplicate_executions=2,passed=len(out)==255 and all(all(r['tests'].values()) for r in out),scope='v1 retained225 new native physical audits and28 exact prior-source/hash inheritances; this v2 fixes consumer classification of2 registered new smoke states and audits them explicitly. No native rerun. No CCD or continuous-band/source sampling qualification.')
(T/'review/C1a_native255_independent_audit_v2.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(cases=len(out),passed=res['passed'],bad=[r['target_case_id'] for r in out if not all(r['tests'].values())])))
