"""Independent environment-download repair; pin old versions, install offline.

Official PyPI JSON provides each wheel SHA256. Download on the local machine,
then copy one explicit allowlisted archive to the new account. The original
slow/timed-out installation and all partial files are preserved.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import subprocess
import tarfile
import time
import urllib.request
import ops

PINS={
 'numpy':'1.26.4','scipy':'1.17.1','cupy-cuda12x':'13.6.0','cufinufft':'2.5.1','finufft':'2.5.1',
 'llvmlite':'0.50.0','numba':'0.68.0','pandas':'2.3.3','matplotlib':'3.11.1','tmm':'0.2.0',
 'threadpoolctl':'3.7.0','fastrlock':'0.8.3','contourpy':'1.3.3','cycler':'0.12.1',
 'fonttools':'4.63.0','kiwisolver':'1.5.0','pillow':'12.3.0','pyparsing':'3.3.2',
 'python-dateutil':'2.9.0.post0','pytz':'2026.3.post1','tzdata':'2026.3','six':'1.17.0'}
TARGET=ops.OUT/'offline_environment_v2'


def get_one(item):
    name,version=item
    url=f'https://pypi.org/pypi/{name}/{version}/json'
    with urllib.request.urlopen(url,timeout=25) as response:metadata=json.load(response)
    ops.save(TARGET/'metadata'/(name+'.json'),metadata)
    choices=[]
    for row in metadata['urls']:
        file=row['filename']
        if not file.endswith('.whl'):continue
        platform_ok=('manylinux' in file and 'x86_64' in file) or file.endswith('-none-any.whl')
        python_ok=('-cp311-' in file) or ('-py3-' in file) or ('-py2.py3-' in file)
        if platform_ok and python_ok:choices.append(row)
    assert choices, 'No compatible official Linux cp311 wheel: '+name
    row=sorted(choices,key=lambda x:x['filename'])[0]
    assert row['url'].startswith('https://files.pythonhosted.org/')
    target=TARGET/'wheels'/row['filename']
    started=time.monotonic()
    with urllib.request.urlopen(row['url'],timeout=30) as source,target.open('xb') as output:
        while True:
            part=source.read(1024*1024)
            if not part:break
            output.write(part)
            assert time.monotonic()-started<240, 'Wheel transfer timed out; preserve partial file'
    assert ops.sha(target)==row['digests']['sha256'], 'Official artifact hash mismatch'
    print('VERIFIED_WHEEL '+row['filename']+' '+str(target.stat().st_size),flush=True)
    return dict(package=name,version=version,filename=row['filename'],sha256=ops.sha(target),source_url=row['url'])


def main():
    TARGET.mkdir(exist_ok=False);(TARGET/'metadata').mkdir();(TARGET/'wheels').mkdir()
    with ThreadPoolExecutor(max_workers=4) as executor:rows=list(executor.map(get_one,PINS.items()))
    name='prysm-0.21.1-py2.py3-none-any.whl'
    remote='/vast/scxl838/multi_roi_gpu_20261010_v01/wheels/'+name
    command=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
             '-o','ConnectTimeout=8','Paratera-scxl838:'+remote,str(TARGET/'wheels'/name)]
    result=subprocess.run(command,capture_output=True,timeout=60)
    (TARGET/'prysm_copy.stdout').write_bytes(result.stdout);(TARGET/'prysm_copy.stderr').write_bytes(result.stderr)
    assert result.returncode==0
    previous=ops.SSH[-1]
    try:
        ops.SSH[-1]='Paratera-scxl838'
        _,text,_=ops.query('sha256sum '+remote+'\n','original_prysm_wheel_hash',timeout=30)
    finally:ops.SSH[-1]=previous
    assert ops.sha(TARGET/'wheels'/name)==text.split()[0]
    rows.append(dict(package='prysm',version='0.21.1',filename=name,sha256=ops.sha(TARGET/'wheels'/name),
                     source_url='original_account_frozen_wheel:'+remote))
    (TARGET/'requirements.lock').write_text(''.join(row['package']+'=='+row['version']+'\n' for row in rows),encoding='utf-8')
    (TARGET/'wheel_hashes.sha256').write_text(''.join(row['sha256']+'  wheels/'+row['filename']+'\n' for row in rows),encoding='utf-8')
    ops.save(TARGET/'wheel_manifest.json',dict(files=rows,source_sha256=ops.sha(Path(__file__)),
              unchanged_python_major_minor='3.11',package_versions_from_original_actual_environment=True))
    bundle=TARGET/'wheels.tar'
    with tarfile.open(bundle,'x') as archive:
        for row in rows:archive.add(TARGET/'wheels'/row['filename'],arcname='offline_v2/wheels/'+row['filename'],recursive=False)
        for name in ['requirements.lock','wheel_hashes.sha256','wheel_manifest.json']:
            archive.add(TARGET/name,arcname='offline_v2/'+name,recursive=False)
    command=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
             '-o','ConnectTimeout=8',str(bundle),'Paratera-scvk030:'+ops.REMOTE+'/wheels_v2.tar']
    result=subprocess.run(command,capture_output=True,timeout=300)
    (TARGET/'upload.stdout').write_bytes(result.stdout);(TARGET/'upload.stderr').write_bytes(result.stderr)
    ops.save(TARGET/'upload.json',dict(command=command,returncode=result.returncode,sha256=ops.sha(bundle),bytes=bundle.stat().st_size))
    assert result.returncode==0,'Unknown/failed upload; reconcile before another installation attempt'
    script=f'''set -euo pipefail
test "$(id -un)" = scvk030
cd {ops.REMOTE}
test ! -e ENVIRONMENT_READY
test ! -e ENVIRONMENT_ATTEMPT002
printf '%s\n' "$(date -Is)" > ENVIRONMENT_ATTEMPT002
printf '%s  wheels_v2.tar\n' '{ops.sha(bundle)}' | sha256sum -c -
tar -xf wheels_v2.tar --keep-old-files
cd offline_v2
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
    ops.query(script,'offline_environment_install_v2',timeout=600)


if __name__=='__main__':main()
