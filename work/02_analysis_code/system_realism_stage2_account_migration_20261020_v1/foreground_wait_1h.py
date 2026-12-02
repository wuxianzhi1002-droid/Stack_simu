"""Versioned local continuation with one persisted, non-resetting <=1h wait.

Does not change the deployed science, cancel GPU jobs, create automations,
or restart after timeout. Replacing the previous waiter preserves its start.
"""
from pathlib import Path
import argparse
import datetime as dt
import json
import math
import subprocess
import time
import ops
import workflow

MAX_WAIT_SECONDS = 3600


class WaitLimitReached(RuntimeError):
    """Local waiting ended; remote job status is not a scientific failure."""


class WaitBudget:
    def __init__(self, started_epoch, seconds=MAX_WAIT_SECONDS,
                 wall=time.time, monotonic=time.monotonic, sleep=time.sleep):
        if not math.isfinite(seconds) or not 0 < seconds <= MAX_WAIT_SECONDS:
            raise ValueError('Wait must be positive and at most 3600 seconds')
        if not math.isfinite(started_epoch) or started_epoch > wall() + 1:
            raise ValueError('Wait anchor must be a finite time, not in the future')
        self.deadline = started_epoch + seconds
        self.wall, self.monotonic, self._sleep = wall, monotonic, sleep
        self._initial_remaining = max(0, self.deadline - wall())
        self._monotonic_start = monotonic()

    def remaining(self):
        # Wall-clock rollback may never extend the wait beyond its old budget.
        return max(0, min(self.deadline - self.wall(), self._initial_remaining -
                          (self.monotonic() - self._monotonic_start)))

    def check(self):
        remaining = self.remaining()
        if remaining <= 0:
            raise WaitLimitReached('One-hour wait deadline reached; no automatic restart')
        return remaining

    def timeout(self, requested):
        return min(float(requested), self.check())

    def pause(self, seconds=30):
        self._sleep(self.timeout(seconds))
        self.check()


def bounded_query(query, budget, script, label, timeout=60, **kwargs):
    result = query(script, label, timeout=budget.timeout(timeout), **kwargs)
    budget.check()
    return result


def wait_for_job(receipt, budget, query):
    state = workflow.read(receipt)
    job = str(state['job_id'])
    assert job.isdigit(), 'Unconfirmed receipt; reconcile instead of waiting/resubmitting'
    failures = 0
    while True:
        budget.check()
        try:
            _, text, _ = bounded_query(query, budget, f'''set -e
timeout 15s sacct -X -j {job} -n -P -o JobID,State,ExitCode,Elapsed,NodeList
timeout 15s squeue -j {job} -h -o '%i|%T|%M|%R'
if test -f {ops.REMOTE}/output/migration_control_{job}.json; then printf 'MIGRATION_GATE_SAVED\\n'; fi
if test -f {ops.REMOTE}/output/progress.json; then cat {ops.REMOTE}/output/progress.json; fi
''', 'foreground_1h_status', timeout=45)
            failures = 0
        except WaitLimitReached:
            raise
        except Exception:
            budget.check()
            failures += 1
            if failures >= 3:
                raise RuntimeError('Three status transport failures: UNKNOWN, no resubmission')
            budget.pause()
            continue
        rows = [line.split('|') for line in text.splitlines() if line.startswith(job + '|')]
        accounting = [row for row in rows if len(row) >= 5 and row[2].count(':') == 1]
        if accounting:
            row = accounting[0]
            status = row[1].split()[0].rstrip('+')
            if status in ('COMPLETED', 'FAILED', 'TIMEOUT', 'CANCELLED',
                          'OUT_OF_MEMORY', 'NODE_FAIL', 'PREEMPTED'):
                return dict(job_id=job, state=status, exit_code=row[2], raw=text)
        budget.pause()


def install_wait_policy(budget):
    """Local-only adapter; original files and remote frozen hashes stay intact."""
    original_query, original_save = ops.query, ops.save
    original_guard = workflow.old_guard
    def query(script, label, timeout=60, **kwargs):
        return bounded_query(original_query, budget, script, label, timeout, **kwargs)
    def record(path, value):
        if value.get('status') in ('SUBMITTING_UNKNOWN', 'SUBMITTED'):
            budget.check()
            value = {**value, 'wait_limit_seconds': MAX_WAIT_SECONDS,
                     'wait_deadline_utc': dt.datetime.fromtimestamp(budget.deadline, dt.timezone.utc).isoformat(),
                     'wait_policy_source_sha256': ops.sha(Path(__file__))}
        original_save(path, value)
    def guarded():
        for attempt in range(3):
            # Original guard has a 45s SSH timeout; do not start it without room.
            if budget.check() < 46:
                raise WaitLimitReached('Insufficient time for bounded read-only guard')
            try:
                original_guard()
                budget.check()
                return
            except (AssertionError, subprocess.TimeoutExpired) as error:
                transport = isinstance(error, subprocess.TimeoutExpired) or str(error) == 'Old job state UNKNOWN; do not duplicate'
                if not transport or attempt == 2:
                    raise
                budget.pause()
    ops.query, ops.save = query, record
    workflow.old_guard = guarded
    workflow.wait = lambda receipt: wait_for_job(receipt, budget, original_query)


def parse_utc(value):
    parsed = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        raise ValueError('Explicit UTC offset required')
    return parsed.timestamp()


def main():
    parser = argparse.ArgumentParser()
    anchor = parser.add_mutually_exclusive_group(required=True)
    anchor.add_argument('--anchor-record', type=Path)
    anchor.add_argument('--receipt', type=Path)
    anchor.add_argument('--start-now', action='store_true')
    parser.add_argument('--chunk', type=int, default=1)
    args = parser.parse_args()
    if args.anchor_record:
        start = parse_utc(workflow.read(args.anchor_record)['original_started_utc'])
    elif args.receipt:
        receipt_state = workflow.read(args.receipt)
        # Saved deadline survives process restarts; old receipts use file time.
        start = (parse_utc(receipt_state['wait_deadline_utc']) - MAX_WAIT_SECONDS
                 if 'wait_deadline_utc' in receipt_state else args.receipt.stat().st_mtime)
    else:
        start = time.time()
    budget = WaitBudget(start)
    stamp = dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    directory = ops.OUT / ('foreground_wait_1h_' + stamp)
    directory.mkdir(exist_ok=False)
    ops.save(directory / 'started.json', dict(
        original_started_utc=dt.datetime.fromtimestamp(start, dt.timezone.utc).isoformat(),
        deadline_utc=dt.datetime.fromtimestamp(budget.deadline, dt.timezone.utc).isoformat(),
        max_wait_seconds=MAX_WAIT_SECONDS, source_sha256=ops.sha(Path(__file__)),
        workflow_sha256=ops.sha(Path(workflow.__file__)),
        anchor_record=str(args.anchor_record) if args.anchor_record else None,
        no_automation=True, no_remote_cancel=True, no_restart_at_deadline=True))
    raw_query, raw_save = ops.query, ops.save
    try:
        last, failures = None, 0
        while args.receipt is None:
            budget.check()
            assert not list(ops.OUT.glob('submission_chunk_*.json')), 'Receipt exists: reconcile, never duplicate'
            try:
                _, text, _ = bounded_query(raw_query, budget,
                    "set -e\ntimeout 15s squeue -u scvk030 -h -o '%i|%j|%T|%R'\n",
                    'foreground_1h_queue', timeout=30)
                failures = 0
            except WaitLimitReached:
                raise
            except Exception:
                budget.check()
                failures += 1
                if failures >= 3:
                    raise RuntimeError('Queue UNKNOWN repeatedly; no submission')
                budget.pause()
                continue
            rows = tuple(line for line in text.splitlines() if line.strip())
            if not rows:
                break
            if rows != last:
                print('WAITING_WITHIN_ORIGINAL_1H_DEADLINE ' + json.dumps(rows), flush=True)
                last = rows
                raw_save(directory / ('queue_' + dt.datetime.now().strftime('%H%M%S_%f') + '.json'),
                         dict(rows=rows, remaining_seconds=budget.remaining()))
            budget.pause()
        budget.check()
        install_wait_policy(budget)
        # Full original guards, durable receipt, numerical gates and collection.
        # No blind restart if another task wins a race or submission is unknown.
        workflow.run(args.chunk, args.receipt)
        raw_save(directory / 'completed.json', dict(state='ORIGINAL_WORKFLOW_COMPLETED'))
        return 0
    except WaitLimitReached as error:
        raw_save(directory / 'wait_limit.json', dict(
            state='LOCAL_WAIT_LIMIT_REACHED', message=str(error),
            receipts=[str(path) for path in ops.OUT.glob('submission_chunk_*.json')],
            no_remote_cancellation=True, no_automatic_resubmission=True,
            scientific_failure=False, stopped_at_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
        print('WAIT_LIMIT_REACHED_NO_CANCEL_NO_RESTART', flush=True)
        return 2
    except Exception as error:
        raw_save(directory / 'stopped.json', dict(state='STOPPED_REQUIRES_INVESTIGATION',
            type=type(error).__name__, message=str(error), no_automatic_resubmission=True))
        raise


if __name__ == '__main__':
    raise SystemExit(main())
