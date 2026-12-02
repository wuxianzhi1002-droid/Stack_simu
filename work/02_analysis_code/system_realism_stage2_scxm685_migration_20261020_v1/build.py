"""Allowlisted relocation from the latest fully verified 106-group snapshot."""
from pathlib import Path
import ast
import json
import tarfile
import ops


def extended(path):
    value=str(path.resolve())
    return Path('\\\\?\\'+value) if not value.startswith('\\\\?\\') else path


def relocated(data, old_root, new_root):
    text=data.decode('utf-8')
    changed=text.replace(old_root,new_root)
    assert ast.dump(ast.parse(text),include_attributes=False)==ast.dump(
        ast.parse(changed.replace(new_root,old_root)),include_attributes=False)
    return changed.encode()


def main():
    out=extended(ops.OUT)
    assert not (out/'bundle_manifest.json').exists(),'Frozen bundle already exists'
    snapshot=extended(ops.ROOT/ops.CONFIG['previous_snapshot'])
    readback=ops.read(snapshot/'mode_readback.json')
    migration=ops.read(snapshot/'migration_readback.json')
    assert migration['passed'] and migration['completed_groups']==106 and migration['mode_cache_entries']==3530
    assert readback['all_shapes_inputs_hash_verified'] and readback['no_uninvestigated_execution_failure']
    assert not migration['continuation']['failed_sampled_convergence']
    previous=ops.read(ops.PRIOR_OUT/'bundle_manifest.json')
    old_payload=extended(ops.PRIOR_OUT/'payload_attempt002')
    payload=out/'payload';payload.mkdir(exist_ok=False)
    entries,origins,changes={},{},[]
    old_root=previous['remote']+'/dependencies/'
    new_root=ops.REMOTE+'/dependencies/'
    def add(name,source,relocate=False):
        assert name not in entries
        data=source.read_bytes();original=ops.sha(source)
        if relocate:
            data=relocated(data,old_root,new_root)
            assert data!=source.read_bytes()
            changes.append(dict(path=name,old_sha256=original,normalized_ast_equal=True,
                                substitution=[old_root,new_root]))
        target=payload/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(data)
        entries[name]=ops.sha(target)
        origins[name]=dict(source=str(source),sha256=original)
    for name,digest in previous['files'].items():
        if not name.startswith(('dependencies/','modes/')):continue
        source=old_payload/name
        assert ops.sha(source)==digest,name
        change=name in (
            'dependencies/system_realism_nominal_qualification_20261019_v5/code/audit.py',
            'dependencies/system_realism_stage2_gpu_pilot_20261019_v2/code/pilot.py',
            'modes/code/mode_run.py')
        add(name,source,change)
    assert len(changes)==3
    for path in (snapshot/'output').rglob('*'):
        if path.is_file():
            if path.name=='response.npz':
                assert ops.sha(path)==readback['mode_npz_sha256'][path.parent.name]
            add('output/'+path.relative_to(snapshot/'output').as_posix(),path)
    add('provenance/previous_mode_readback.json',snapshot/'mode_readback.json')
    add('provenance/previous_migration_readback.json',snapshot/'migration_readback.json')
    add('provenance/previous_collection.json',snapshot.parent/'collection.json')
    assert ops.sha(ops.PRIOR/'driver.py')==previous['files']['code/driver.py']
    add('code/driver.py',ops.PRIOR/'driver.py')
    add('code/remote_batch.sbatch',ops.HERE/'remote_batch.sbatch')
    add('code/migration_config.json',ops.HERE/'config.json')
    selects=migration['migration_control']['original_cache_controls']
    plan=dict(seed_groups=106,seed_cache=3530,
        unchanged_config_sha256=previous['plan']['unchanged_config_sha256'],
        additional_mode_controls=[dict(group=row['group'],cache_key=row['cache_key']) for row in selects],
        closure_max_relative=1e-9,source_versions=previous['plan']['source_versions'],
        config_and_inputs_rewritten=False,source_location_changes=changes,
        old_manifest_sha256=previous['plan']['old_manifest_sha256'],
        previous_job='277286',previous_archive_sha256=ops.read(snapshot.parent/'collection.json')['archive_sha256'])
    ops.save(payload/'migration_plan.json',plan)
    entries['migration_plan.json']=ops.sha(payload/'migration_plan.json')
    mutable={'output/progress.json','output/continuation.json'}
    (payload/'package_hashes.sha256').write_bytes(''.join(
        digest+'  '+name+'\n' for name,digest in sorted(entries.items()) if name not in mutable).encode())
    bundle=out/'bundle.tar.gz'
    with tarfile.open(bundle,'x:gz') as archive:
        for path in payload.rglob('*'):
            if path.is_file():archive.add(path,arcname=path.relative_to(payload).as_posix(),recursive=False)
    result=dict(remote=ops.REMOTE,bundle_sha256=ops.sha(bundle),bundle_bytes=bundle.stat().st_size,
        files=entries,origins=origins,plan=plan,source_sha256=ops.sha(Path(__file__)),
        original_scientific_config_unchanged=True,seed_mode_cache_keys_unchanged=True,
        local_helpers={p.name:ops.sha(p) for p in ops.HERE.iterdir() if p.is_file()})
    ops.save(out/'bundle_manifest.json',result)
    print(json.dumps(dict(bundle=str(bundle),bytes=result['bundle_bytes'],files=len(entries),
                         seed_groups=106,seed_cache=3530,location_only_changes=changes)),flush=True)


if __name__=='__main__':main()
