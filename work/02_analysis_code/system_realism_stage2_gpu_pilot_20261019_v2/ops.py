"""Bounded prepare/submit/status/collect; one scientific job and explicit receipts."""
from pathlib import Path
import argparse
import ast
import datetime
import hashlib
import importlib.util
import json
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'work/04_results_and_datasets'/HERE.name
DEST = '/data/run01/scxl838/'+HERE.name
OLD = '/data/run01/scxl838/system_realism_stage01_20261017_v2'
V5 = '/data/run01/scxl838/system_realism_nominal_qualification_20261019_v5'
SSH = ['ssh', '-n', '-T', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
       '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=2', 'Paratera-scxl838']
DEPENDENCIES = {
    'power_contract.py': 'system_realism_stage2_ports_20261019_v1/power_contract.py',
    'receiver_port.py': 'system_realism_stage2_ports_20261019_v1/receiver_port.py',
    'incident_port.py': 'system_realism_stage2_incident_20261019_v1/incident_port.py',
    'mode_tables.py': 'system_realism_stage2_modes_20261019_v1/mode_tables.py'}
LOCAL = ['config.json', 'pilot.py', 'detector_port.py', 'ops.py', 'remote_batch.sbatch',
         'test_pilot.py', 'local_preflight.py', 'verify_pilot.py', 'device_probe.py',
         'verify_failed_predecessor.py']


def write(path, value, exclusive=False):
    with path.open('x' if exclusive else 'w', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)


def query(command, label, limit=45, binary=False):
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    try:
        run = subprocess.run(SSH+[command], capture_output=True, timeout=limit)
        output, error, rc = run.stdout, run.stderr, run.returncode
    except subprocess.TimeoutExpired as exc:
        output, error, rc = exc.stdout or b'', exc.stderr or b'', 'UNKNOWN'
    path = OUT/(label+'_'+stamp)
    path.with_suffix('.stdout').write_bytes(output)
    path.with_suffix('.stderr').write_bytes(error)
    write(path.with_suffix('.json'), dict(command=command, returncode=rc, timestamp=stamp))
    print(label, rc, len(output) if binary else output.decode(errors='replace')[-1400:], flush=True)
    if rc != 0:
        raise RuntimeError('UNKNOWN/failed operation; logs preserved; reconcile before any resubmit')
    return output if binary else output.decode(errors='replace')


def source_map():
    result = {'code/'+name: HERE/name for name in LOCAL}
    result.update({'code/'+name: ROOT/'work/02_analysis_code'/rel for name, rel in DEPENDENCIES.items()})
    for name, path in result.items():
        if path.suffix == '.py':
            ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
    return result


def prepare():
    sources = source_map()
    files = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in sources.items()}
    manifest_path = OUT/'deployment_manifest.json'
    manifest = dict(version=HERE.name, files=files,
                    local_origins={name: str(path.relative_to(ROOT)) for name, path in sources.items()},
                    read_only_dependencies=[OLD, V5], one_GPU=True,
                    scope='three-wave pilot, no fullband/mode-convergence/real-OAP qualification')
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text(encoding='utf-8')) == manifest, 'Frozen package changed; use a new version'
    else:
        write(manifest_path, manifest, exclusive=True)
        (OUT/'code_hashes.sha256').write_bytes(''.join(h+'  '+n+'\n' for n, h in files.items()).encode())
    bundle = OUT/'deployment.tar'
    if not bundle.exists():
        with tarfile.open(bundle, 'x') as archive:
            for name, path in sources.items():
                archive.add(path, arcname=name, recursive=False)
            for name in ['deployment_manifest.json', 'code_hashes.sha256']:
                archive.add(OUT/name, arcname=name, recursive=False)
    state = query(f'if test -f {DEST}/code_hashes.sha256; then echo READY; elif test -e {DEST}; then echo INCOMPLETE; else echo ABSENT; fi', 'deployment_probe').strip()
    if state == 'INCOMPLETE':
        raise RuntimeError('Existing incomplete remote deployment; inspect evidence before upload or submission')
    if state == 'ABSENT':
        query(f'mkdir {DEST}', 'create_version')
        run = subprocess.run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
                               '-o', 'ConnectTimeout=8', str(bundle), 'Paratera-scxl838:'+DEST+'/deployment.tar'],
                              capture_output=True, timeout=45)
        (OUT/'upload.stdout').write_bytes(run.stdout)
        (OUT/'upload.stderr').write_bytes(run.stderr)
        assert run.returncode == 0, 'Upload failed; no scientific submission'
        digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
        query(f'cd {DEST} && echo "{digest}  deployment.tar" | sha256sum -c - && tar -xf deployment.tar', 'unpack')
    elif state != 'READY':
        raise RuntimeError('Unknown deployment probe response')
    expected = ''.join(h+'  '+name+'\n' for name, h in files.items())
    check = query(f'cd {DEST} && sha256sum -c code_hashes.sha256 && cat code_hashes.sha256', 'deployed_hashes')
    assert check.endswith(expected), 'Remote manifest does not match this exact local package'
    return hashlib.sha256(manifest_path.read_bytes()).hexdigest()


def receipt(path):
    assert path.resolve().parent == OUT.resolve()
    state = json.loads(path.read_text(encoding='utf-8'))
    assert state['remote'] == DEST and state.get('job_id', '').isdigit(), 'UNKNOWN submit receipt: reconcile, do not retry'
    return state


def submit(args):
    raise RuntimeError('v2 submission requires independent submit_ops_v4 failure-readback/device guards; no legacy submit')
    assert args.receipt.resolve().parent == OUT.resolve() and not args.receipt.exists(), 'Existing receipt: no resubmit'
    previous = json.loads(args.previous_receipt.read_text(encoding='utf-8'))
    assert previous['remote'] == V5 and previous['job_id'] == '1713766', 'Unexpected predecessor; review transition'
    job = previous['job_id']
    terminal = query(f'timeout 20s sacct -j {job} -X -n -P -o JobID,State,ExitCode', 'previous_terminal')
    assert any(line.startswith(job+'|COMPLETED|0:0') for line in terminal.splitlines()), 'Prior block is not confirmed successful terminal'
    if args.previous_snapshot is None:
        raise ValueError('Collect and actually verify the predecessor archive first')
    assert (args.previous_snapshot/f'realism01_{job}.out').is_file(), 'Snapshot is not the explicit predecessor collection'
    assert (args.previous_snapshot/f'output/environment_{job}.txt').is_file(), 'Predecessor environment missing'
    report = json.loads((args.previous_snapshot/'local_verification/readback.json').read_text(encoding='utf-8'))
    cache = json.loads((args.previous_snapshot/'cache_readback.json').read_text(encoding='utf-8'))
    assert report['rows'] and all(row['passed'] for row in report['rows']) and cache
    assert (args.previous_snapshot/'output/continuation.json').exists()
    continuation = json.loads((args.previous_snapshot/'output/continuation.json').read_text(encoding='utf-8'))
    assert not continuation['failed'], 'Uninvestigated scientific failure in predecessor'
    active = query('timeout 20s squeue -u scxl838 -h -o "%i|%j|%T"', 'active_jobs')
    assert not any('realism' in line.lower() for line in active.splitlines()), 'Active science job; do not duplicate'
    resource = query('timeout 20s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090', 'resources')
    spec = importlib.util.spec_from_file_location('policy', 'C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py')
    policy = importlib.util.module_from_spec(spec); spec.loader.exec_module(policy)
    free, eligible = policy.availability(resource), []
    for part in ['gpu_5090', 'hp_5090', 'gpu_4090', 'hp_4090']:
        cpu = 8 if part.endswith('5090') else 6
        account = ' --account='+('hp5090' if part.endswith('5090') else 'hp4090') if part.startswith('hp_') else ''
        check = query(f'timeout 12s sbatch --test-only -p {part}{account} --gres=gpu:1 --cpus-per-task={cpu} --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc', 'access_'+part)
        if 'ACCESS_RC=0' in check:
            eligible.append(part)
    choices = [p for p in eligible if free[p] > 0] or eligible[:1]
    assert choices, 'No account-eligible candidate'
    part = choices[0]; cpu = 8 if part.endswith('5090') else 6
    for root in [OLD, V5]:
        query(f'cd {root} && timeout 20s sha256sum -c code_hashes.sha256', 'dependency_hashes')
    manifest_sha = prepare()
    state = dict(status='SUBMITTING_UNKNOWN', remote=DEST, partition=part, cpus=cpu,
                 previous_job=job, previous_snapshot=str(args.previous_snapshot.resolve()),
                 manifest_sha256=manifest_sha, time_limit='01:00:00')
    write(args.receipt, state, exclusive=True)
    account = ' --account='+('hp5090' if part.endswith('5090') else 'hp4090') if part.startswith('hp_') else ''
    raw = query(f'cd {DEST} && sbatch --parsable -p {part}{account} --cpus-per-task={cpu} code/remote_batch.sbatch', 'submit')
    newjob = raw.strip().split(';')[0]
    assert newjob.isdigit(), 'UNKNOWN submit response; reconcile this receipt before any retry'
    state.update(status='SUBMITTED', job_id=newjob)
    write(args.receipt, state)
    print(json.dumps(state), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['prepare', 'submit', 'status', 'collect'])
    ap.add_argument('--receipt', type=Path)
    ap.add_argument('--previous-receipt', type=Path)
    ap.add_argument('--previous-snapshot', type=Path)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.action == 'prepare':
        print(prepare()); return
    if args.action == 'submit':
        submit(args); return
    state = receipt(args.receipt); job = state['job_id']
    if args.action == 'status':
        query(f'timeout 20s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed', 'status')
        query(f'timeout 20s squeue -j {job} -h -o "%i|%T|%R|%M"', 'queue')
        query(f'cd {DEST} && tail -c 6000 stage2_{job}.out stage2_{job}.err', 'logs')
    else:
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        data = query(f'cd {DEST} && timeout 120s tar -cf - output stage2_{job}.out stage2_{job}.err', 'collection', 145, True)
        path = OUT/f'full_archive_{job}_{stamp}.tar'
        path.write_bytes(data)
        write(path.with_suffix('.json'), dict(job_id=job, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
        print(path)


if __name__ == '__main__':
    main()
