"""Metadata-only single-session preflight; never execute optical kernels here."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import re
import subprocess
import types
import uuid

DEST = Path('/data/run01/scxl838/system_realism_stage2_gpu_pilot_20261019_v2')
OLD = Path('/data/run01/scxl838/system_realism_stage01_20261017_v2')
V5 = Path('/data/run01/scxl838/system_realism_nominal_qualification_20261019_v5')
MANIFEST = '4b0f8d616890c706f6fe0a14ade5141ae89dc89d55ed4fb01c42c2692fd21e6d'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def atomic_json(path, value):
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    with temp.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def select_partition(policy, raw, checks):
    counts = policy.availability(raw)  # Unmodified skill policy parser.
    assert set(checks) == set(policy.PARTITIONS)
    assert all(value in (0, 1) for value in checks.values()), 'Timeout/unknown access is not denial'
    eligible = [p for p in policy.PARTITIONS if checks[p] == 0]
    choices = [p for p in eligible if counts[p] > 0] or eligible[:1]
    assert choices, 'No eligible candidate; no scientific submission'
    return choices[0], counts


def native_resource_table(policy, raw):
    """Conservative node GRES availability from fresh native Slurm fields.

    Count only idle/mixed nodes without state suffixes. Physical free GPUs are
    not account admission or a start-time guarantee; test-only still required.
    """
    counts = {part: [0, 0] for part in policy.PARTITIONS}
    seen = set()
    for line in raw.splitlines():
        if not line.strip():
            continue
        assert len(line) >= 211, 'Incomplete native fixed-width node row'
        part, node = line[:20].strip().rstrip('*'), line[20:50].strip()
        gres, used, state = line[50:110].strip(), line[110:210].strip(), line[210:].strip()
        assert part in counts and node and (part, node) not in seen
        seen.add((part, node))
        capacity = re.fullmatch(r'gpu:(\d+)(?:\(S:[^)]*\))?', gres)
        allocated = re.fullmatch(r'gpu:\(null\):(\d+)\(IDX:[^)]*\)', used)
        assert capacity and allocated, 'Unknown GRES schema: do not infer free cards'
        total, busy = int(capacity[1]), int(allocated[1])
        assert 0 <= busy <= total and total > 0
        counts[part][1] += total
        if state in ('idle', 'mixed'):
            counts[part][0] += total - busy
    assert {part for part, _ in seen} == set(policy.PARTITIONS), 'Native four-partition visibility incomplete'
    return '\n'.join(part + ' ' + str(free) + ' ' + str(total) for part, (free, total) in counts.items())


def main(payload):
    import fcntl  # Remote Linux only; local parser/unit tests do not acquire locks.
    attempt = payload['attempt']
    assert re.fullmatch(r'attempt_[0-9]{3}', attempt)
    base = DEST / 'submit_ops_20261019_v4'
    if payload['action'] == 'reconcile':
        state_path = base / attempt / 'state.json'
        state = json.loads(state_path.read_text()) if state_path.is_file() else {'status': 'ABSENT'}
        print('OPS_RESULT=' + json.dumps(state), flush=True)
        return
    assert payload['action'] == 'run' and payload['previous_job'] == '1714013'
    assert payload['manifest_sha256'] == MANIFEST
    assert digest(payload['policy_source'].encode()) == payload['policy_sha256']
    assert digest(payload['remote_source'].encode()) == payload['remote_source_sha256']
    assert digest((DEST / 'deployment_manifest.json').read_bytes()) == MANIFEST
    prior_root = DEST.parent / 'system_realism_stage2_gpu_pilot_20261019_v1'
    prior_state = json.loads((prior_root / 'submit_ops_20261019_v3/submission_pilot_001.json').read_text())
    assert prior_state['status'] == 'SUBMITTED' and prior_state['job_id'] == '1714013'
    old_base = prior_root / 'submit_ops_20261019_v2'
    if old_base.exists():
        for old_state in old_base.glob('attempt_*/state.json'):
            assert json.loads(old_state.read_text())['status'] == 'PRECHECK_FAILED', 'Older request not reconciled'
        assert json.loads((old_base / 'submission_pilot_001.json').read_text())['status'] == 'PRECHECK_FAILED'
    base.mkdir(exist_ok=True)
    with (base / 'submission.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        global_path = base / 'submission_pilot_001.json'
        if global_path.exists():
            prior = json.loads(global_path.read_text())
            assert prior['status'] == 'PRECHECK_FAILED', 'Existing active/unknown/submitted request: reconcile only'
        run_dir = base / attempt
        run_dir.mkdir()  # Exclusive attempt identity; never rerun the same request.
        (run_dir / 'remote_preflight.py').write_text(payload['remote_source'], encoding='utf-8')
        (run_dir / 'partition_policy.py').write_text(payload['policy_source'], encoding='utf-8')
        atomic_json(run_dir / 'request.json', payload)
        state = dict(status='PRECHECKING', attempt=attempt, remote=str(DEST), previous_job='1714013',
                     manifest_sha256=MANIFEST, previous_snapshot=payload['previous_snapshot'],
                     local_evidence=payload['local_evidence'], helper_hashes=payload['helper_hashes'],
                     timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat())

        def save():
            atomic_json(run_dir / 'state.json', state)
            atomic_json(global_path, state)

        def query(label, command, limit=25):
            try:
                result = subprocess.run(['bash', '-lc', command], capture_output=True, timeout=limit)
                output, error, rc = result.stdout, result.stderr, result.returncode
            except subprocess.TimeoutExpired as exc:
                output, error, rc = exc.stdout or b'', exc.stderr or b'', 124
            (run_dir / (label + '.stdout')).write_bytes(output)
            (run_dir / (label + '.stderr')).write_bytes(error)
            atomic_json(run_dir / (label + '.json'), dict(command=command, returncode=rc))
            print(label, rc, output.decode(errors='replace')[-1000:], error.decode(errors='replace')[-600:], flush=True)
            return rc, output.decode(errors='replace')

        save()
        try:
            policy = types.ModuleType('partition_policy_frozen')
            exec(compile(payload['policy_source'], 'partition_policy.py', 'exec'), policy.__dict__)
            rc, terminal = query('previous_terminal', 'timeout 20s sacct -j 1714013 -X -n -P -o JobID,State,ExitCode')
            assert rc == 0 and any(line.startswith('1714013|FAILED|1:0') for line in terminal.splitlines())
            query('failed_allocation', 'timeout 20s scontrol show job 1714013')
            rc, active = query('active_before', 'timeout 20s squeue -u scxl838 -h -o "%i|%j|%T"')
            assert rc == 0 and not any('realism' in line.lower() for line in active.splitlines())
            rc, resources = query('resources', 'timeout 20s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090')
            assert rc == 0
            try:
                policy.availability(resources)
                resource_source = 'platform complete free/total table'
            except RuntimeError:
                rc, native = query('native_resources', 'timeout 20s /usr/local/bin/slurm/sinfo -N -h '
                                   '-p gpu_5090,hp_5090,gpu_4090,hp_4090 '
                                   '-O Partition:20,NodeList:30,Gres:60,GresUsed:100,StateLong:30')
                assert rc == 0
                resources = native_resource_table(policy, native)
                policy.availability(resources)
                resource_source = 'fresh native Slurm conservative idle/mixed physical GRES; not start guarantee'
                (run_dir / 'native_resource_counts.txt').write_text(resources)
            access = {}
            for part in policy.PARTITIONS:
                account = ' --account=' + policy.PARTITION_ACCOUNTS[part] if part in policy.PARTITION_ACCOUNTS else ''
                exclude = ' --exclude=wqd10nbj01g1' if part.endswith('5090') else ''
                rc, _ = query('access_' + part, 'timeout 12s sbatch --test-only -p ' + part + account +
                              ' --gres=gpu:1 --cpus-per-task=' + str(policy.PARTITION_CPUS[part]) +
                              ' --time=01:00:00' + exclude + ' --wrap=true', 17)
                access[part] = rc
            part, free = select_partition(policy, resources, access)
            for label, root in [('old_dependency', OLD), ('v5_dependency', V5)]:
                rc, _ = query(label, 'cd ' + str(root) + ' && timeout 20s sha256sum -c code_hashes.sha256')
                assert rc == 0, 'Frozen dependency hash check failed'
            for relative, expected in payload['files'].items():
                assert re.fullmatch(r'code/[A-Za-z0-9_.]+', relative)
                assert digest((DEST / relative).read_bytes()) == expected, 'Pilot deployed/local mismatch: ' + relative
            rc, _ = query('pilot_hashes', 'cd ' + str(DEST) + ' && timeout 20s sha256sum -c code_hashes.sha256')
            assert rc == 0
            rc, active = query('active_final', 'timeout 20s squeue -u scxl838 -h -o "%i|%j|%T"')
            assert rc == 0 and not any('realism' in line.lower() for line in active.splitlines())
            state.update(status='SUBMITTING_UNKNOWN', partition=part, cpus=policy.PARTITION_CPUS[part],
                         time_limit='01:00:00', free_counts=free, access_returncodes=access,
                         resource_source=resource_source, scientific_kernels_unchanged=True,
                         excluded_nodes=['wqd10nbj01g1'] if part.endswith('5090') else [],
                         exclusion_reason='Provisional workaround for previous allocation cudaErrorNoDevice; root attribution unresolved')
            save()  # Durable BEFORE sbatch. Any later ambiguity forbids retries.
            account = ' --account=' + policy.PARTITION_ACCOUNTS[part] if part in policy.PARTITION_ACCOUNTS else ''
            exclude = ' --exclude=wqd10nbj01g1' if part.endswith('5090') else ''
            rc, raw = query('sbatch', 'cd ' + str(DEST) + ' && timeout 20s sbatch --parsable -p ' + part +
                            account + exclude + ' --cpus-per-task=' + str(policy.PARTITION_CPUS[part]) + ' code/remote_batch.sbatch')
            job = raw.strip().split(';')[0]
            assert rc == 0 and job.isdigit(), 'Ambiguous sbatch: reconcile durable receipt/log, never retry'
            state.update(status='SUBMITTED', job_id=job)
            save()
        except Exception as exc:
            if state['status'] == 'PRECHECKING':
                state['status'] = 'PRECHECK_FAILED'  # Conclusive: no sbatch reached.
            state['error'] = repr(exc)
            save()
        print('OPS_RESULT=' + json.dumps(state), flush=True)


if __name__ == '__main__':
    main(PAYLOAD)
