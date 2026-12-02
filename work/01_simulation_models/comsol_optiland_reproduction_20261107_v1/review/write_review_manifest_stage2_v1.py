"""Snapshot actual stage2 review code and evidence; no scientific reruns."""
from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent;out=p/'review_manifest_stage2.json'
if out.exists():raise FileExistsError(out)
files=[]
for f in sorted(p.iterdir()):
 if f.is_file() and f!=out:
  files.append({'file':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
out.write_text(json.dumps({'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','scope':'Stage2 qualified PASS snapshot, includes preserved failed attempts; authoritative acceptance stage2_review_summary_v1.json','files':files},indent=2),encoding='utf8');print(len(files))
