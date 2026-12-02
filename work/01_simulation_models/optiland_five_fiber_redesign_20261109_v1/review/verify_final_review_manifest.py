from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;ROOT=R.parents[3];p=R/'final_review_manifest.json';j=json.loads(p.read_text(encoding='utf8'));bad=[]
for x in j['files']:
 q=ROOT/x['path']
 if not q.is_file() or q.stat().st_size!=x['bytes'] or hashlib.sha256(q.read_bytes()).hexdigest()!=x['sha256']:bad.append(x['path'])
record=json.loads((R/'executor_wiki_append_only_record.json').read_text())
for x in record:
 if hashlib.sha256((ROOT/x['path']).read_bytes()[:x['old_prefix_bytes']]).hexdigest()!=x['old_prefix_sha256']:bad.append('old_prefix:'+x['path'])
a={'task_id':j['task_id'],'status':'PASS' if not bad else 'FAIL','files_checked':len(j['files']),'mismatches':bad,'executor_wiki_old_prefixes_verified':len(record),'manifest_sha256':hashlib.sha256(p.read_bytes()).hexdigest()};(R/'final_manifest_verification.json').write_text(json.dumps(a,indent=2),encoding='utf8');print(json.dumps(a,indent=2));assert not bad
