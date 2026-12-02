"""Foreground launcher: retry only the read-only old-cluster transport guard.

No retry is permitted after an unknown real submission. The underlying
workflow persists a receipt before sbatch and enforces every numeric gate.
"""
from pathlib import Path
import argparse
import datetime
import subprocess
import time
import ops
import workflow


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--chunk',type=int,default=1)
    parser.add_argument('--receipt',type=Path);args=parser.parse_args()
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    ops.save(ops.OUT/('foreground_launch_'+stamp+'.json'),dict(chunk=args.chunk,
             receipt=None if args.receipt is None else str(args.receipt),source_sha256=ops.sha(Path(__file__)),
             workflow_sha256=ops.sha(Path(workflow.__file__)),read_only_guard_retries=3,interval_seconds=30,
             no_timer_or_automation=True))
    original=workflow.old_guard
    def guarded():
        for attempt in range(3):
            try:
                original();return
            except (AssertionError,subprocess.TimeoutExpired) as error:
                transport=isinstance(error,subprocess.TimeoutExpired) or str(error)=='Old job state UNKNOWN; do not duplicate'
                if not transport or attempt==2:raise
                print('OLD_READ_ONLY_GUARD_TRANSPORT_RETRY '+str(attempt+1),flush=True)
                time.sleep(30)
    workflow.old_guard=guarded
    save=ops.save
    def record(path,value):
        if value.get('status')=='SUBMITTING_UNKNOWN':value={**value,'launcher_source_sha256':ops.sha(Path(__file__))}
        save(path,value)
    ops.save=record
    workflow.run(args.chunk,args.receipt)


if __name__=='__main__':main()
