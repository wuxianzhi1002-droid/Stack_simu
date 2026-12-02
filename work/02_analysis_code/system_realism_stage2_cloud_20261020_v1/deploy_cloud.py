"""Explicit allowlist sync, then one bounded background environment setup (not science)."""
from pathlib import Path
import json
import cloud_ops as ops

def main():
    prior=ops.ROOT/'work/04_results_and_datasets/system_realism_stage2_scxm685_migration_20261020_v1'
    old=ops.ROOT/'work/04_results_and_datasets/system_realism_stage2_account_migration_20261020_v1'
    artifacts=json.loads((ops.OUT/'environment_artifacts/artifacts.json').read_text())
    core=json.loads((prior/'python_offline_v1/manifest.json').read_text())
    explicit='@EXPLICIT\n'+''.join('file://'+ops.REMOTE+'/bootstrap/python_packages/'+row['fn']+'\n'
                                 for row in core['packages'] if row['name']!='setuptools')
    (ops.OUT/'python_explicit.txt').write_bytes(explicit.encode())
    files=[(ops.OUT/'cloud_bundle.tar.gz','cloud_bundle.tar.gz'),(ops.OUT/'cloud_manifest.json','cloud_manifest.json'),
           (prior/'python_offline_v1/python_packages.tar','python_packages.tar'),
           (old/'offline_environment_v4/wheels.tar','wheels.tar'),
           (old/'legacy_import_finish_v6/setuptools-80.9.0-py3-none-any.whl','setuptools-80.9.0-py3-none-any.whl'),
           (prior/'node_environment_v3/requirements.lock','requirements.lock'),
           (ops.OUT/'python_explicit.txt','python_explicit.txt')]
    for row in artifacts['files']:
        path=ops.OUT/'environment_artifacts'/row['filename'];assert ops.sha(path)==row['sha256']
        files.append((path,path.name))
    for name in ['bootstrap_cloud.sh','configure_cuda_layout.py','verify_and_unpack.py','cpu_gpu_control.py','cloud_entry.py']:
        files.append((ops.HERE/name,name))
    # Syntax validation only; no model or numerical library is executed locally.
    import ast
    for path,name in files:
        if name.endswith('.py'):ast.parse(path.read_text(encoding='utf-8'))
    hashes={name:ops.sha(path) for path,name in files}
    (ops.OUT/'transfer_hashes.sha256').write_bytes(''.join(digest+'  '+name+'\n' for name,digest in hashes.items()).encode())
    ops.save(ops.OUT/'transfer_manifest.json',dict(files=hashes,bytes=sum(p.stat().st_size for p,n in files),
             root=ops.REMOTE,host=ops.HOST,seed_groups=106,seed_cache=3530))
    staged={'cloud_bundle.tar.gz','python_packages.tar','wheels.tar'}
    for path,name in files:
        if name in staged:
            print(ops.query('confirm_staged_archive',f"cd {ops.REMOTE}; printf '%s  %s\\n' '{hashes[name]}' '{name}' | sha256sum -c -"))
        else:ops.upload(path,name)
    ops.upload(ops.OUT/'transfer_hashes.sha256','transfer_hashes.sha256')
    print(ops.query('bootstrap_unique_start',f'''set -eu
cd {ops.REMOTE}
test ! -e ENVIRONMENT_STARTED
test ! -e bootstrap.pid
sha256sum -c transfer_hashes.sha256
bash -n bootstrap_cloud.sh
nohup timeout -k 10s 1200s bash bootstrap_cloud.sh > bootstrap.stdout 2> bootstrap.stderr < /dev/null &
pid=$!
printf '%s\\n' "$pid" > bootstrap.pid
ps -p "$pid" -o pid,ppid,etime,comm
'''))

if __name__=='__main__':main()
