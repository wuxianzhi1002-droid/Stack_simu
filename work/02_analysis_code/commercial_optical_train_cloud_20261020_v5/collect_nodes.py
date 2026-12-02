"""Read-only immutable completed-node handoff; never claim an unconfirmed job terminal."""
import datetime
import hashlib
import json
import subprocess
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'work/04_results_and_datasets' / HERE.name
OLD = ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685'
REMOTE = '/data/run01/scxm685/commercial_optical_train_fullband_20261020_v4_scxm685'
SSH = ['ssh', '-n', '-T', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
       '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=2']
JOB = '1718321'

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(path, value):
    with Path(path).open('x', encoding='utf-8') as stream: json.dump(value, stream, indent=2, allow_nan=False)

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = json.loads((OLD / 'batch_submission_001.json').read_text())
    assert receipt['job_id'] == JOB and receipt['remote'] == REMOTE
    plan = json.loads((OLD / 'inputs_initial_01.json').read_text())
    config_sha = sha(ROOT / 'work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/config.json')
    fingerprint = sha(OLD / 'code_02.sha256')
    paths = [f'output/continuation_{JOB}.json', f'output/job_{JOB}/device.json',
             f'output/job_{JOB}/environment.txt', 'code.sha256', 'data/inputs_initial_01.json',
             'data/instrument.json', 'data/instrument.npz']
    expected = {}
    for row in plan['records']:
        paths.append('data/' + row['metadata'])
        orders = [3, 5] + ([7] if row['wavelength_nm'] in (200., 400., 600.) else [])
        for order in orders:
            inputs = {'wave': row['wavelength_nm'], 'order': order, 'field_sha256': row['sha256'],
                      'metadata_sha256': row['metadata_sha256'], 'config_sha256': config_sha,
                      'code_fingerprint': fingerprint}
            key = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
            expected[key] = inputs
            paths += [f'output/node_cache/{key}/complete.json', f'output/node_cache/{key}/node_job_{JOB}.npz']
    assert len(expected) == 189 and len(paths) == len(set(paths))
    save(OUT / 'handoff_allowlist.json', {'job': JOB, 'paths': paths, 'expected_nodes': expected,
          'source_inputs_manifest_sha256': sha(OLD / 'inputs_initial_01.json'),
          'source_forward_fingerprint': fingerprint, 'job_terminal_not_assumed': True})
    # All selected node files are immutable after complete.json; mutable Slurm logs are excluded.
    command = f'cd {REMOTE} && tar -czf - ' + ' '.join(paths)
    archive = OUT / 'immutable_nodes_1718321.tar.gz'
    with archive.open('xb') as stdout, (OUT / 'collection.stderr').open('xb') as stderr:
        try:
            result = subprocess.run(SSH + ['Paratera-scxm685', command], stdout=stdout, stderr=stderr, timeout=300)
            rc = result.returncode
        except subprocess.TimeoutExpired:
            rc = 'UNKNOWN_TIMEOUT'
    save(OUT / 'collection.json', {'returncode': rc, 'command': command, 'archive_sha256': sha(archive),
          'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'immutable_complete_nodes_only': True, 'job_terminal_confirmed': False,
          'controller_down_observed_separately': True, 'old_job_modified': False})
    if rc != 0: raise SystemExit('Read-only collection incomplete; preserve archive, do not call it valid')
    target = OUT / 'immutable_nodes_1718321'
    target.mkdir(exist_ok=False)
    with tarfile.open(archive) as stream:
        members = stream.getmembers()
        assert len(members) == len(paths) and {m.name for m in members} == set(paths)
        for member in members:
            if not member.isfile() or member.name.startswith('/') or '..' in Path(member.name).parts:
                raise ValueError('Unsafe/unexpected archive member')
        stream.extractall(target, filter='data')
    print(json.dumps({'returncode': rc, 'archive_bytes': archive.stat().st_size,
                      'members': len(paths), 'expected_nodes': len(expected),
                      'job_terminal_confirmed': False, 'local_snapshot': str(target)}), flush=True)
