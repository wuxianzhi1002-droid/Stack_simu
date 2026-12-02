from pathlib import Path
import json,hashlib
T=Path(__file__).resolve().parents[1];P=T/'executor/b3b/B3b_delivery_manifest_v1.json';D=json.loads(P.read_text(encoding='utf-8'));bad=[];n=0
for kind,base in [('inputs',T.parents[2]),('outputs',P.parent)]:
 for r in D[kind]:
  p=base/r['path'];n+=1
  if not p.is_file() or p.stat().st_size!=r['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:bad.append(dict(kind=kind,path=r['path']))
out=dict(manifest=str(P.relative_to(T)),sha256=hashlib.sha256(P.read_bytes()).hexdigest(),files_checked=n,bad=bad,passed=not bad)
(T/'review/B3b_delivery_manifest_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
