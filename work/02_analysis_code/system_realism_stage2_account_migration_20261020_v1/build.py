"""Build an allowlisted relocation, preserving scientific configurations/cache keys.

Only account-root string literals in three runtime files are changed. Their
ASTs are independently compared after normalizing that location substitution.
No original source or result is overwritten. The resulting payload is saved
locally before upload, together with every source/seed hash and provenance.
"""
from pathlib import Path
import ast
import io
import json
import tarfile
from ops import HERE, ROOT, OUT, REMOTE, sha, save

OLD_ROOT='/data/run01/scxl838/'
NEW_ROOT=REMOTE+'/dependencies/'
STAGE1='system_realism_stage01_20261017_v2'
V5='system_realism_nominal_qualification_20261019_v5'
PILOT='system_realism_stage2_gpu_pilot_20261019_v2'
MODES='system_realism_stage2_modes_run_20261019_v1'
SNAPSHOT=ROOT/'work/04_results_and_datasets'/MODES/'unpacked_20261020_091822_447384'
RUNTIME=['ops.py','build.py','driver.py','remote_batch.sbatch','install_env.sh','test_migration.py','verify_migration.py']


def relocated(data):
    text=data.decode('utf-8')
    changed=text.replace(OLD_ROOT,NEW_ROOT)
    assert ast.dump(ast.parse(text),include_attributes=False)==ast.dump(ast.parse(changed.replace(NEW_ROOT,OLD_ROOT)),include_attributes=False)
    return changed.encode('utf-8')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    assert not (OUT/'bundle_manifest.json').exists(), 'Frozen bundle exists: never rebuild/overwrite it'
    report=json.loads((SNAPSHOT/'mode_readback.json').read_text(encoding='utf-8'))
    assert report['all_shapes_inputs_hash_verified'] and report['no_uninvestigated_execution_failure']
    assert report['mode_cache_entries']==2519 and len(report['groups'])==95
    assert not list((SNAPSHOT/'output').glob('failure_*.json'))
    continuation=json.loads((SNAPSHOT/'output/continuation.json').read_text())
    assert continuation['completed_groups']==95 and not continuation['failed_sampled_convergence']
    payload=OUT/'payload';payload.mkdir(exist_ok=False)
    entries={};origins={};changes=[]

    def add(name, source, change=False):
        assert name not in entries
        data=source.read_bytes()
        original=sha(source)
        if change:
            new=relocated(data)
            changes.append(dict(path=name, original_sha256=original, location_only_ast_equal=True,
                                substitution=[OLD_ROOT,NEW_ROOT]))
            data=new
        target=payload/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(data)
        entries[name]=sha(target)
        origins[name]=dict(path=str(source.relative_to(ROOT)),sha256=original)

    stage_manifest=json.loads((ROOT/'work/04_results_and_datasets'/STAGE1/'deployment_manifest.json').read_text())
    frozen=ROOT/'work/04_results_and_datasets/system_realism_stage01_20261017_v1/frozen_snapshot'
    for name,digest in stage_manifest['files'].items():
        if name.startswith('frozen_snapshot/'):
            source=frozen/name[len('frozen_snapshot/'):]
            assert sha(source)==digest, 'Frozen snapshot differs: '+name
            add('dependencies/'+STAGE1+'/'+name,source)
    for version in [V5,PILOT,MODES]:
        old_results=ROOT/'work/04_results_and_datasets'/version
        manifest=json.loads((old_results/'deployment_manifest.json').read_text())
        for name,digest in manifest['files'].items():
            if name in manifest.get('local_origins',{}):
                source=ROOT/manifest['local_origins'][name].replace('\\','/')
            else:
                source=ROOT/'work/02_analysis_code'/version/Path(name).name
            assert sha(source)==digest, 'Original deployed file differs: '+str(source)
            prefix='modes' if version==MODES else 'dependencies/'+version
            change=(version,name) in [(V5,'code/audit.py'),(PILOT,'code/pilot.py'),(MODES,'code/mode_run.py')]
            add(prefix+'/'+name,source,change=change)
    pilot_ref=ROOT/'work/04_results_and_datasets'/PILOT/'unpacked_20261019_192725/output/interior_A_200nm.npz'
    add('dependencies/'+PILOT+'/output/interior_A_200nm.npz',pilot_ref)
    for path in (SNAPSHOT/'output').rglob('*'):
        if path.is_file():
            if path.name=='response.npz':
                assert sha(path)==report['mode_npz_sha256'][path.parent.name]
            add('output/'+path.relative_to(SNAPSHOT/'output').as_posix(),path)
    add('provenance/old_mode_readback.json',SNAPSHOT/'mode_readback.json')
    add('provenance/old_submission_chunk_004.json',ROOT/'work/04_results_and_datasets'/MODES/'submission_chunk_004.json')
    for name in RUNTIME:add('code/'+name,HERE/name)
    selects=[]
    for label,pol in [('interior_A_f203.2_D1_400nm_q7',0),('zero_tilt_f203.2_D1_600nm_q5',1)]:
        group=json.loads((SNAPSHOT/'output/groups'/(label+'.json')).read_text())
        mode=next(row for row in group['modes'] if row['polarization']==pol)
        selects.append(dict(group=label,cache_key=mode['cache_key']))
    plan=dict(seed_groups=95,seed_cache=2519,unchanged_config_sha256=sha(ROOT/'work/02_analysis_code'/MODES/'config.json'),
              additional_mode_controls=selects,closure_max_relative=1e-9,source_versions=[STAGE1,V5,PILOT,MODES],
              config_and_inputs_rewritten=False,source_location_changes=changes,
              old_manifest_sha256=sha(ROOT/'work/04_results_and_datasets'/MODES/'deployment_manifest.json'))
    save(payload/'migration_plan.json',plan);entries['migration_plan.json']=sha(payload/'migration_plan.json')
    mutable={'output/progress.json','output/continuation.json'}
    static={name:digest for name,digest in entries.items() if name not in mutable}
    (payload/'package_hashes.sha256').write_bytes(''.join(h+'  '+n+'\n' for n,h in sorted(static.items())).encode())
    bundle=OUT/'bundle.tar.gz'
    with tarfile.open(bundle,'x:gz') as archive:
        for path in payload.rglob('*'):
            if path.is_file():archive.add(path,arcname=path.relative_to(payload).as_posix(),recursive=False)
    result=dict(version=HERE.name,remote=REMOTE,bundle_sha256=sha(bundle),bundle_bytes=bundle.stat().st_size,
                files=entries,local_origins=origins,plan=plan,mutable_seed_state_only=sorted(mutable),
                original_local_sources_unchanged=all(sha(ROOT/value['path'])==value['sha256'] for value in origins.values()))
    assert result['original_local_sources_unchanged']
    save(OUT/'bundle_manifest.json',result)
    print(json.dumps(dict(bundle=str(bundle),bytes=result['bundle_bytes'],files=len(entries),
                          groups=95,modes=2519,location_only_changes=changes)),flush=True)


if __name__=='__main__':main()
