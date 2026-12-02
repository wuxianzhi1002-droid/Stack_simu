"""Derive a direct-cloud runner without altering scientific inputs or exact cache keys."""
from pathlib import Path
import ast
import hashlib
import io
import json
import tarfile
import cloud_ops as ops

PRIOR=ops.ROOT/'work/04_results_and_datasets/system_realism_stage2_scxm685_migration_20261020_v1'

def digest(data):return hashlib.sha256(data).hexdigest()

def main():
    manifest=json.loads((PRIOR/'bundle_manifest.json').read_text(encoding='utf-8'))
    source=PRIOR/'bundle.tar.gz'
    assert ops.sha(source)==manifest['bundle_sha256']
    assert manifest['plan']['seed_groups']==106 and manifest['plan']['seed_cache']==3530
    target=ops.OUT/'cloud_bundle.tar.gz';assert not target.exists()
    old=manifest['remote']+'/dependencies/';new=ops.REMOTE+'/payload/dependencies/'
    paths={'dependencies/system_realism_nominal_qualification_20261019_v5/code/audit.py',
           'dependencies/system_realism_stage2_gpu_pilot_20261019_v2/code/pilot.py','modes/code/mode_run.py'}
    metadata={'code/driver.py','modes/code/mode_run.py',
              'dependencies/system_realism_stage2_gpu_pilot_20261019_v2/code/pilot.py'}
    entries={};changes=[];derived=ops.OUT/'derived_sources';derived.mkdir(exist_ok=False)
    with tarfile.open(source,'r:gz') as before,tarfile.open(target,'x:gz') as after:
        for member in before:
            name=member.name
            assert member.isfile() and not name.startswith('/') and '..' not in Path(name).parts
            data=before.extractfile(member).read()
            if name=='package_hashes.sha256':continue  # Historical path hashes replaced by complete new hashes.
            assert name in manifest['files'] and digest(data)==manifest['files'][name],name
            if name in paths|metadata:
                original=data.decode('utf-8');changed=original
                if name in paths:
                    changed=changed.replace(old,new);assert changed!=original
                if name in metadata:
                    changed=changed.replace('SLURM_JOB_ID','CLOUD_RUN_ID')
                normalized=changed.replace(new,old).replace('CLOUD_RUN_ID','SLURM_JOB_ID')
                assert ast.dump(ast.parse(original),include_attributes=False)==ast.dump(ast.parse(normalized),include_attributes=False)
                data=changed.encode('utf-8')
                saved=derived/name;saved.parent.mkdir(parents=True,exist_ok=True);saved.write_bytes(data)
                changes.append(dict(path=name,before_sha256=manifest['files'][name],after_sha256=digest(data),
                                    normalized_AST_equal=True,path_only=name in paths,execution_id_only=name in metadata))
            entries[name]=digest(data)
            info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o644
            after.addfile(info,io.BytesIO(data))
    assert len(entries)==len(manifest['files'])
    assert len(changes)==4
    result=dict(files=entries,source_bundle_sha256=manifest['bundle_sha256'],
                bundle_sha256=ops.sha(target),bundle_bytes=target.stat().st_size,
                seed_groups=106,seed_cache=3530,derivations=changes,
                unchanged_scientific_config_sha256=manifest['plan']['unchanged_config_sha256'],
                cloud_root=ops.REMOTE+'/payload',scheduler='none',run_id_environment='CLOUD_RUN_ID',
                precision='float64/complex128',scientific_thresholds_unchanged=True,
                fullband_qualified=False,production_release=False)
    ops.save(ops.OUT/'cloud_manifest.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='files'},indent=2),flush=True)

if __name__=='__main__':main()
