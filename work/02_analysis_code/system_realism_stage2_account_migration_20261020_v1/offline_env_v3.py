"""Reuse verified v2 downloads; fetch the old pure-Python wheel over SSH exec.

SFTP download of the old wheel timed out. Preserve that failure and use a
bounded read-only binary exec channel, with independent remote SHA checking.
"""
from pathlib import Path
import json
import subprocess
import tarfile
import ops
import offline_env_v2 as v2

TARGET=ops.OUT/'offline_environment_v3'


def main():
    TARGET.mkdir(exist_ok=False)
    rows=[];sources={}
    for name,version in v2.PINS.items():
        meta=json.loads((v2.TARGET/'metadata'/(name+'.json')).read_text(encoding='utf-8'))
        candidates=[p for p in (v2.TARGET/'wheels').iterdir() if p.is_file() and p.name in {r['filename'] for r in meta['urls']}]
        assert len(candidates)==1
        source=candidates[0];record=next(row for row in meta['urls'] if row['filename']==source.name)
        assert ops.sha(source)==record['digests']['sha256']
        rows.append(dict(package=name,version=version,filename=source.name,sha256=ops.sha(source),source_url=record['url']))
        sources[source.name]=source
    name='prysm-0.21.1-py2.py3-none-any.whl'
    remote='/vast/scxl838/multi_roi_gpu_20261010_v01/wheels/'+name
    command=ops.SSH[:-1]+['Paratera-scxl838','cat '+remote]
    with (TARGET/name).open('xb') as stream:
        result=subprocess.run(command,stdout=stream,stderr=subprocess.PIPE,timeout=45)
    (TARGET/'prysm_exec.stderr').write_bytes(result.stderr)
    ops.save(TARGET/'prysm_exec.json',dict(command=command,returncode=result.returncode,source_sha256=ops.sha(Path(__file__))))
    assert result.returncode==0
    old=ops.SSH[-1]
    try:
        ops.SSH[-1]='Paratera-scxl838'
        _,raw,_=ops.query('sha256sum '+remote+'\n','original_prysm_exec_hash',timeout=35)
    finally:ops.SSH[-1]=old
    assert ops.sha(TARGET/name)==raw.split()[0]
    rows.append(dict(package='prysm',version='0.21.1',filename=name,sha256=ops.sha(TARGET/name),source_url='original-frozen-wheel:'+remote))
    sources[name]=TARGET/name
    print('ALL_23_OFFLINE_WHEELS_VERIFIED',flush=True)
    (TARGET/'requirements.lock').write_text(''.join(r['package']+'=='+r['version']+'\n' for r in rows),encoding='utf-8')
    (TARGET/'wheel_hashes.sha256').write_text(''.join(r['sha256']+'  wheels/'+r['filename']+'\n' for r in rows),encoding='utf-8')
    ops.save(TARGET/'wheel_manifest.json',dict(files=rows,source_sha256=ops.sha(Path(__file__)),v2_source_sha256=ops.sha(Path(v2.__file__)),
              numpy_and_cuda_versions_unchanged=True,partial_sftp_attempt_preserved=True))
    bundle=TARGET/'wheels.tar'
    with tarfile.open(bundle,'x') as archive:
        for row in rows:archive.add(sources[row['filename']],arcname='offline_v3/wheels/'+row['filename'],recursive=False)
        for file in ['requirements.lock','wheel_hashes.sha256','wheel_manifest.json']:
            archive.add(TARGET/file,arcname='offline_v3/'+file,recursive=False)
    command=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
             '-o','ConnectTimeout=8',str(bundle),'Paratera-scvk030:'+ops.REMOTE+'/wheels_v3.tar']
    print('UPLOADING_OFFLINE_ARCHIVE '+str(bundle.stat().st_size),flush=True)
    try:result=subprocess.run(command,capture_output=True,timeout=300)
    except subprocess.TimeoutExpired as error:
        (TARGET/'upload.partial.stdout').write_bytes(error.stdout or b'');(TARGET/'upload.partial.stderr').write_bytes(error.stderr or b'')
        ops.save(TARGET/'upload_unknown.json',dict(command=command,status='UNKNOWN_TIMEOUT',sha256=ops.sha(bundle)))
        raise
    (TARGET/'upload.stdout').write_bytes(result.stdout);(TARGET/'upload.stderr').write_bytes(result.stderr)
    ops.save(TARGET/'upload.json',dict(command=command,returncode=result.returncode,sha256=ops.sha(bundle),bytes=bundle.stat().st_size))
    assert result.returncode==0
    script=f'''set -euo pipefail
test "$(id -un)" = scvk030
cd {ops.REMOTE}
test ! -e ENVIRONMENT_READY
test ! -e ENVIRONMENT_ATTEMPT003
printf '%s\n' "$(date -Is)" > ENVIRONMENT_ATTEMPT003
printf '%s  wheels_v3.tar\n' '{ops.sha(bundle)}' | sha256sum -c -
tar -xf wheels_v3.tar --keep-old-files
cd offline_v3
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
    ops.query(script,'offline_environment_install_v3',timeout=600)


if __name__=='__main__':main()
