"""Pure local submission tests of the final fastenv entry; no network or deletion."""
import contextlib
import io
import json
from unittest.mock import patch
import fastenv_ops_v2 as fast
from build import HERE, OUT, sha, save

if __name__ == '__main__':
    target = OUT / 'fastenv_submission_tests_01'
    target.mkdir(exist_ok=False)
    results = {}
    for name, active, response, dry_error in (('success', '', '654321\n', False),
            ('active', '987|MOCK_OTHER|PENDING\n', '', False),
            ('unknown', '', 'UNRECOGNIZED', False), ('dry_failed', '', '', True)):
        folder = target / name
        folder.mkdir()
        for checksum in ('code_02.sha256', 'fastenv_scripts_v2.sha256'):
            (folder / checksum).write_bytes((OUT / checksum).read_bytes())
        calls = []
        def fake(command, label, limit=45):
            calls.append(label)
            if label == 'fast_active_pre_submit': return active
            if label == 'fast_exact_test_only' and dry_error: raise RuntimeError('MOCK_DENIED')
            if label == 'fast_real_submit':
                assert json.loads((folder / 'smoke_submission.json').read_text())['status'] == 'SUBMITTING_UNKNOWN'
                return response
            return 'OK\n'
        error = None
        with patch.object(fast, 'OUT', folder), patch.object(fast, 'query', fake), contextlib.redirect_stdout(io.StringIO()):
            try: fast.submit()
            except RuntimeError as caught: error = str(caught)
        state = json.loads((folder / 'smoke_submission.json').read_text()) if (folder / 'smoke_submission.json').exists() else None
        if name == 'success':
            assert not error and state['job_id'] == '654321' and state['entry'] == fast.SCRIPT
            assert calls.index('fast_exact_test_only') < calls.index('fast_real_submit')
            assert state['code_checksums_sha256'] == sha(OUT / 'code_02.sha256')
            assert state['local_wait_origin_utc'] == '2026-10-20T07:56:00+00:00'
            with patch.object(fast, 'OUT', folder), patch.object(fast, 'query', side_effect=AssertionError('No query allowed')):
                try: fast.submit()
                except RuntimeError: results['existing_receipt_blocks_retry'] = True
                else: raise AssertionError('Duplicate allowed')
        elif name == 'unknown':
            assert error and state['status'] == 'SUBMITTING_UNKNOWN' and calls.count('fast_real_submit') == 1
        else:
            assert error and state is None and 'fast_real_submit' not in calls
        results[name] = True
    script = (HERE / 'remote_batch_fastenv_v2.sbatch').read_text()
    assert all(text in script for text in ('--gres=gpu:1', '--cpus-per-task=8', '--time=01:00:00',
                                          '--account=scxm685', '--partition=gpu_5090', 'SLURM_SUBMIT_DIR'))
    results['one_GPU_hour_resource_contract'] = True
    save(target / 'report.json', {'pass': all(results.values()), 'tests': results, 'network_requests': 0,
         'real_jobs_created': 0, 'fake_ids_not_actual': ['654321', '987'],
         'source_sha256': sha(HERE / 'fastenv_ops_v2.py')})
    print(json.dumps(results), flush=True)
