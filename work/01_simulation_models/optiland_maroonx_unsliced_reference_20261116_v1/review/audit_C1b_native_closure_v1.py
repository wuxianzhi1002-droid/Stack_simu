"""Close C1b native execution/count/hash binding; numerical raw audits already cached."""
from pathlib import Path
import json,hashlib,collections
T=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cp=T/'dispatch/stage_C1B_full17_native_v1.json';ip=T/'executor/c1b_full17/results/C1b_case_index_v1.json';ap=T/'review/C1b_native_stream_audit_v1.json';cfg=read(cp);idx=read(ip);audit=read(ap)
rows=idx['cases'];targets=cfg['targets'];history=[json.loads(s) for s in (T/'executor/c1b_full17/logs/C1b_component_execution_history_v1.jsonl').read_text(encoding='utf-8').splitlines()];events=collections.Counter(x['event'] for x in history)
tests=dict(complete=idx['state']=='NATIVE_COMPLETE' and len(rows)==1445,native_audit=audit['passed'] and audit['complete'] and audit['audited_targets']==1445,exact_target_set=len({r['target_case_id'] for r in rows})==1445 and {r['target_case_id'] for r in rows}=={r['target_case_id'] for r in targets},orders=len({r['order'] for r in rows})==83,new_count=sum(r['status']=='new_native' for r in rows)==1106,reuse_count=sum(r['status']=='reuse_validated' for r in rows)==339)
new={r['target_case_id'] for r in rows if r['status']=='new_native'}
for e in ['B2_START','B2_COMPLETE','B3_START','B3_COMPLETE']:
 c=collections.Counter(x['target_case_id'] for x in history if x['event']==e);tests[e+'_once']=dict(c)==dict.fromkeys(new,1)
manifest=[]
for p in sorted((T/'executor/c1b_full17/logs').glob('C1b_run_manifest_*.json')):
 d=read(p);q={k:sha(T/k)==h for k,h in d['frozen_inputs'].items()};q['script']=sha(T/d['script'])==d['script_sha256'];q['config']=sha(cp)==d['config_sha256'];manifest.append(dict(path=str(p.relative_to(T)),tests=q));tests[p.name]=all(q.values())
for arm,n in [('blue',54),('red',31)]:
 rr=[r for r in rows if r['arm']==arm];cnt=collections.Counter(r['order'] for r in rr);tests[arm+'_17_nodes']=len(cnt)==n and set(cnt.values())=={17} and all({r['node_index_17'] for r in rr if r['order']==m}==set(range(17)) for m in cnt)
out=dict(task_id=cfg['task_id'],passed=all(tests.values()),tests=tests,targets=1445,new_native=1106,reused=339,execution_events=dict(events),source_index_sha256=sha(ip),native_audit_sha256=sha(ap),config_sha256=sha(cp),manifests=manifest,scope='Native kernel/count/identity closure only. Existing numerical stream results reused by source hash. No CCD/PSF/convergence qualification.')
(T/'review/C1b_native_closure_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
assert out['passed']
