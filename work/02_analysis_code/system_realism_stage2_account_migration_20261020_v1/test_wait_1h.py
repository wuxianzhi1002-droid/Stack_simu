"""Deterministic local wait tests; no SSH, submit, cancellation or long sleeps."""
from pathlib import Path
import argparse
import datetime
import io
import json
import sys
import unittest
from unittest.mock import Mock, patch
import foreground_wait_1h as target


class Clock:
    def __init__(self, now=10000):
        self.now, self.elapsed = now, 0
    def wall(self): return self.now
    def monotonic(self): return self.elapsed
    def advance(self, seconds):
        self.now += seconds
        self.elapsed += seconds
    def budget(self, start=None, seconds=3600):
        return target.WaitBudget(self.now if start is None else start, seconds,
                                 self.wall, self.monotonic, self.advance)


class WaitTests(unittest.TestCase):
    def test_over_one_hour_rejected(self):
        with self.assertRaises(ValueError): Clock().budget(seconds=3601)
    def test_elapsed_time_preserved(self):
        self.assertEqual(Clock().budget(start=9400).remaining(), 3000)
    def test_expired_restart_stops_immediately(self):
        with self.assertRaises(target.WaitLimitReached): Clock().budget(start=6399).check()
    def test_deadline_inclusive(self):
        clock = Clock(); budget = clock.budget()
        clock.advance(3599); self.assertEqual(budget.check(), 1)
        clock.advance(1)
        with self.assertRaises(target.WaitLimitReached): budget.check()
    def test_sleep_clipped_not_reset(self):
        clock = Clock(); budget = clock.budget(start=6405)
        with self.assertRaises(target.WaitLimitReached): budget.pause(30)
        self.assertEqual(clock.elapsed, 5)
    def test_clock_rollback_does_not_extend(self):
        clock = Clock(); budget = clock.budget()
        clock.advance(100); clock.now -= 1000
        self.assertEqual(budget.remaining(), 3500)
    def test_query_timeout_clipped(self):
        clock = Clock(); query = Mock(return_value=(0, '', ''))
        target.bounded_query(query, clock.budget(start=6402), 'script', 'test', timeout=45)
        self.assertEqual(query.call_args.kwargs['timeout'], 2)
    def test_query_delay_cannot_start_another_wait(self):
        clock = Clock(); budget = clock.budget(start=6402)
        def query(*args, **kwargs):
            clock.advance(2); return (0, '', '')
        with self.assertRaises(target.WaitLimitReached):
            target.bounded_query(query, budget, '', 'test')
    def test_terminal_accounting(self):
        query = Mock(return_value=(0, '123|COMPLETED|0:0|00:52:00|node\n', ''))
        with patch.object(target.workflow, 'read', return_value={'job_id': '123'}):
            value = target.wait_for_job(Path('unused'), Clock().budget(), query)
        self.assertEqual(value['state'], 'COMPLETED')
    def test_pending_wait_expires_without_submit_or_cancel(self):
        clock = Clock(); query = Mock(return_value=(0, '123|PENDING|0:0|00:00:00|None\n', ''))
        with patch.object(target.workflow, 'read', return_value={'job_id': '123'}), \
             patch.object(target.workflow, 'submit') as submit:
            with self.assertRaises(target.WaitLimitReached):
                target.wait_for_job(Path('unused'), clock.budget(start=6401), query)
            submit.assert_not_called()
        self.assertEqual(query.call_count, 1)
        self.assertNotIn('scancel', query.call_args.args[0])
    def test_unknown_retries_do_not_reset_deadline(self):
        clock = Clock(); query = Mock(side_effect=RuntimeError('SSH UNKNOWN'))
        with patch.object(target.workflow, 'read', return_value={'job_id': '123'}):
            with self.assertRaises(target.WaitLimitReached):
                target.wait_for_job(Path('unused'), clock.budget(start=6410), query)
        self.assertEqual(clock.elapsed, 10)
    def test_running_deadline_does_not_cancel_gpu(self):
        clock = Clock(); query = Mock(return_value=(0, '123|RUNNING|0:0|00:00:10|node\n', ''))
        with patch.object(target.workflow, 'read', return_value={'job_id': '123'}):
            with self.assertRaises(target.WaitLimitReached):
                target.wait_for_job(Path('unused'), clock.budget(start=6401), query)
        self.assertNotIn('scancel', query.call_args.args[0])
    def test_adapter_caps_original_queries(self):
        query = Mock(return_value=(0, '', ''))
        clock = Clock(); budget = clock.budget(start=6402)
        with patch.object(target.ops, 'query', query), patch.object(target.ops, 'save'), \
             patch.object(target.workflow, 'old_guard'), patch.object(target.workflow, 'wait'):
            target.install_wait_policy(budget)
            target.ops.query('read only', 'test', timeout=240)
        self.assertEqual(query.call_args.kwargs['timeout'], 2)
    def test_adapter_receipt_preserves_deadline(self):
        save = Mock(); budget = Clock().budget(start=9400)
        with patch.object(target.ops, 'query'), patch.object(target.ops, 'save', save), \
             patch.object(target.ops, 'sha', return_value='mock-sha'), \
             patch.object(target.workflow, 'old_guard'), patch.object(target.workflow, 'wait'):
            target.install_wait_policy(budget)
            target.ops.save(Path('receipt'), {'status': 'SUBMITTING_UNKNOWN'})
        self.assertEqual(save.call_args.args[1]['wait_limit_seconds'], 3600)
        self.assertEqual(target.parse_utc(save.call_args.args[1]['wait_deadline_utc']), 13000)
    def test_expired_adapter_refuses_new_receipt(self):
        save = Mock(); budget = Clock().budget(start=6399)
        with patch.object(target.ops, 'query'), patch.object(target.ops, 'save', save), \
             patch.object(target.workflow, 'old_guard'), patch.object(target.workflow, 'wait'):
            target.install_wait_policy(budget)
            with self.assertRaises(target.WaitLimitReached):
                target.ops.save(Path('receipt'), {'status': 'SUBMITTING_UNKNOWN'})
        save.assert_not_called()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(WaitTests))
    print(log.getvalue(), end='')
    if args.report:
        args.report.mkdir(exist_ok=False)
        (args.report / 'tests.stdout').write_text(log.getvalue(), encoding='utf-8')
        target.ops.save(args.report / 'tests.json', dict(
            passed=result.wasSuccessful(), tests=result.testsRun, failures=len(result.failures),
            errors=len(result.errors), no_network=True, no_submission=True,
            command=sys.argv, python=sys.version, working_directory=str(Path.cwd()),
            recorded_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            source_sha256=target.ops.sha(Path(__file__)),
            wait_policy_sha256=target.ops.sha(Path(target.__file__))))
    raise SystemExit(0 if result.wasSuccessful() else 1)
