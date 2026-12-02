"""Append-only local-disk environment recovery and guarded submission."""
import argparse
import datetime
import json
import subprocess
import tarfile
from pathlib import Path
from build import HERE, OUT, REMOTE, SSH, ALIAS, sha, save
from preflight import query
import ops

FILES = ('install_fastenv_v2.sh', 'remote_batch_fastenv_v2.sbatch', 'fastenv_ops_v2.py')
SCRIPT = 'code/remote_batch_fastenv_v2.sbatch'


def deploy():
    checksum = OUT / 'fastenv_scripts_v2.sha256'
    with checksum.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(''.join(sha(HERE / name) + '  code/' + name + '\n' for name in FILES))
    bundle = OUT / 'fastenv_scripts_v2.tar'
    with tarfile.open(bundle, 'x') as archive:
        for name in FILES: archive.add(HERE / name, arcname='code/' + name, recursive=False)
        archive.add(checksum, arcname=checksum.name, recursive=False)
    with (OUT / 'fastenv_upload.stdout').open('xb') as stdout, (OUT / 'fastenv_upload.stderr').open('xb') as stderr:
        result = subprocess.run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
                                 '-o', 'ConnectTimeout=8', str(bundle), ALIAS + ':' + REMOTE + '/fastenv_scripts_v2.tar'],
                                 stdout=stdout, stderr=stderr, timeout=60)
    save(OUT / 'fastenv_upload.json', {'returncode': result.returncode, 'bundle_sha256': sha(bundle)})
    if result.returncode: raise RuntimeError('Fast environment upload failed')
    query(f'cd {REMOTE} && test ! -e ENVIRONMENT_FAST_02_STARTED && '
          f'echo "{sha(bundle)}  fastenv_scripts_v2.tar" | sha256sum -c - && tar -xf fastenv_scripts_v2.tar && '
          'sha256sum -c fastenv_scripts_v2.sha256 && bash -n code/install_fastenv_v2.sh && bash -n code/remote_batch_fastenv_v2.sbatch',
          'fastenv_scripts_ready')


def install():
    with (OUT / 'fastenv_install.stdout').open('xb') as stdout, (OUT / 'fastenv_install.stderr').open('xb') as stderr:
        result = subprocess.run(SSH + [ALIAS, f'bash {REMOTE}/code/install_fastenv_v2.sh {REMOTE}'],
                                stdout=stdout, stderr=stderr, timeout=600)
    save(OUT / 'fastenv_install.json', {'returncode': result.returncode, 'original_environment_preserved': True,
                                      'numerical_work_executed': False})
    if result.returncode: raise RuntimeError('Fast environment install failed; preserve evidence')
    query(f'cd {REMOTE} && test -f ENVIRONMENT_FAST_02_READY && cat environment_fast_v2.txt && '
          'sha256sum -c environment_fast_v2.sha256', 'fastenv_ready')


def submit():
    receipt = OUT / 'smoke_submission.json'
    if receipt.exists(): raise RuntimeError('Existing/UNKNOWN receipt: reconcile, never blindly retry')
    active = query('source /etc/profile; timeout 10s squeue -u scxm685 -h -o "%i|%j|%T"', 'fast_active_pre_submit')
    if active.strip(): raise RuntimeError('Other active account job: no second science allocation')
    query(f'cd {REMOTE} && test -f ENVIRONMENT_FAST_02_READY && sha256sum -c code.sha256 && '
          'sha256sum -c fastenv_scripts_v2.sha256 && sha256sum -c environment_fast_v2.sha256 && '
          'sha256sum -c smoke_data.sha256', 'fast_final_hashes', 60)
    query(f'source /etc/profile; cd {REMOTE} && timeout 15s sbatch --test-only {SCRIPT}', 'fast_exact_test_only')
    state = {'status': 'SUBMITTING_UNKNOWN', 'alias': ALIAS, 'remote': REMOTE, 'partition': 'gpu_5090',
             'account': 'scxm685', 'cpus': 8, 'gpus': 1, 'time_limit': '01:00:00', 'mode': 'smoke',
             'entry': SCRIPT, 'environment': 'fastenv_v2', 'code_checksums_sha256': sha(OUT / 'code_02.sha256'),
             'additional_checksums_sha256': sha(OUT / 'fastenv_scripts_v2.sha256'),
             'submission_record_created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'local_wait_origin_utc': '2026-10-20T07:56:00+00:00', 'local_wait_deadline_utc': '2026-10-20T08:56:00+00:00',
             'local_wait_limit_seconds': 3600, 'no_automatic_cancel_or_retry': True}
    save(receipt, state)
    raw = query(f'source /etc/profile; cd {REMOTE} && test ! -e smoke_submit_receipt.txt && '
                f'set -o pipefail && sbatch --parsable {SCRIPT} | tee smoke_submit_receipt.txt', 'fast_real_submit')
    job = raw.strip().split(';')[0]
    if not job.isdigit(): raise RuntimeError('UNKNOWN response: reconcile remote receipt before retry')
    state.update(status='SUBMITTED', job_id=job)
    receipt.write_text(json.dumps(state, indent=2), encoding='utf-8')
    print(json.dumps(state), flush=True)


def collect():
    state = json.loads((OUT / 'smoke_submission.json').read_text())
    job = state['job_id']
    raw = query(f'source /etc/profile; timeout 10s sacct -X -j {job} -n -P -o JobID,State,ExitCode', 'fast_collect_terminal')
    rows = [row.split('|') for row in raw.splitlines() if row.startswith(job + '|')]
    if len(rows) != 1 or rows[0][1] not in ('COMPLETED', 'FAILED', 'TIMEOUT', 'OUT_OF_MEMORY', 'CANCELLED', 'NODE_FAIL'):
        raise RuntimeError('No confirmed terminal; do not infer success')
    archive = OUT / f'smoke_job_{job}.tar.gz'
    with archive.open('xb') as stdout, (OUT / f'smoke_job_{job}.stderr').open('xb') as stderr:
        result = subprocess.run(SSH + [ALIAS, f'cd {REMOTE} && tar -czf - output/job_{job} '
                 f'commercial_{job}.out commercial_{job}.err environment_fast_v2.txt environment_fast_v2.sha256 '
                 'code.sha256 fastenv_scripts_v2.sha256'], stdout=stdout, stderr=stderr, timeout=60)
    if result.returncode: raise RuntimeError('Incomplete collection: preserve archive')
    folder = OUT / f'smoke_job_{job}'
    folder.mkdir(exist_ok=False)
    with tarfile.open(archive) as stream:
        for member in stream.getmembers():
            if member.name.startswith('/') or '..' in Path(member.name).parts or member.issym() or member.islnk():
                raise ValueError('Unsafe archive')
        stream.extractall(folder, filter='data')
    save(folder / 'collection.json', {'terminal': rows[0], 'archive_sha256': sha(archive),
                                    'scientific_pass_not_assumed': True})
    print(folder, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('deploy', 'install', 'submit', 'status', 'collect'))
    args = parser.parse_args()
    {'deploy': deploy, 'install': install, 'submit': submit, 'status': ops.status, 'collect': collect}[args.action]()
