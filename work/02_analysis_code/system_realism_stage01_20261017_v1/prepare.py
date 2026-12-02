"""Extract only regular frozen-source files; retain original archive and hashes."""
from pathlib import Path
import hashlib,json,tarfile,ast
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets/system_realism_stage01_20261017_v1'
snapshot=OUT/'frozen_snapshot'
if snapshot.exists():raise RuntimeError('Never overwrite frozen snapshot')
snapshot.mkdir()
with tarfile.open(OUT/'frozen_sources.tar') as archive:
    for member in archive.getmembers():
        target=(snapshot/member.name).resolve()
        if not target.is_relative_to(snapshot.resolve()):raise ValueError(member.name)
        if member.isdir():target.mkdir(parents=True,exist_ok=True)
        elif member.isfile():
            target.parent.mkdir(parents=True,exist_ok=True)
            with archive.extractfile(member) as stream:target.write_bytes(stream.read())
        else:raise ValueError('Unexpected link/special file: '+member.name)
hashes={str(p.relative_to(snapshot)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
        for p in snapshot.rglob('*') if p.is_file()}
bridge=snapshot/'work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py'
tree=ast.parse(bridge.read_text(encoding='utf-8-sig'))
pinned=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FROZEN' for t in n.targets))
assert all(hashes['work/02_analysis_code/'+p]==h for p,h in pinned.items())
(OUT/'source_manifest.json').write_text(json.dumps(dict(archive_sha256=hashlib.sha256((OUT/'frozen_sources.tar').read_bytes()).hexdigest(),files=hashes,pinned_cpu_verified=True),indent=2),encoding='utf-8')
print(json.dumps(dict(files=len(hashes),pinned_cpu_verified=True)))
