"""Versioned new-account operations, durable receipts, one GPU, no timers."""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import shlex
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'work/04_results_and_datasets' / HERE.name
REMOTE = '/data/run01/scvk030/' + HERE.name
SSH = ['ssh', '-T', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
       '-o', 'StrictHostKeyChecking=yes', '-o', 'PreferredAuthentications=publickey',
       '-o', 'PasswordAuthentication=no', '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=5',
       '-o', 'ServerAliveCountMax=2', 'Paratera-scvk030']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(obj, stream, indent=2, ensure_ascii=False, allow_nan=False)


def query(script, label, timeout=60, allow_failure=False):
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    prefix = OUT / (label + '_' + stamp)
    prefix.with_suffix('.sh').write_text(script, encoding='utf-8')
    command = SSH + ['bash -s']
    print(label + ': started', flush=True)
    try:
        result = subprocess.run(command, input=script.encode(), capture_output=True, timeout=timeout)
        stdout, stderr, rc = result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired as error:
        stdout, stderr, rc = error.stdout or b'', error.stderr or b'', 'UNKNOWN_TIMEOUT'
    prefix.with_suffix('.stdout').write_bytes(stdout)
    prefix.with_suffix('.stderr').write_bytes(stderr)
    save(prefix.with_suffix('.json'), dict(command=command, returncode=rc, source_sha256=sha(Path(__file__)),
         script_sha256=sha(prefix.with_suffix('.sh')), local_time=datetime.datetime.now().astimezone().isoformat(),
         working_directory=str(ROOT), python=sys.version, output_prefix=str(prefix)))
    print(label, rc, stdout.decode(errors='replace')[-2200:], stderr.decode(errors='replace')[-1800:], flush=True)
    if rc != 0 and not allow_failure:
        raise RuntimeError('Failed/unknown operation; preserve logs and reconcile before retry: ' + str(prefix))
    return rc, stdout.decode(errors='replace'), stderr.decode(errors='replace')


def environment():
    script = (HERE / 'install_env.sh').read_text().replace('@REMOTE@', REMOTE)
    query(script, 'install_environment', timeout=1200)


def upload():
    manifest = json.loads((OUT / 'bundle_manifest.json').read_text(encoding='utf-8'))
    bundle = OUT / 'bundle.tar.gz'
    assert sha(bundle) == manifest['bundle_sha256']
    _, result, _ = query(f'set -e\ntest "$(id -un)" = scvk030\nif test -f {REMOTE}/PACKAGE_READY; then printf READY; elif test -e {REMOTE}/bundle.tar.gz; then printf INCOMPLETE; else printf ENV_ONLY; fi\n', 'package_probe')
    if result.strip() == 'READY':
        query(f'set -e\ncd {REMOTE}\nsha256sum -c package_hashes.sha256\n', 'package_recheck', timeout=120)
        return
    assert result.strip() == 'ENV_ONLY', 'Incomplete upload: inspect before another operation'
    command = ['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
               '-o', 'StrictHostKeyChecking=yes', '-o', 'ConnectTimeout=8', str(bundle),
               'Paratera-scvk030:' + REMOTE + '/bundle.tar.gz']
    run = subprocess.run(command, capture_output=True, timeout=240)
    (OUT/'upload.stdout').write_bytes(run.stdout); (OUT/'upload.stderr').write_bytes(run.stderr)
    save(OUT/'upload.json', dict(command=command, returncode=run.returncode, bundle_sha256=sha(bundle)))
    assert run.returncode == 0, 'Unknown/failed upload; no submission'
    script = f'''set -euo pipefail
cd {REMOTE}
test ! -e PACKAGE_READY
printf '%s  bundle.tar.gz\n' '{sha(bundle)}' | sha256sum -c -
tar -xzf bundle.tar.gz --keep-old-files
sha256sum -c package_hashes.sha256
printf '%s\n' '{sha(OUT/'bundle_manifest.json')}' > PACKAGE_READY
'''
    query(script, 'unpack_and_hash', timeout=180)


def submit(receipt):
    assert receipt.resolve().parent == OUT.resolve() and not receipt.exists(), 'Receipt exists: status/reconcile only'
    assert (OUT / 'bundle_manifest.json').is_file()
    script = f'''set -euo pipefail
test "$(id -un)" = scvk030
timeout 15s scontrol ping
active=$(timeout 15s squeue -u scvk030 -h -o '%i|%j|%T')
printf '%s\n' "$active"
test -z "$active"
cd {REMOTE}
test -f PACKAGE_READY
test -f ENVIRONMENT_READY
sha256sum -c package_hashes.sha256
timeout 20s sbatch --test-only -p gpu -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch.sbatch
'''
    query(script, 'submission_precheck', timeout=160)
    save(receipt, dict(status='SUBMITTING_UNKNOWN', remote=REMOTE, partition='gpu', gpus=1, cpus=8,
         time_limit='01:00:00', bundle_manifest_sha256=sha(OUT/'bundle_manifest.json')))
    script = f'''set -euo pipefail
cd {REMOTE}
exec 9>submission.lock
flock -n 9
test ! -e submission_001.started
active=$(timeout 15s squeue -u scvk030 -h -o '%i|%j|%T')
test -z "$active"
printf '%s\n' SUBMITTING_UNKNOWN > submission_001.started
job=$(sbatch --parsable -p gpu -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch.sbatch)
printf '%s\n' "$job" > submission_001.jobid
printf 'SUBMITTED_JOB=%s\n' "$job"
'''
    _, raw, _ = query(script, 'unique_submit', timeout=80)
    values = [row.split('=',1)[1].split(';')[0] for row in raw.splitlines() if row.startswith('SUBMITTED_JOB=')]
    assert len(values)==1 and values[0].isdigit(), 'Unknown sbatch response: use remote receipt, never blindly repeat'
    state = json.loads(receipt.read_text(encoding='utf-8'))
    state.update(status='SUBMITTED', job_id=values[0])
    temporary = receipt.with_suffix('.confirmed.json')
    save(temporary, state)
    temporary.replace(receipt)
    print(json.dumps(state), flush=True)


def status(receipt):
    state = json.loads(receipt.read_text(encoding='utf-8'))
    assert state['remote'] == REMOTE
    job = state.get('job_id')
    if not job:
        query(f'cd {REMOTE}\ncat submission_001.jobid\n', 'reconcile_receipt')
        return
    assert str(job).isdigit()
    query(f'''set -euo pipefail
date -Is
hostname
timeout 15s sacct -X -j {job} -n -P -o JobID,State,ExitCode,Elapsed,Start,End,NodeList
timeout 15s squeue -j {job} -h -o '%i|%P|%j|%T|%M|%R'
cd {REMOTE}
for path in output/migration_control_{job}.json output/continuation.json output/progress.json; do
 if test -f "$path"; then printf '\nFILE %s\n' "$path"; cat "$path"; fi
done
if test -f stage2_migrate_{job}.err; then tail -n 25 stage2_migrate_{job}.err; fi
''', 'job_status', timeout=70)


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['environment','upload','submit','status'])
    ap.add_argument('--receipt', type=Path, default=OUT/'submission_001.json')
    args=ap.parse_args()
    {'environment':environment, 'upload':upload, 'submit':lambda:submit(args.receipt),
     'status':lambda:status(args.receipt)}[args.action]()
