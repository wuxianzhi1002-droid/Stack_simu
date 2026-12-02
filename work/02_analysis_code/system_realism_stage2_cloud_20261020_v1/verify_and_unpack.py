"""Exclusive safe extraction and every-file hash check of the complete scientific seed."""
from pathlib import Path,PurePosixPath
import hashlib
import json
import tarfile

root=Path('/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1')
manifest=json.loads((root/'cloud_manifest.json').read_text())
payload=root/'payload';payload.mkdir(exist_ok=False)
seen=set()
with tarfile.open(root/'cloud_bundle.tar.gz','r:gz') as archive:
    for item in archive:
        path=PurePosixPath(item.name)
        assert item.isfile() and not path.is_absolute() and '..' not in path.parts
        assert item.name in manifest['files'] and item.name not in seen
        data=archive.extractfile(item).read()
        assert hashlib.sha256(data).hexdigest()==manifest['files'][item.name],item.name
        target=payload/item.name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(data)
        seen.add(item.name)
assert seen==set(manifest['files'])
assert len(list((payload/'output/groups').glob('*.json')))==106
assert len(list((payload/'output/mode_cache').glob('*/result.json')))==3530
assert hashlib.sha256((payload/'modes/code/config.json').read_bytes()).hexdigest()==manifest['unchanged_scientific_config_sha256']
with (root/'seed_verified.json').open('x') as stream:
    json.dump(dict(passed=True,files=len(seen),groups=106,cache=3530,
                   physics_unchanged=True,normalized_AST_proof=manifest['derivations']),stream,indent=2)
print('SEED_106_GROUPS_3530_CACHES_VERIFIED',len(seen),flush=True)
