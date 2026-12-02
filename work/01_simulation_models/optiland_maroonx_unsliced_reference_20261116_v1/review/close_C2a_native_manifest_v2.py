"""Metadata-only manifest closure for completed5 C2a raw cases; no optical execution."""
from pathlib import Path
import json,hashlib,collections
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ip=T/'executor/c2a/results/C2a_red_m041_reference_case_index_v1.json';idx=read(ip);rows=idx['cases'];assert len(rows)==5;history=T/'executor/c2a/logs/C2a_component_execution_history_v1.jsonl';events=[json.loads(s) for s in history.read_text(encoding='utf-8').splitlines()];ids={r['target_case_id'] for r in rows};tests={}
for key in ['B2_START','B2_COMPLETE','B3_START','B3_COMPLETE']:tests[key+'_exactly_once']=dict(collections.Counter(r['target_case_id'] for r in events if r['event']==key))==dict.fromkeys(ids,1)
files=[ip,history,T/'dispatch/stage_C2A_red_convergence_prep_v1.json',T/'dispatch/stage_C2A_execute_grant_v1.json',T/'review/run_C2a_red_native_v2.py',T/'review/run_b2_c2a_v2.py',T/'review/run_b3b_c2a_v2.py',T/'review/refined_source_quadrature_v1.py',T/'review/refined_source_equations_v1.py',T/'review/refined_native_case_audit_v1.py']
for r in rows:
 for stem in ['native_B2','native_B3']:
  p=(ROOT/r[stem+'_raw']).resolve();tests[r['sampling_config_id']+stem]=sha(p)==r[stem+'_sha256'];files.append(p)
  q=p.with_suffix('.json') if stem=='native_B2' else T/'executor/c2a/results'/p.with_suffix('.json').name
  assert q.exists();files.append(q)
 tests[r['sampling_config_id']+'_producer_audit']=r['checker']['passed']
out=dict(task_id=idx['task_id'],passed=all(tests.values()),tests=tests,files=[dict(path=p.resolve().relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in files],source_index_sha256=sha(ip),scope='5 raw native cases completed. Original runner exit1 at manifest Path.relative_to(relative grant), after all native/checkpoint work. This independent metadata-only closure resolves absolute paths; no native retrace, no claim original wrapper exit0.')
(T/'review/C2a_native_manifest_closure_v2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(passed=out['passed'],files=len(files),tests=tests)));assert out['passed']
