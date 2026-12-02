from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;ROOT=R.parents[3];E=R.parent/'executor';W=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_High_Throughput_Review_20261109'
m=json.loads((E/'manifest_stage3a_v2.json').read_text());bad=[q for q,h in m['files'].items() if hashlib.sha256((ROOT/q).read_bytes()).hexdigest()!=h];assert not bad,bad
j=json.loads((E/'throughput_geometry_v2.json').read_text());ibad=[]
for mapping in [j['input_hashes'],j.get('independent_parent_evidence_hashes',{})]:
 for q,h in mapping.items():
  if hashlib.sha256((ROOT/q).read_bytes()).hexdigest()!=h:ibad.append(q)
assert not ibad,ibad
files=list(R.parent.rglob('*'))+list(W.rglob('*.md'))+[ROOT/'AGENTS.md',ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a/effective_config_v2.json'];rows=[]
for p in sorted(set(files)):
 if not p.is_file() or p.name in ['final_manifest_v1.json','final_manifest_verification_v1.json']:continue
 rows.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
out=dict(task_id=j['task_id'],validation='Entrance projected-solid-angle and finite frontend geometric validation only; no full instrument 60percent/resolution acceptance',native_rays_root=1708800,authoritative_executor_v2_native_rays=46080,note='Executor historical retries are not claimed as new independent evidence; superseded first v1 was partially overwritten before v2 and is not a complete immutable archive.',executor_manifest_entries_verified=len(m['files']),executor_inputs_verified=True,files=rows)
p=R/'final_manifest_v1.json';p.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8');bad=[q['path'] for q in rows if hashlib.sha256((ROOT/q['path']).read_bytes()).hexdigest()!=q['sha256']];ver=dict(status='PASS' if not bad else 'FAIL',files_verified=len(rows),manifest_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),mismatches=bad);(R/'final_manifest_verification_v1.json').write_text(json.dumps(ver,indent=2),encoding='utf8');print(json.dumps(ver,indent=2))
