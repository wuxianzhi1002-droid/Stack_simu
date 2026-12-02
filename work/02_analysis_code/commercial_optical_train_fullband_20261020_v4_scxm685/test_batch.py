"""Pure local gate tests of first fullband submission; no real scheduler calls."""
import contextlib
import io
import json
from unittest.mock import patch
import batch_ops as batch
from build import OUT, HERE, save, sha

if __name__ == '__main__':
    job, checked = batch.gate()
    target = OUT / 'batch_submission_tests_01'
    target.mkdir(exist_ok=False)
    results = {'actual_completed_smoke_and_array_hash_gate': True}
    for name, active, prior_ok, response in (('success', '', True, '123987\n'),
            ('other_active', '456|MOCK_OTHER|RUNNING\n', True, ''),
            ('prior_unknown', '', False, ''), ('unknown_submit', '', True, 'UNKNOWN')):
        folder = target / name
        folder.mkdir()
        for filename in ('code_02.sha256', 'fastenv_scripts_v2.sha256', 'full_input_01.sha256',
                         'inputs_initial_01.json', f'smoke_readback_{job}.json'):
            (folder / filename).write_bytes((OUT / filename).read_bytes())
        calls = []
        def fake(command, label, limit=45):
            calls.append(label)
            if label == 'batch_prior_terminal': return f'{job}|COMPLETED|0:0\n' if prior_ok else ''
            if label == 'batch_active_pre_submit': return active
            if label == 'batch_real_submit':
                assert json.loads((folder / batch.RECEIPT).read_text())['status'] == 'SUBMITTING_UNKNOWN'
                return response
            return 'OK\n'
        error = None
        with patch.object(batch, 'OUT', folder), patch.object(batch, 'gate', return_value=(job, checked)), \
             patch.object(batch, 'query', fake), contextlib.redirect_stdout(io.StringIO()):
            try: batch.submit()
            except RuntimeError as caught: error = str(caught)
        state = json.loads((folder / batch.RECEIPT).read_text()) if (folder / batch.RECEIPT).exists() else None
        if name == 'success':
            assert not error and state['job_id'] == '123987' and state['mode'] == 'batch'
            assert state['gpus'] == 1 and state['time_limit'] == '01:00:00' and state['soft_compute_budget_seconds'] == 3180
            assert state['requested_wavelength_order_groups'] == 189 and state['finalize_requested'] is False
            assert calls.index('batch_exact_test_only') < calls.index('batch_real_submit')
            with patch.object(batch, 'OUT', folder), patch.object(batch, 'query', side_effect=AssertionError('No query allowed')):
                try: batch.submit()
                except RuntimeError: results['existing_receipt_blocks_retry'] = True
                else: raise AssertionError('Duplicate allowed')
        elif name == 'unknown_submit':
            assert error and state['status'] == 'SUBMITTING_UNKNOWN' and calls.count('batch_real_submit') == 1
        else:
            assert error and state is None and 'batch_real_submit' not in calls
        results[name] = True
    assert 'JOB_MODE=batch' in batch.EXPORT and 'FINALIZE=0' in batch.EXPORT
    results['batch_export_contract'] = True
    save(target / 'report.json', {'pass': all(results.values()), 'tests': results, 'network_requests': 0,
         'real_jobs_created': 0, 'mock_ids_not_actual': ['123987', '456'], 'source_sha256': sha(HERE / 'batch_ops.py')})
    print(json.dumps(results), flush=True)
