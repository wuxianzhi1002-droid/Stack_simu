from pathlib import Path
import hashlib,json,sys
ROOT=Path.cwd();R=Path(__file__).resolve().parent;E=R.parent/"executor";p=E/"checkpoints"/sys.argv[1];d=json.loads(p.read_text());bad=[];seen=set();duplicates=[]
for row in d["artifacts"]:
 q=ROOT/row["path"]
 if row["path"] in seen:duplicates.append(row["path"])
 seen.add(row["path"])
 if not q.is_file():bad.append(dict(path=row["path"],reason="missing"));continue
 if q.stat().st_size!=row["bytes"]:bad.append(dict(path=row["path"],reason="size mismatch"));continue
 h=hashlib.sha256(q.read_bytes()).hexdigest()
 if h!=row["sha256"]:bad.append(dict(path=row["path"],reason="SHA256 mismatch",actual=h))
res=dict(task_id=d["task_id"],manifest=str(p),manifest_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),checked_count=len(d["artifacts"]),stated_count=d["artifact_count"],bad=bad,duplicate_paths=duplicates,pass_manifest=not bad and not duplicates and len(d["artifacts"])==d["artifact_count"]);(R/("independent_"+p.stem+"_check.json")).write_text(json.dumps(res,indent=2),encoding="utf8");print(json.dumps(res,indent=2))
