"""Serialize behind existing account jobs; no timer, cancellation or duplicate.

This is one local foreground process. Only when the user's new-account queue
is empty does it invoke the original guarded continuation. An unknown real
submission or an execution/scientific failure is never retried here.
"""
from pathlib import Path
import datetime
import json
import subprocess
import sys
import time
import ops


def active():
    _,text,_=ops.query("set -e\ntimeout 15s squeue -u scvk030 -h -o '%i|%j|%T|%R'\n",'deferred_queue',timeout=30)
    return [line for line in text.splitlines() if line.strip()]


def main():
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    directory=ops.OUT/('deferred_foreground_'+stamp);directory.mkdir(exist_ok=False)
    ops.save(directory/'started.json',dict(source_sha256=ops.sha(Path(__file__)),source=str(Path(__file__)),
         reason='Existing unrelated commercial-v3-smoke job 277248; preserve its ordering and keep one queued science job',
         parent_workflow='start_foreground_v2.py',no_automation=True,no_cancel_or_priority_change=True,
         wait_limit_hours=12,seed_groups=95,seed_modes=2519))
    started=time.monotonic();last=None;failures=0
    while time.monotonic()-started<12*3600:
        try:rows=active();failures=0
        except Exception:
            failures+=1
            if failures>=3:raise RuntimeError('Queue UNKNOWN repeatedly; no continuation submitted')
            time.sleep(30);continue
        if rows:
            state=tuple(rows)
            if state!=last:
                print('DEFERRED_BEHIND_EXISTING_JOBS '+json.dumps(rows),flush=True)
                ops.save(directory/('waiting_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json'),dict(active_jobs=rows))
                last=state
            time.sleep(30);continue
        assert not list(ops.OUT.glob('submission_chunk_*.json')), 'Receipt exists: reconcile instead of launching again'
        print('QUEUE_EMPTY_STARTING_GUARDED_CONTINUATION',flush=True)
        command=[sys.executable,str(ops.HERE/'start_foreground_v2.py'),'--chunk','1']
        index=len(list(directory.glob('launch_*.json')))+1
        ops.save(directory/f'launch_{index:03d}.json',dict(command=command,launcher_sha256=ops.sha(ops.HERE/'start_foreground_v2.py')))
        with (directory/f'launch_{index:03d}.stdout').open('xb') as output,(directory/f'launch_{index:03d}.stderr').open('xb') as error:
            result=subprocess.run(command,stdout=output,stderr=error)
        if result.returncode==0:
            ops.save(directory/'completed.json',dict(state='ORIGINAL_150_GROUP_WORKFLOW_FINISHED',returncode=0));return
        if list(ops.OUT.glob('submission_chunk_*.json')):
            ops.save(directory/'stopped.json',dict(state='RECEIPT_EXISTS_AFTER_STOP_RECONCILE_OR_INVESTIGATE',returncode=result.returncode))
            raise RuntimeError('A real/unknown submission or scientific failure exists; never relaunch blindly')
        # No receipt means sbatch was not reached. If another project won the
        # queue during precheck, defer again; otherwise require investigation.
        if active():
            print('OTHER_JOB_ARRIVED_DURING_PRECHECK_DEFER_AGAIN',flush=True);time.sleep(30);continue
        ops.save(directory/'stopped.json',dict(state='PRECHECK_FAILED_WITHOUT_ACTIVE_OTHER_JOB',returncode=result.returncode))
        raise RuntimeError('Precheck failed for another reason; inspect preserved child logs')
    ops.save(directory/'wait_limit.json',dict(state='QUEUE_NOT_AVAILABLE_WITHIN_12_HOURS',no_submission=True))


if __name__=='__main__':main()
