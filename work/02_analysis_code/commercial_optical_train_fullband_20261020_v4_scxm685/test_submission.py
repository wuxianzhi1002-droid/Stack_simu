"""Pure local fake-query tests; no network, GPU, real sbatch, or deletion."""
import contextlib
import io
import json
from pathlib import Path
from unittest.mock import patch
import ops
from build import OUT, HERE, save, sha

if __name__ == '__main__':
    target = OUT / 'submission_tests_01'
    target.mkdir(exist_ok=False)
    results = {}

    def exercise(name, active='', dry_failure=False, response='123456\n'):
        folder = target / name
        folder.mkdir()
        (folder / 'code.sha256').write_bytes((OUT / 'code.sha256').read_bytes())
        calls = []
        def fake_query(command, label, limit=45):
            calls.append(label)
            if label == 'active_pre_submit': return active
            if label == 'exact_test_only' and dry_failure: raise RuntimeError('MOCK permission failure')
            if label == 'real_submit':
                assert json.loads((folder / 'smoke_submission.json').read_text())['status'] == 'SUBMITTING_UNKNOWN'
                return response
            return 'OK\n'
        capture = io.StringIO()
        error = None
        with patch.object(ops, 'OUT', folder), patch.object(ops, 'query', fake_query), contextlib.redirect_stdout(capture):
            try: ops.submit()
            except RuntimeError as caught: error = str(caught)
        saved = json.loads((folder / 'smoke_submission.json').read_text()) if (folder / 'smoke_submission.json').exists() else None
        return folder, calls, error, saved, capture.getvalue()

    folder, calls, error, state, output = exercise('mock_success')
    assert not error and state['job_id'] == '123456' and state['gpus'] == 1 and state['time_limit'] == '01:00:00'
    assert state['code_checksums_sha256'] == sha(OUT / 'code_02.sha256')
    assert calls.index('exact_test_only') < calls.index('real_submit')
    assert state['local_wait_origin_utc'] == '2026-10-20T07:56:00+00:00'
    results['success_mock_only'] = True
    with patch.object(ops, 'OUT', folder), patch.object(ops, 'query', side_effect=AssertionError('No query permitted')):
        try: ops.submit()
        except RuntimeError: results['existing_receipt_blocks_retries'] = True
        else: raise AssertionError('Duplicate not blocked')
    _, calls, error, state, _ = exercise('active_account', active='987|MOCK other task|PENDING\n')
    assert error and state is None and calls == ['active_pre_submit']
    results['other_job_prevents_second_allocation'] = True
    _, calls, error, state, _ = exercise('dry_rejected', dry_failure=True)
    assert error and state is None and 'real_submit' not in calls
    results['dry_rejection_never_submits'] = True
    _, calls, error, state, _ = exercise('unknown_response', response='NO_PARSEABLE_RECEIPT')
    assert error and state['status'] == 'SUBMITTING_UNKNOWN' and calls.count('real_submit') == 1
    results['unknown_response_preserved_no_retry'] = True
    text = (HERE / 'remote_batch.sbatch').read_text()
    for required in ('--partition=gpu_5090', '--account=scxm685', '--gres=gpu:1', '--cpus-per-task=8',
                     '--time=01:00:00', 'SLURM_SUBMIT_DIR', 'sha256sum -c code.sha256'):
        assert required in text
    results['actual_cluster_one_hour_resource_contract'] = True
    report = {'pass': all(results.values()), 'tests': results, 'network_requests': 0, 'real_jobs_created': 0,
              'fake_job_ids_not_actual': ['123456', '987'], 'ops_source_sha256': sha(HERE / 'ops.py')}
    save(target / 'report.json', report)
    print(json.dumps(report), flush=True)
