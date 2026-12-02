"""Independent process supervisor; does not change simulation equations/settings."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01'
RUNNER=Path(__file__).with_name('run.py')
STAMP=datetime.datetime.now().strftime('%Y%m%dT%H%M%S')
STATUS=OUT/f'launcher_restart_{STAMP}.json'
STDOUT=OUT/f'launcher_restart_{STAMP}_stdout.log'
STDERR=OUT/f'launcher_restart_{STAMP}_stderr.log'
state=dict(supervisor_pid=os.getpid(),runner=str(RUNNER),
           runner_sha256=hashlib.sha256(RUNNER.read_bytes()).hexdigest(),
           started_local=datetime.datetime.now().isoformat(),stdout_log=str(STDOUT),stderr_log=str(STDERR))

def save(**fields):
    state.update(fields,heartbeat_local=datetime.datetime.now().isoformat())
    temporary=STATUS.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
    temporary.replace(STATUS)

def main():
    with STDOUT.open('w',encoding='utf-8') as output, STDERR.open('w',encoding='utf-8') as error:
        child=subprocess.Popen([sys.executable,'-u',str(RUNNER)],cwd=RUNNER.parent,
                               stdout=output,stderr=error,creationflags=subprocess.CREATE_NO_WINDOW)
        save(status='running',child_pid=child.pid)
        while True:
            try:
                code=child.wait(timeout=30)
                break
            except subprocess.TimeoutExpired:
                save(status='running')
        save(status='exited',exit_code=code,exit_code_hex=f'0x{code & 0xffffffff:08X}',
             finished_local=datetime.datetime.now().isoformat())
        return code

if __name__=='__main__':
    try: sys.exit(main())
    except Exception as exc:
        save(status='supervisor_failed',error=repr(exc),traceback=traceback.format_exc())
        raise
