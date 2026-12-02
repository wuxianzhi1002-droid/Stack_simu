"""Versioned deployment and unique submission on the actual scxm685 cluster."""
import argparse
import datetime
import json
import subprocess
import tarfile
from build import HERE, OUT, REMOTE, SSH, ALIAS, sha, save
from preflight import query


def deploy():
    seen = query(f'test "$(whoami)" = scxm685 && test -w /data/run01/scxm685 && '
                 f'if test -e {REMOTE}; then echo EXISTS; else echo ABSENT; fi', 'target_probe')
    if seen.strip() != 'ABSENT':
        raise RuntimeError('Target exists: reconcile rather than overwrite')
    query(f'mkdir {REMOTE}', 'target_mkdir')
    bundle = OUT / 'deployment_02.tar'
    with (OUT / 'upload.stdout').open('xb') as stdout, (OUT / 'upload.stderr').open('xb') as stderr:
        result = subprocess.run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
                                 '-o', 'ConnectTimeout=8', str(bundle), ALIAS + ':' + REMOTE + '/deployment.tar'],
                                stdout=stdout, stderr=stderr, timeout=300)
    save(OUT / 'upload.json', {'returncode': result.returncode, 'bundle_sha256': sha(bundle)})
    if result.returncode:
        raise RuntimeError('Upload failed: do not submit')
    query(f'cd {REMOTE} && echo "{sha(bundle)}  deployment.tar" | sha256sum -c - && '
          'tar -xf deployment.tar && sha256sum -c code.sha256 && sha256sum -c smoke_data.sha256 && '
          'sha256sum -c offline_wheels.sha256', 'deployment_hashes', 90)


def install():
    with (OUT / 'environment_install.stdout').open('xb') as stdout, (OUT / 'environment_install.stderr').open('xb') as stderr:
        result = subprocess.run(SSH + [ALIAS, f'bash {REMOTE}/code/install_env.sh {REMOTE}'],
                                stdout=stdout, stderr=stderr, timeout=600)
    save(OUT / 'environment_install.json', {'returncode': result.returncode, 'remote': REMOTE,
                                          'numerical_work_executed': False})
    if result.returncode:
        raise RuntimeError('Environment failure; preserve and repair in a new version')
    query(f'cd {REMOTE} && test -f ENVIRONMENT_READY && cat environment.txt && sha256sum -c environment.sha256',
          'environment_ready')


def submit():
    receipt = OUT / 'smoke_submission.json'
    if receipt.exists():
        raise RuntimeError('Existing submission/UNKNOWN receipt: reconcile, never blindly retry')
    active = query('source /etc/profile; timeout 10s squeue -u scxm685 -h -o "%i|%j|%T"', 'active_pre_submit')
    if active.strip():
        raise RuntimeError('Other live account job: no duplicate science allocation')
    query(f'cd {REMOTE} && test -f ENVIRONMENT_READY && sha256sum -c code.sha256 && '
          'sha256sum -c smoke_data.sha256 && sha256sum -c environment.sha256', 'final_hashes', 60)
    query(f'source /etc/profile; cd {REMOTE} && timeout 15s sbatch --test-only code/remote_batch.sbatch', 'exact_test_only')
    state = {'status': 'SUBMITTING_UNKNOWN', 'alias': ALIAS, 'remote': REMOTE, 'partition': 'gpu_5090',
             'account': 'scxm685', 'cpus': 8, 'gpus': 1, 'time_limit': '01:00:00', 'mode': 'smoke',
             'entry': 'code/remote_batch.sbatch', 'code_checksums_sha256': sha(OUT / 'code.sha256'),
             'submission_record_created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'local_wait_origin_utc': '2026-10-20T07:56:00+00:00',
             'local_wait_limit_seconds': 3600, 'local_wait_deadline_utc': '2026-10-20T08:56:00+00:00',
             'no_automatic_cancel_or_retry': True}
    save(receipt, state)
    raw = query(f'source /etc/profile; cd {REMOTE} && test ! -e smoke_submit_receipt.txt && '
                'set -o pipefail && sbatch --parsable code/remote_batch.sbatch | tee smoke_submit_receipt.txt', 'real_submit')
    job = raw.strip().split(';')[0]
    if not job.isdigit():
        raise RuntimeError('UNKNOWN submit response; reconcile remote receipt before any retry')
    state.update(status='SUBMITTED', job_id=job)
    receipt.write_text(json.dumps(state, indent=2), encoding='utf-8')
    print(json.dumps(state), flush=True)


def status():
    state = json.loads((OUT / 'smoke_submission.json').read_text())
    job = state['job_id']
    query(f'source /etc/profile; timeout 12s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed; '
          f'timeout 10s squeue -j {job} -o "%i|%T|%r"; cd {REMOTE}; '
          f'if test -f commercial_{job}.out; then tail -c 5000 commercial_{job}.out commercial_{job}.err; fi', 'status')


def collect():
    state = json.loads((OUT / 'smoke_submission.json').read_text())
    job = state['job_id']
    raw = query(f'source /etc/profile; timeout 10s sacct -X -j {job} -n -P -o JobID,State,ExitCode', 'collect_terminal')
    rows = [row.split('|') for row in raw.splitlines() if row.startswith(job + '|')]
    if len(rows) != 1 or rows[0][1] not in ('COMPLETED', 'FAILED', 'TIMEOUT', 'OUT_OF_MEMORY', 'CANCELLED', 'NODE_FAIL'):
        raise RuntimeError('No confirmed terminal state; do not collect as success')
    archive = OUT / f'smoke_job_{job}.tar.gz'
    with archive.open('xb') as stdout, (OUT / f'smoke_job_{job}.stderr').open('xb') as stderr:
        result = subprocess.run(SSH + [ALIAS, f'cd {REMOTE} && tar -czf - output/job_{job} '
                      f'commercial_{job}.out commercial_{job}.err environment.txt code.sha256'],
                      stdout=stdout, stderr=stderr, timeout=60)
    if result.returncode:
        raise RuntimeError('Collection failed; preserve archive')
    folder = OUT / f'smoke_job_{job}'
    folder.mkdir(exist_ok=False)
    with tarfile.open(archive) as stream:
        for member in stream.getmembers():
            if member.name.startswith('/') or '..' in __import__('pathlib').Path(member.name).parts or member.issym() or member.islnk():
                raise ValueError('Unsafe archive member')
        stream.extractall(folder, filter='data')
    save(folder / 'collection.json', {'terminal': rows[0], 'archive_sha256': sha(archive),
                                    'scientific_pass_not_assumed': True})
    print(folder, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('deploy', 'install', 'submit', 'status', 'collect'))
    args = parser.parse_args()
    {'deploy': deploy, 'install': install, 'submit': submit, 'status': status, 'collect': collect}[args.action]()
