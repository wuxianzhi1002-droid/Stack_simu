import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;manifest=OUT/'run_manifest.json';files=[]
for base in (OUT,ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Adaptation_20261109'):
 for p in sorted(base.rglob('*')):
  if not p.is_file() or p==manifest or '__pycache__' in p.parts or p.suffix=='.pyc':continue
  rel=p.relative_to(ROOT).as_posix();h=hashlib.sha256()
  with p.open('rb') as f:
   for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
  files.append({'path':rel,'size_bytes':p.stat().st_size,'sha256':h.hexdigest()})
obj={'task_id':'TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01','scope':'stage 1 geometry only','manifest_excludes_itself':True,'file_count':len(files),'files':files}
manifest.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps({'manifest':manifest.relative_to(ROOT).as_posix(),'file_count':len(files),'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'total_bytes':sum(f['size_bytes'] for f in files)},indent=2))
