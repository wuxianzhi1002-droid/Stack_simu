"""Pin the environment bootstrap tool required by the unchanged legacy prysm.

Setuptools >=82 removed pkg_resources. Restore it via the official 80.9.0
wheel in this new dedicated environment only; do not edit prysm/science code.
"""
from pathlib import Path
import json
import subprocess
import urllib.request
import zipfile
import ops


def main():
    target=ops.OUT/'legacy_import_finish_v6';target.mkdir(exist_ok=False)
    with urllib.request.urlopen('https://pypi.org/pypi/setuptools/80.9.0/json',timeout=25) as response:metadata=json.load(response)
    ops.save(target/'official_metadata.json',metadata)
    row=next(r for r in metadata['urls'] if r['filename'].endswith('-py3-none-any.whl'))
    wheel=target/row['filename']
    with urllib.request.urlopen(row['url'],timeout=30) as response,wheel.open('xb') as output:output.write(response.read())
    assert ops.sha(wheel)==row['digests']['sha256']
    with zipfile.ZipFile(wheel) as z:assert 'pkg_resources/__init__.py' in z.namelist()
    command=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
             '-o','ConnectTimeout=8',str(wheel),'Paratera-scvk030:'+ops.REMOTE+'/'+wheel.name]
    run=subprocess.run(command,capture_output=True,timeout=60)
    (target/'upload.stdout').write_bytes(run.stdout);(target/'upload.stderr').write_bytes(run.stderr)
    ops.save(target/'upload.json',dict(command=command,returncode=run.returncode,sha256=ops.sha(wheel),source_sha256=ops.sha(Path(__file__))))
    assert run.returncode==0
    body=f'''set -euo pipefail
test "$(id -un)" = scvk030
cd {ops.REMOTE}
test ! -e ENVIRONMENT_READY
test ! -e ENVIRONMENT_ATTEMPT006
printf '%s\n' "$(date -Is)" > ENVIRONMENT_ATTEMPT006
printf '%s  {wheel.name}\n' '{ops.sha(wheel)}' | sha256sum -c -
environment/bin/python -m pip install --no-index --no-deps --no-cache-dir {wheel.name}
set +u
source /etc/profile
module load cuda/12.8
set -u
environment/bin/python -m pip check
environment/bin/python -c 'import pkg_resources,numpy,scipy,cupy,cufinufft,finufft,tmm,prysm,numba,pandas,matplotlib; print("IMPORT_ONLY_OK",numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__)'
environment/bin/python -m pip freeze > environment.freeze.txt
printf '%s\n' "$(date -Is)" > ENVIRONMENT_READY
cat environment.freeze.txt
'''
    ops.query(body,'finish_legacy_import_v6',timeout=180)


if __name__=='__main__':main()
