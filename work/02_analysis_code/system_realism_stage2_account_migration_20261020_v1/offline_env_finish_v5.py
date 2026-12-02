"""Independent LF-manifest repair; reuse already-uploaded verified artifacts."""
from pathlib import Path
import json
import subprocess
import tarfile
import ops


def main():
    previous=ops.OUT/'offline_environment_v4'
    target=ops.OUT/'offline_environment_finish_v5';target.mkdir(exist_ok=False)
    manifest=json.loads((previous/'wheel_manifest.json').read_text(encoding='utf-8'))
    rows=manifest['files'];assert len(rows)==23
    hashes=''.join(r['sha256']+'  offline_v4/wheels/'+r['filename']+'\n' for r in rows).encode()
    lock=''.join(r['package']+'=='+r['version']+'\n' for r in rows).encode()
    assert b'\r' not in hashes and b'\r' not in lock
    (target/'wheel_hashes_lf.sha256').write_bytes(hashes)
    (target/'requirements.lock').write_bytes(lock)
    ops.save(target/'repair.json',dict(reason='Windows CRLF became a filename suffix in Linux sha256sum; no wheel mismatch established',
        wheel_manifest_sha256=ops.sha(previous/'wheel_manifest.json'),source_sha256=ops.sha(Path(__file__)),
        original_v4_manifest_and_artifacts_preserved=True))
    bundle=target/'manifest_fix.tar'
    with tarfile.open(bundle,'x') as archive:
        for name in ['wheel_hashes_lf.sha256','requirements.lock','repair.json']:
            archive.add(target/name,arcname='offline_fix_v5/'+name,recursive=False)
    command=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
             '-o','ConnectTimeout=8',str(bundle),'Paratera-scvk030:'+ops.REMOTE+'/manifest_fix_v5.tar']
    run=subprocess.run(command,capture_output=True,timeout=60)
    (target/'upload.stdout').write_bytes(run.stdout);(target/'upload.stderr').write_bytes(run.stderr)
    ops.save(target/'upload.json',dict(command=command,returncode=run.returncode,sha256=ops.sha(bundle)))
    assert run.returncode==0
    body=f'''set -euo pipefail
test "$(id -un)" = scvk030
cd {ops.REMOTE}
test ! -e ENVIRONMENT_READY
test -f ENVIRONMENT_ATTEMPT004
test ! -e ENVIRONMENT_ATTEMPT005
printf '%s\n' "$(date -Is)" > ENVIRONMENT_ATTEMPT005
printf '%s  manifest_fix_v5.tar\n' '{ops.sha(bundle)}' | sha256sum -c -
tar -xf manifest_fix_v5.tar --keep-old-files
sha256sum -c offline_fix_v5/wheel_hashes_lf.sha256
set +u
source /etc/profile
module load cuda/12.8
set -u
timeout 500s {ops.REMOTE}/environment/bin/python -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links offline_v4/wheels -r offline_fix_v5/requirements.lock
{ops.REMOTE}/environment/bin/python -m pip check
{ops.REMOTE}/environment/bin/python -m pip freeze > {ops.REMOTE}/environment.freeze.txt
{ops.REMOTE}/environment/bin/python -c 'import numpy,scipy,cupy,cufinufft,finufft,tmm,prysm,numba,pandas,matplotlib; print("IMPORT_ONLY_OK",numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__)'
printf '%s\n' "$(date -Is)" > {ops.REMOTE}/ENVIRONMENT_READY
cat {ops.REMOTE}/environment.freeze.txt
'''
    ops.query(body,'offline_environment_finish_v5',timeout=600)


if __name__=='__main__':main()
