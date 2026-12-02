from pathlib import Path
import json,hashlib,sys
T=Path(__file__).resolve().parents[1];p=T/sys.argv[1];D=json.loads(p.read_text(encoding='utf-8'));bad=[]
for r in D.get('artifacts',D.get('files',[])):
 f=T/r['path']
 if not f.is_file() or f.stat().st_size!=r['bytes'] or hashlib.sha256(f.read_bytes()).hexdigest()!=r['sha256']:bad.append(r['path'])
out=dict(manifest=str(p.relative_to(T)),manifest_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),count=len(D.get('artifacts',D.get('files',[]))),bad=bad,passed=not bad)
(T/'review'/sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
