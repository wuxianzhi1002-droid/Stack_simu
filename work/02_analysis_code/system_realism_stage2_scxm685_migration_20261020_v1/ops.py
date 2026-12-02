"""Approved-account operations; immutable inputs, no fallback or automation."""
from pathlib import Path
import argparse
import datetime as dt
import importlib.util
import json
import subprocess
import sys
import tarfile
import probe

HERE, ROOT, OUT, SSH, sha = probe.HERE, probe.ROOT, probe.OUT, probe.SSH, probe.sha
CONFIG = json.loads((HERE/'config.json').read_text(encoding='utf-8'))
REMOTE = CONFIG['remote']
PRIOR = ROOT/'work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1'
PRIOR_OUT = ROOT/'work/04_results_and_datasets'/PRIOR.name


def read(path): return json.loads(path.read_text(encoding='utf-8'))
def save(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False, allow_nan=False)


def query(script, label, timeout=60):
    assert 0 < timeout <= 3600
    OUT.mkdir(exist_ok=True)
    prefix=OUT/(label+'_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    prefix.with_suffix('.sh').write_bytes(script.encode())
    print(label+': started',flush=True)
    try:
        run=subprocess.run(SSH+['bash -s'],input=script.encode(),capture_output=True,timeout=timeout)
        stdout,stderr,rc=run.stdout,run.stderr,run.returncode
    except subprocess.TimeoutExpired as error:
        stdout,stderr,rc=error.stdout or b'',error.stderr or b'','UNKNOWN_TIMEOUT'
    prefix.with_suffix('.stdout').write_bytes(stdout)
    prefix.with_suffix('.stderr').write_bytes(stderr)
    save(prefix.with_suffix('.json'),dict(command=SSH+['bash -s'],returncode=rc,
        source_sha256=sha(Path(__file__)),script_sha256=sha(prefix.with_suffix('.sh')),
        config_sha256=sha(HERE/'config.json'),timestamp=dt.datetime.now().astimezone().isoformat(),python=sys.version))
    print(label,rc,stdout.decode(errors='replace')[-1600:],stderr.decode(errors='replace')[-1200:],flush=True)
    assert rc==0,'UNKNOWN/failed operation retained: '+str(prefix)
    return rc,stdout.decode(errors='replace'),stderr.decode(errors='replace')


def upload_file(source,target,label,timeout=300):
    command=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes',
        '-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=8',str(source),'Paratera-scxm685:'+target]
    run=subprocess.run(command,capture_output=True,timeout=timeout)
    prefix=OUT/(label+'_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    prefix.with_suffix('.stdout').write_bytes(run.stdout)
    prefix.with_suffix('.stderr').write_bytes(run.stderr)
    save(prefix.with_suffix('.json'),dict(command=command,returncode=run.returncode,sha256=sha(source),bytes=source.stat().st_size))
    assert run.returncode==0,'Upload unresolved; inspect before retry'


def setup():
    query(f'''set -e
test "$(id -un)" = scxm685
test -d /data/run01/scxm685
df -P /data/run01/scxm685
test ! -e {REMOTE}
mkdir {REMOTE}
printf '%s\n' "$(date -Is)" > {REMOTE}/ENVIRONMENT_STARTED
set +u
source /etc/profile
module load {CONFIG['module']}
set -u
export CONDA_PKGS_DIRS={REMOTE}/conda_packages
timeout 600s conda create --yes --prefix {REMOTE}/environment python=3.11 pip
''','environment_bootstrap',timeout=680)
    wheels=PRIOR_OUT/'offline_environment_v4/wheels.tar'
    assert sha(wheels)==read(PRIOR_OUT/'offline_environment_v4/upload.json')['sha256']
    upload_file(wheels,REMOTE+'/wheels.tar','offline_wheels_upload',timeout=420)
    rows=read(PRIOR_OUT/'offline_environment_v4/wheel_manifest.json')['files']
    fix=OUT/'offline_fix';fix.mkdir(exist_ok=False)
    (fix/'hashes.sha256').write_bytes(''.join(row['sha256']+'  offline_v4/wheels/'+row['filename']+'\n' for row in rows).encode())
    (fix/'requirements.lock').write_bytes(''.join(row['package']+'=='+row['version']+'\n' for row in rows).encode())
    bootstrap_wheel=PRIOR_OUT/'legacy_import_finish_v6/setuptools-80.9.0-py3-none-any.whl'
    assert sha(bootstrap_wheel)==read(PRIOR_OUT/'legacy_import_finish_v6/upload.json')['sha256']
    archive=OUT/'offline_fix.tar'
    with tarfile.open(archive,'x') as tar:
        for name in ['hashes.sha256','requirements.lock']:
            tar.add(fix/name,arcname='offline_fix/'+name,recursive=False)
        tar.add(bootstrap_wheel,arcname='offline_fix/'+bootstrap_wheel.name,recursive=False)
    upload_file(archive,REMOTE+'/offline_fix.tar','offline_fix_upload')
    query(f'''set -e
test "$(id -un)" = scxm685
cd {REMOTE}
test ! -e ENVIRONMENT_READY
printf '%s  wheels.tar\n' '{sha(wheels)}' | sha256sum -c -
printf '%s  offline_fix.tar\n' '{sha(archive)}' | sha256sum -c -
tar -xf wheels.tar --keep-old-files
tar -xf offline_fix.tar --keep-old-files
sha256sum -c offline_fix/hashes.sha256
printf '%s  offline_fix/{bootstrap_wheel.name}\n' '{sha(bootstrap_wheel)}' | sha256sum -c -
set +u
source /etc/profile
module load cuda/12.8
set -u
timeout 500s environment/bin/python -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links offline_v4/wheels -r offline_fix/requirements.lock
environment/bin/python -m pip install --no-index --no-deps offline_fix/{bootstrap_wheel.name}
environment/bin/python -m pip check
environment/bin/python -c 'import pkg_resources,numpy,scipy,cupy,cufinufft,finufft,tmm,prysm,numba,pandas,matplotlib; print("IMPORTS_ONLY_OK",numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__)'
environment/bin/python -m pip freeze > environment.freeze.txt
printf '%s\n' "$(date -Is)" > ENVIRONMENT_READY
cat environment.freeze.txt
''','offline_environment_install',timeout=650)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['setup'])
    globals()[parser.parse_args().action]()


if __name__=='__main__':main()
