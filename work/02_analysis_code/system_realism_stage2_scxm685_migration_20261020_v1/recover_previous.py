"""Read-only recovery of completed previous-account job; never submit there."""
from pathlib import Path
import datetime
import importlib.util
import json
import sys
import probe


def main():
    old = probe.ROOT / 'work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1'
    sys.path.insert(0, str(old))
    spec = importlib.util.spec_from_file_location('prior_migration_workflow', old/'workflow.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    receipt = module.ops.OUT / 'submission_chunk_001.json'
    job = str(module.read(receipt)['job_id'])
    assert job == '277286'
    _, raw, _ = module.ops.query(f'''set -e
date -Is
timeout 15s squeue -u scvk030 -h -o '%i|%j|%T'
printf 'ACCOUNTING\n'
timeout 15s sacct -X -j {job} -n -P -o JobID,State,ExitCode,Elapsed,Start,End,NodeList
''', 'old_terminal_recovery', timeout=45)
    rows = [line.split('|') for line in raw.splitlines() if line.startswith(job+'|')]
    rows = [row for row in rows if len(row) >= 7]
    assert len(rows) == 1 and rows[0][1] == 'COMPLETED' and rows[0][2] == '0:0', 'Old job not confirmed successful terminal'
    terminal = dict(job_id=job, state=rows[0][1], exit_code=rows[0][2], raw=raw)
    snapshot, report = module.collect(receipt, terminal)
    result = dict(old_job=job, old_receipt=str(receipt), snapshot=str(snapshot),
        completed_groups=report['completed_groups'], mode_cache_entries=report['mode_cache_entries'],
        continuation=report['continuation'], scientific_readback_passed=report['passed'],
        source_sha256=probe.sha(Path(__file__)), old_workflow_sha256=probe.sha(old/'workflow.py'),
        no_submission=True, timestamp=datetime.datetime.now().astimezone().isoformat())
    target = probe.OUT / ('previous_recovered_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.json')
    with target.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
