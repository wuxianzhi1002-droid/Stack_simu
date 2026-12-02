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
PILOT = RESULTS / 'system_realism_stage2_modes_run_20261019_v1'
PREVIOUS = RESULTS / 'system_realism_stage2_gpu_pilot_20261019_v2'
SNAPSHOT = PREVIOUS / 'unpacked_20261019_192725'
MANIFEST = '2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6'
SSH = ['ssh', '-T', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
       '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=2', 'Paratera-scxl838']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data, exclusive=False):
    with path.open('x' if exclusive else 'w', encoding='utf-8') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)


def local_evidence(previous_receipt=None, previous_snapshot=None):
    old_out = RESULTS / 'system_realism_stage2_submit_ops_20261019_v2'
    for path in old_out.glob('attempt_[0-9][0-9][0-9].json'):
        assert json.loads(path.read_text())['status'] == 'PRECHECK_FAILED', 'Older unknown request: reconcile first'
    manifest_path = PILOT / 'deployment_manifest.json'
    assert sha(manifest_path) == MANIFEST
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    for relative, expected in manifest['files'].items():
        assert sha(ROOT / manifest['local_origins'][relative]) == expected
    receipt = previous_receipt or PREVIOUS/'submission_pilot_001.json'
    snapshot = previous_snapshot or SNAPSHOT
    previous = json.loads(receipt.read_text())
    assert str(previous['job_id']).isdigit()
    if previous_receipt is None:
        assert previous['job_id']=='1714087' and previous['remote'].endswith('/'+PREVIOUS.name)
        report_path=snapshot/'delivery_audit.json'
        report=json.loads(report_path.read_text());assert report['delivery_audit_passed'] and report['passed']==6
    else:
        assert previous['remote'].endswith('/'+PILOT.name)
        report_path=snapshot/'mode_readback.json'
        report=json.loads(report_path.read_text())
        assert report['all_shapes_inputs_hash_verified'] and report['no_uninvestigated_execution_failure']
        assert report['continuation']['job_id']==previous['job_id']
        assert not report['continuation']['failed_sampled_convergence'], 'Investigate failed convergence before resuming'
    paths = [receipt,snapshot/f'stage2_{previous["job_id"]}.out',
             snapshot/f'stage2_{previous["job_id"]}.err',snapshot/f'output/environment_{previous["job_id"]}.txt',report_path]
    assert all(path.is_file() for path in paths)
    return manifest, {str(path.relative_to(ROOT)): sha(path) for path in paths}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['run', 'reconcile'])
    ap.add_argument('--attempt', required=True)
    ap.add_argument('--chunk',type=int,required=True)
    ap.add_argument('--previous-receipt',type=Path)
    ap.add_argument('--previous-snapshot',type=Path)
    args = ap.parse_args()
    import re
    assert re.fullmatch(r'attempt_[0-9]{3}', args.attempt) and args.chunk>=1
    assert (args.previous_receipt is None)==(args.previous_snapshot is None)
    assert (args.chunk==1)==(args.previous_receipt is None)
    attempt = f'chunk{args.chunk:03d}_'+args.attempt.replace('_','')
    OUT.mkdir(exist_ok=True)
    official = PILOT / f'submission_chunk_{args.chunk:03d}.json'
    attempt_file = OUT / (attempt + '.json')
    if args.action == 'run':
        assert not official.exists(), 'Existing pilot receipt: status/reconcile only'
        assert not attempt_file.exists(), 'Existing attempt: reconcile, never redispatch'
        for path in OUT.glob('chunk*_attempt*.json'):
            if not re.fullmatch(r'chunk[0-9]{3}_attempt[0-9]{3}\.json',path.name):
                continue
            old=json.loads(path.read_text())
            assert old['status']=='PRECHECK_FAILED' or (old['status']=='SUBMITTED' and old['chunk']<args.chunk), 'Unknown/submitted current request'
    else:
        assert attempt_file.is_file()
    manifest, evidence = local_evidence(args.previous_receipt,args.previous_snapshot)
    previous_path = args.previous_receipt or PREVIOUS/'submission_pilot_001.json'
    previous_job=json.loads(previous_path.read_text())['job_id']
    sources = {path.name: sha(path) for path in HERE.iterdir() if path.suffix == '.py'}
    for name in sources:
        ast.parse((HERE / name).read_text(encoding='utf-8'), filename=name)
    remote_source = (HERE / 'remote_preflight.py').read_bytes().decode('utf-8')
    policy_source = (HERE / 'partition_policy.py').read_bytes().decode('utf-8')
    payload = dict(action=args.action, attempt=attempt, chunk=args.chunk,previous_job=previous_job,
                   manifest_sha256=MANIFEST, previous_snapshot=str((args.previous_snapshot or SNAPSHOT).resolve()),
                   local_evidence=evidence, helper_hashes=sources, files=manifest['files'],
                   policy_source=policy_source, policy_sha256=sources['partition_policy.py'],
                   remote_source=remote_source, remote_source_sha256=sources['remote_preflight.py'])
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    prefix = OUT / (attempt + '_' + args.action + '_' + stamp)
    tests = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', str(HERE),
                            '-p', 'test_submit_ops.py', '-v'], capture_output=True, timeout=30)
    prefix.with_suffix('.tests.stdout').write_bytes(tests.stdout)
    prefix.with_suffix('.tests.stderr').write_bytes(tests.stderr)
    assert tests.returncode == 0, 'Local metadata tests failed; no remote action'
    write(prefix.with_suffix('.request.json'), payload, True)
    if args.action == 'run':
        write(attempt_file, dict(status='REQUEST_UNKNOWN', attempt=attempt,chunk=args.chunk,request=str(prefix)), True)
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
    assert state['attempt'] == attempt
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
