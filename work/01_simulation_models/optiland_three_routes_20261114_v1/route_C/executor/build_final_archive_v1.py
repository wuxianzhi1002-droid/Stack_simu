from pathlib import Path
import hashlib, json, datetime
root=Path(__file__).resolve().parent
repo=root.parents[4]
manifest=root/"manifest_route_C_v1.json"
entries=[]
for p in sorted(root.rglob("*")):
    if not p.is_file() or p.name in {manifest.name, manifest.with_suffix(".sha256").name}: continue
    if "__pycache__" in p.parts: continue
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    entries.append({"path":p.relative_to(repo).as_posix(),"size_bytes":p.stat().st_size,"sha256":h.hexdigest()})
data={"task_id":"TASK_OPTILAND_THREE_ROUTES_20261114_01_C","created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"Route C executor artifacts; raw and checkpoint files included; __pycache__ excluded","file_count":len(entries),"files":entries}
manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sha=hashlib.sha256(manifest.read_bytes()).hexdigest()
manifest.with_suffix(".sha256").write_text(f"{sha}  {manifest.name}\n",encoding="ascii")
print(json.dumps({"file_count":len(entries),"manifest_sha256":sha,"manifest":str(manifest)},ensure_ascii=False))
