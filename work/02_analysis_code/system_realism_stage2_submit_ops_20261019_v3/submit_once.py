"""Run/reconcile one durable metadata-only SSH request; science v1 stays frozen."""
from pathlib import Path
import argparse
import ast
import datetime
import hashlib
import json
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / 'work/04_results_and_datasets'
OUT = RESULTS / HERE.name
PILOT = RESULTS / 'system_realism_stage2_gpu_pilot_20261019_v1'
V5 = RESULTS / 'system_realism_nominal_qualification_20261019_v5'
SNAPSHOT = V5 / 'unpacked_20261019_123004'
MANIFEST = 'dda3691bca2aa23eed9f0613fd2daffe696739498a0db77213f7c7d067391c0c'
SSH = ['ssh', '-T', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
       '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=2', 'Paratera-scxl838']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data, exclusive=False):
    with path.open('x' if exclusive else 'w', encoding='utf-8') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)


def local_evidence():
    old_out = RESULTS / 'system_realism_stage2_submit_ops_20261019_v2'
    for path in old_out.glob('attempt_[0-9][0-9][0-9].json'):
        assert json.loads(path.read_text())['status'] == 'PRECHECK_FAILED', 'Older unknown request: reconcile first'
    manifest_path = PILOT / 'deployment_manifest.json'
    assert sha(manifest_path) == MANIFEST
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    for relative, expected in manifest['files'].items():
        assert sha(ROOT / manifest['local_origins'][relative]) == expected
    previous = json.loads((V5 / 'submission_chunk_009.json').read_text())
    assert previous['job_id'] == '1713766' and previous['remote'].endswith('/' + V5.name)
    paths = [V5 / 'submission_chunk_009.json', SNAPSHOT / 'realism01_1713766.out',
             SNAPSHOT / 'output/environment_1713766.txt', SNAPSHOT / 'local_verification/readback.json',
             SNAPSHOT / 'cache_readback.json', SNAPSHOT / 'output/continuation.json']
    assert all(path.is_file() for path in paths)
    report = json.loads(paths[3].read_text(encoding='utf-8'))
    cache = json.loads(paths[4].read_text(encoding='utf-8'))
    continuation = json.loads(paths[5].read_text(encoding='utf-8'))
    assert report['rows'] and all(row['passed'] for row in report['rows']) and cache
    assert not continuation['failed']
    return manifest, {str(path.relative_to(ROOT)): sha(path) for path in paths}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['run', 'reconcile'])
    ap.add_argument('--attempt', required=True)
    args = ap.parse_args()
    import re
    assert re.fullmatch(r'attempt_[0-9]{3}', args.attempt)
    OUT.mkdir(exist_ok=True)
    official = PILOT / 'submission_pilot_001.json'
    attempt_file = OUT / (args.attempt + '.json')
    if args.action == 'run':
        assert not official.exists(), 'Existing pilot receipt: status/reconcile only'
        assert not attempt_file.exists(), 'Existing attempt: reconcile, never redispatch'
        for path in OUT.glob('attempt_[0-9][0-9][0-9].json'):
            assert json.loads(path.read_text())['status'] == 'PRECHECK_FAILED', 'Outstanding unknown/submitted attempt'
    else:
        assert attempt_file.is_file()
    manifest, evidence = local_evidence()
    sources = {path.name: sha(path) for path in HERE.iterdir() if path.suffix == '.py'}
    for name in sources:
        ast.parse((HERE / name).read_text(encoding='utf-8'), filename=name)
    remote_source = (HERE / 'remote_preflight.py').read_bytes().decode('utf-8')
    policy_source = (HERE / 'partition_policy.py').read_bytes().decode('utf-8')
    payload = dict(action=args.action, attempt=args.attempt, previous_job='1713766',
                   manifest_sha256=MANIFEST, previous_snapshot=str(SNAPSHOT.resolve()),
                   local_evidence=evidence, helper_hashes=sources, files=manifest['files'],
                   policy_source=policy_source, policy_sha256=sources['partition_policy.py'],
                   remote_source=remote_source, remote_source_sha256=sources['remote_preflight.py'])
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    prefix = OUT / (args.attempt + '_' + args.action + '_' + stamp)
    tests = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', str(HERE),
                            '-p', 'test_submit_ops.py', '-v'], capture_output=True, timeout=30)
    prefix.with_suffix('.tests.stdout').write_bytes(tests.stdout)
    prefix.with_suffix('.tests.stderr').write_bytes(tests.stderr)
    assert tests.returncode == 0, 'Local metadata tests failed; no remote action'
    write(prefix.with_suffix('.request.json'), payload, True)
    if args.action == 'run':
        write(attempt_file, dict(status='REQUEST_UNKNOWN', attempt=args.attempt, request=str(prefix)), True)
    bootstrap = "import json,sys;d=json.load(sys.stdin);exec(compile(d['remote_source'],'remote_preflight.py','exec'),{'__name__':'__main__','PAYLOAD':d})"
    import shlex
    command = '/data/home/scxl838/.conda/envs/tmm5090/bin/python -c ' + shlex.quote(bootstrap)
    try:
        run = subprocess.run(SSH + [command], input=json.dumps(payload).encode(), capture_output=True, timeout=230)
        stdout, stderr, rc = run.stdout, run.stderr, run.returncode
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, rc = exc.stdout or b'', exc.stderr or b'', 'UNKNOWN'
    prefix.with_suffix('.stdout').write_bytes(stdout)
    prefix.with_suffix('.stderr').write_bytes(stderr)
    write(prefix.with_suffix('.environment.json'), dict(python=sys.version, platform=platform.platform(),
          cwd=str(ROOT), command=SSH+[command], returncode=rc, helper_hashes=sources), True)
    print(stdout.decode(errors='replace')[-12000:], stderr.decode(errors='replace')[-1500:], flush=True)
    rows = [line[len('OPS_RESULT='):] for line in stdout.decode(errors='replace').splitlines() if line.startswith('OPS_RESULT=')]
    if rc != 0 or len(rows) != 1:
        raise RuntimeError('REQUEST_UNKNOWN: reconcile this same attempt; do not create a new request')
    state = json.loads(rows[0])
    assert state['status'] != 'ABSENT', 'No remote receipt yet: retain UNKNOWN and investigate before retry'
    assert state['attempt'] == args.attempt
    write(attempt_file, state)
    if state['status'] == 'SUBMITTED':
        assert state['job_id'].isdigit()
        if official.exists():
            assert json.loads(official.read_text())['job_id'] == state['job_id']
        else:
            write(official, state, True)
        print('PILOT_JOB=' + state['job_id'], flush=True)
    elif state['status'] != 'PRECHECK_FAILED':
        raise RuntimeError('Precheck/submit not conclusive: reconcile; never resubmit')


if __name__ == '__main__':
    main()
