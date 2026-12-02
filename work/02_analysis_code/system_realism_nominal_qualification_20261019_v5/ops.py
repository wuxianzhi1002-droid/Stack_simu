"""Saved bounded Slurm deployment/status/collection; no numerical login work.

submit --receipt NEW [--previous-receipt OLD] never retries an existing receipt.
status/collect --receipt EXISTING are read-only remote operations.
"""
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
NAME = HERE.name
OUT = ROOT / 'work/04_results_and_datasets' / NAME
DEST = '/data/run01/scxl838/' + NAME
OLD = '/data/run01/scxl838/system_realism_stage01_20261017_v2'
FULL = '/data/run01/scxl838/system_realism_stage0_fullgrid_20261017_v1'
SSH = ['ssh', '-n', '-T', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
       '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=2', 'Paratera-scxl838']


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False), encoding='utf-8')


def query(cmd, label, limit=45, binary=False):
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    try:
        p = subprocess.run(SSH + [cmd], capture_output=True, timeout=limit)
        output, error, rc = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as exc:
        output, error, rc = exc.stdout or b'', exc.stderr or b'', 'UNKNOWN'
    path = OUT / (label + '_' + stamp)
    path.with_suffix('.stdout').write_bytes(output)
    path.with_suffix('.stderr').write_bytes(error)
    write(path.with_suffix('.json'), dict(command=cmd, returncode=rc, timestamp=stamp))
    print(label, rc, (str(len(output)) + ' bytes') if binary else output.decode(errors='replace')[-1400:], flush=True)
    if rc != 0:
        raise RuntimeError('UNKNOWN/failed; preserved logs; reconcile before any submission retry')
    return output if binary else output.decode(errors='replace')


def receipt(path):
    assert path.resolve().parent == OUT.resolve(), 'Receipt outside explicit result directory'
    state = json.loads(path.read_text(encoding='utf-8'))
    assert state['remote'] == DEST and state.get('job_id', '').isdigit(), 'UNKNOWN receipt: reconcile, do not submit'
    return state


def submit(args):
    assert args.receipt.resolve().parent == OUT.resolve() and not args.receipt.exists(), 'Existing receipt: no repeat submission'
    if args.previous_receipt:
        previous = receipt(args.previous_receipt)
        oldjob = previous['job_id']
    else:
        oldjob = '1713185'
    terminal = query(f'timeout 30s sacct -j {oldjob} -X -n -P -o JobID,State,ExitCode', 'previous_terminal')
    rows = [s.split('|') for s in terminal.splitlines() if s.startswith(oldjob + '|')]
    assert len(rows) == 1 and rows[0][1] in ['COMPLETED', 'FAILED', 'TIMEOUT', 'CANCELLED', 'OUT_OF_MEMORY'], rows
    active = query('timeout 30s squeue -u scxl838 -h -o "%i|%j|%T"', 'active_jobs')
    assert not any('realism' in line.lower() for line in active.splitlines()), 'Active realism job; no duplicate'
    resources = query('timeout 30s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090', 'resources')
    spec = importlib.util.spec_from_file_location('partition_policy', 'C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py')
    policy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(policy)
    free = policy.availability(resources)
    eligible = []
    for part in ['gpu_5090', 'hp_5090', 'gpu_4090', 'hp_4090']:
        cpu = 8 if part.endswith('5090') else 6
        account = (' --account=' + ('hp5090' if part.endswith('5090') else 'hp4090')) if part.startswith('hp_') else ''
        result = query(f'timeout 12s sbatch --test-only -p {part}{account} --gres=gpu:1 --cpus-per-task={cpu} --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc', 'access_' + part)
        if 'ACCESS_RC=0' in result:
            eligible.append(part)
    choices = [p for p in eligible if free[p] > 0] or eligible[:1]
    assert choices, 'No eligible partition'
    part = choices[0]
    cpu = 8 if part.endswith('5090') else 6
    query(f'cd {OLD} && timeout 20s sha256sum -c code_hashes.sha256', 'frozen_dependency')
    query(f'cd {FULL} && timeout 20s sha256sum -c code_hashes.sha256 && cat output/continuation.json', 'completed_fullgrid')
    files = {'code/' + name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
             for name in ['audit.py', 'ops.py', 'remote_batch.sbatch', 'streaming.py']}
    for name in ['audit.py', 'ops.py']:
        ast.parse((HERE / name).read_text(encoding='utf-8'))
    manifest_path = OUT / 'deployment_manifest.json'
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text())['files'] == files, 'Frozen version changed: use new version'
    else:
        write(manifest_path, dict(files=files, materials='original nominal materials; user waived replacement',
             source_dependency=OLD, read_only_fullgrid=FULL, previous_job=oldjob, threshold=2e-5,
             report_axis='200..600 nm step .02, five ROIs', tasks=28, seeds='none; deterministic forward audit'))
        (OUT / 'code_hashes.sha256').write_bytes(''.join(h + '  ' + p + '\n' for p, h in files.items()).encode())
    if args.previous_receipt:
        state = json.loads(query(f'cd {DEST} && timeout 8s cat output/continuation.json', 'continuation'))
        assert state['pending'] and not state['failed'], 'Complete or scientific failure: no automatic continuation'
    else:
        query(f'test ! -e {DEST} && mkdir {DEST}', 'create_new_version')
        bundle = OUT / 'deployment.tar'
        assert not bundle.exists(), 'Existing deployment bundle: reconcile deployment, do not overwrite'
        with tarfile.open(bundle, 'w') as tf:
            for path in files:
                tf.add(HERE / path.split('/', 1)[1], arcname=path, recursive=False)
            for name in ['deployment_manifest.json', 'code_hashes.sha256']:
                tf.add(OUT / name, arcname=name, recursive=False)
        p = subprocess.run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
                            '-o', 'ConnectTimeout=8', str(bundle), 'Paratera-scxl838:' + DEST + '/deployment.tar'],
                           capture_output=True, timeout=45)
        (OUT / 'upload.stdout').write_bytes(p.stdout)
        (OUT / 'upload.stderr').write_bytes(p.stderr)
        assert p.returncode == 0, 'Upload failed; no submission'
        digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
        query(f'cd {DEST} && echo "{digest}  deployment.tar" | sha256sum -c - && timeout 20s tar -xf deployment.tar', 'unpack_deployment')
    query(f'cd {DEST} && timeout 20s sha256sum -c code_hashes.sha256', 'deployed_hashes')
    record = dict(status='SUBMITTING_UNKNOWN', remote=DEST, partition=part, cpus=cpu,
                  previous_job=oldjob, time_limit='01:00:00', manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest())
    # Persist before sbatch: unknown response always requires receipt reconciliation.
    with args.receipt.open('x', encoding='utf-8') as stream:
        json.dump(record, stream, indent=2)
    account = (' --account=' + ('hp5090' if part.endswith('5090') else 'hp4090')) if part.startswith('hp_') else ''
    raw = query(f'cd {DEST} && sbatch --parsable -p {part}{account} --cpus-per-task={cpu} code/remote_batch.sbatch', 'submit')
    job = raw.strip().split(';')[0]
    assert job.isdigit(), 'UNKNOWN submit response; reconcile receipt'
    record.update(status='SUBMITTED', job_id=job)
    write(args.receipt, record)
    print(json.dumps(record), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['submit', 'status', 'collect'])
    ap.add_argument('--receipt', type=Path, required=True)
    ap.add_argument('--previous-receipt', type=Path)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.action == 'submit':
        submit(args)
        return
    state = receipt(args.receipt)
    job = state['job_id']
    if args.action == 'status':
        query(f'timeout 20s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed', 'status')
        query(f'timeout 20s squeue -j {job} -h -o "%i|%T|%R|%M"', 'queue')
        query(f'cd {DEST} && tail -c 5000 realism01_{job}.out realism01_{job}.err; if test -f output/continuation.json; then cat output/continuation.json; fi; find output -maxdepth 1 -name "*.progress.json" -exec tail -c 600 {{}} \\;', 'progress')
    else:
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        data = query(f'cd {DEST} && timeout 120s tar -cf - output realism01_{job}.out realism01_{job}.err', 'full_collection', limit=145, binary=True)
        path = OUT / f'full_archive_{job}_{stamp}.tar'
        path.write_bytes(data)
        write(path.with_suffix('.json'), dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), job_id=job))
        print(path)


if __name__ == '__main__':
    main()
