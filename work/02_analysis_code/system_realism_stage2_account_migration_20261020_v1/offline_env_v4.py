"""Finish offline environment without depending on old-account transport.

Reuse the 22 hash-verified official wheels. Build the same pinned pure-Python
prysm version from its official, SHA-verified sdist; no physical model is run.
The old SFTP timeout and exec failure remain preserved in v2/v3 artifacts.
"""
from pathlib import Path
import json
import subprocess
import tarfile
import urllib.request
import ops
import offline_env_v2 as v2

TARGET=ops.OUT/'offline_environment_v4'


def main():
    TARGET.mkdir(exist_ok=False);(TARGET/'built_wheels').mkdir()
    rows=[];sources={}
    for name,version in v2.PINS.items():
        metadata=json.loads((v2.TARGET/'metadata'/(name+'.json')).read_text(encoding='utf-8'))
        found=[p for p in (v2.TARGET/'wheels').iterdir() if p.name in {r['filename'] for r in metadata['urls']}]
        assert len(found)==1
        source=found[0];record=next(r for r in metadata['urls'] if r['filename']==source.name)
        assert ops.sha(source)==record['digests']['sha256']
        rows.append(dict(package=name,version=version,filename=source.name,sha256=ops.sha(source),source_url=record['url']))
        sources[source.name]=source
    with urllib.request.urlopen('https://pypi.org/pypi/prysm/0.21.1/json',timeout=25) as response:metadata=json.load(response)
    ops.save(TARGET/'prysm_official_metadata.json',metadata)
    source_info=next(row for row in metadata['urls'] if row['packagetype']=='sdist')
    source=TARGET/source_info['filename']
    with urllib.request.urlopen(source_info['url'],timeout=30) as response,source.open('xb') as stream:stream.write(response.read())
    assert ops.sha(source)==source_info['digests']['sha256']
    import sys
    command=[sys.executable,'-m','pip','wheel','--no-deps','--no-build-isolation','--no-cache-dir','--wheel-dir',str(TARGET/'built_wheels'),str(source)]
    run=subprocess.run(command,capture_output=True,timeout=90)
    (TARGET/'wheel_build.stdout').write_bytes(run.stdout);(TARGET/'wheel_build.stderr').write_bytes(run.stderr)
    ops.save(TARGET/'wheel_build.json',dict(command=command,returncode=run.returncode,source_sha256=ops.sha(source)))
    assert run.returncode==0, run.stderr.decode(errors='replace')[-1000:]
    wheels=list((TARGET/'built_wheels').glob('*.whl'));assert len(wheels)==1
    wheel=wheels[0];assert wheel.name.endswith('-none-any.whl'), 'Never transfer a Windows binary as a Linux wheel'
    rows.append(dict(package='prysm',version='0.21.1',filename=wheel.name,sha256=ops.sha(wheel),
                     source_url=source_info['url'],sdist_sha256=ops.sha(source),pure_python_local_build=True))
    sources[wheel.name]=wheel
    print('ALL_23_OFFLINE_ARTIFACTS_VERIFIED',flush=True)
    (TARGET/'requirements.lock').write_text(''.join(r['package']+'=='+r['version']+'\n' for r in rows),encoding='utf-8')
    (TARGET/'wheel_hashes.sha256').write_text(''.join(r['sha256']+'  wheels/'+r['filename']+'\n' for r in rows),encoding='utf-8')
    ops.save(TARGET/'wheel_manifest.json',dict(files=rows,source_sha256=ops.sha(Path(__file__)),
              prysm_same_version_but_new_pure_python_wheel_build=True,scientific_GPU_replay_still_required=True))
    bundle=TARGET/'wheels.tar'
    with tarfile.open(bundle,'x') as archive:
        for row in rows:archive.add(sources[row['filename']],arcname='offline_v4/wheels/'+row['filename'],recursive=False)
        for name in ['requirements.lock','wheel_hashes.sha256','wheel_manifest.json']:
            archive.add(TARGET/name,arcname='offline_v4/'+name,recursive=False)
    command=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
             '-o','ConnectTimeout=8',str(bundle),'Paratera-scvk030:'+ops.REMOTE+'/wheels_v4.tar']
    print('UPLOADING '+str(bundle.stat().st_size),flush=True)
    run=subprocess.run(command,capture_output=True,timeout=300)
    (TARGET/'upload.stdout').write_bytes(run.stdout);(TARGET/'upload.stderr').write_bytes(run.stderr)
    ops.save(TARGET/'upload.json',dict(command=command,returncode=run.returncode,sha256=ops.sha(bundle),bytes=bundle.stat().st_size))
    assert run.returncode==0,'Unknown upload: reconcile before retry'
    body=f'''set -euo pipefail
test "$(id -un)" = scvk030
cd {ops.REMOTE}
test ! -e ENVIRONMENT_READY
test ! -e ENVIRONMENT_ATTEMPT004
printf '%s\n' "$(date -Is)" > ENVIRONMENT_ATTEMPT004
printf '%s  wheels_v4.tar\n' '{ops.sha(bundle)}' | sha256sum -c -
tar -xf wheels_v4.tar --keep-old-files
cd offline_v4
sha256sum -c wheel_hashes.sha256
set +u
source /etc/profile
module load cuda/12.8
set -u
timeout 500s {ops.REMOTE}/environment/bin/python -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links wheels -r requirements.lock
{ops.REMOTE}/environment/bin/python -m pip check
{ops.REMOTE}/environment/bin/python -m pip freeze > {ops.REMOTE}/environment.freeze.txt
{ops.REMOTE}/environment/bin/python -c 'import numpy,scipy,cupy,cufinufft,finufft,tmm,prysm,numba,pandas,matplotlib; print("IMPORT_ONLY_OK",numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__)'
printf '%s\n' "$(date -Is)" > {ops.REMOTE}/ENVIRONMENT_READY
cat {ops.REMOTE}/environment.freeze.txt
'''
    ops.query(body,'offline_environment_install_v4',timeout=600)


if __name__=='__main__':main()
