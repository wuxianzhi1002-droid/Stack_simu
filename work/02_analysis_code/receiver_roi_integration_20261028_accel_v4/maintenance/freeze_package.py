from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
EXCLUDE={'receiver_package_manifest.json','receiver_package.sha256'}
files={}
for path in sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name not in EXCLUDE and '__pycache__' not in p.parts):
    rel=path.relative_to(ROOT).as_posix()
    files[rel]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'size_bytes':path.stat().st_size}
identity=json.loads((ROOT/'receiver_package_identity.json').read_text(encoding='utf-8'))
manifest={'task_id':identity['task_id'],'version':identity['package_version'],'files':files}
(ROOT/'receiver_package_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
(ROOT/'receiver_package.sha256').write_text(''.join(f"{rec['sha256']}  {name}\n" for name,rec in files.items()),encoding='utf-8',newline='\n')
print(f"FROZEN {identity['package_version']}: {len(files)} files")
