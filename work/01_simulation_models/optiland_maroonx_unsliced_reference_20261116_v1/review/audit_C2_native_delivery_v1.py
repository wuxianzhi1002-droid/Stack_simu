"""Read-only native delivery/hash/execution-history audit; no native trace."""
from pathlib import Path
import json,hashlib,collections,argparse
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['c2b','c2c'],required=True);ap.add_argument('--count',type=int,required=True);a=ap.parse_args();label=a.stage[0].upper()+a.stage[1:];O=T/'executor'/a.stage;ip=O/'results'/f'{label}_red_m041_reference_case_index_v1.json';idx=read(ip);rows=idx['cases'];mp=O/'results'/f'{label}_native_manifest_v1.json';manifest=read(mp);hp=O/'logs'/f'{label}_component_execution_history_v1.jsonl';history=[json.loads(s) for s in hp.read_text(encoding='utf-8').splitlines()];ids={r['target_case_id'] for r in rows};tests=dict(unique_targets=len(rows)==len(ids)==a.count);bad=[]
for f in manifest['files']:
 p=ROOT/f['path']
 if not p.exists() or p.stat().st_size!=f['bytes'] or sha(p)!=f['sha256']:bad.append(f['path'])
tests['manifest_hashes']=not bad
for event in ['B2_START','B2_COMPLETE','B3_START','B3_COMPLETE']:tests[event+'_once']=dict(collections.Counter(x['target_case_id'] for x in history if x['event']==event))==dict.fromkeys(ids,1)
for r in rows:
 tests[r['sampling_config_id']+'_producer_audit']=r['checker']['passed']
 for stem in ['native_B2','native_B3']:tests[r['sampling_config_id']+'_'+stem+'_hash']=sha(ROOT/r[stem+'_raw'])==r[stem+'_sha256']
progress=read(O/'checkpoints'/f'{label}_progress_v1.json');tests['complete_checkpoint']=progress['state']=='NATIVE_COMPLETE' and progress['completed']==a.count
out=dict(task_id=idx['task_id'],passed=all(tests.values()),tests=tests,manifest_files=len(manifest['files']),bad_files=bad,source_index_sha256=sha(ip),producer_manifest_sha256=sha(mp),scope='Native artifact/hash/unique execution closure only; local geometry/source/profile review separate.');(T/'review'/f'{label}_native_delivery_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out));assert out['passed']
