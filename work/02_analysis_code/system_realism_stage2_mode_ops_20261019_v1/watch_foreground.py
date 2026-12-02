"""Foreground-only metadata wait for one existing job; never submits/schedules."""
from pathlib import Path
import argparse
import base64
import datetime
import json
import shlex
import subprocess
from submit_once import PILOT, OUT, SSH

REMOTE = r'''
import json,subprocess,time
from pathlib import Path
job=JOB
progress=Path(DEST)/'output/progress.json'
started=time.monotonic();previous=None;last_print=0.
while time.monotonic()-started<3900:
    query=subprocess.run(['timeout','20s','sacct','-j',job,'-X','-n','-P','-o','JobID,State,ExitCode,Elapsed'],capture_output=True,timeout=25)
    rows=[line for line in query.stdout.decode(errors='replace').splitlines() if line.startswith(job+'|')]
    status=rows[0].split('|')[1] if query.returncode==0 and rows else 'UNKNOWN'
    try: current=json.loads(progress.read_text()) if progress.is_file() else None
    except Exception: current=None
    group=(current or {}).get('group')
    marker=(status,group)
    if marker!=previous or time.monotonic()-last_print>90:
        print(json.dumps(dict(state=status,accounting=rows,progress=current)),flush=True)
        previous=marker;last_print=time.monotonic()
    if status in ['COMPLETED','FAILED','CANCELLED','TIMEOUT','OUT_OF_MEMORY','NODE_FAIL','PREEMPTED']:
        break
    time.sleep(30)
else: print('WATCH_LIMIT_NOT_A_TERMINAL_STATE',flush=True)
'''


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path,required=True);args=parser.parse_args()
    state=json.loads(args.receipt.read_text());job=state['job_id'];assert job.isdigit()
    assert state['remote']=='/data/run01/scxl838/'+PILOT.name
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    path=OUT/f'foreground_wait_{job}_{stamp}.log'
    body='JOB='+repr(job)+'\nDEST='+repr(state['remote'])+'\n'+REMOTE
    command='/data/home/scxl838/.conda/envs/tmm5090/bin/python -u -c '+shlex.quote(
        'import base64;exec(base64.b64decode('+repr(base64.b64encode(body.encode()).decode())+'))')
    with path.open('x',encoding='utf-8') as stream:
        stream.write(json.dumps(dict(receipt=str(args.receipt),job_id=job,foreground_only=True,no_submission=True))+'\n')
        stream.flush()
        process=subprocess.Popen(SSH+[command],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
        for line in process.stdout:
            stream.write(line);stream.flush();print(line.rstrip(),flush=True)
        rc=process.wait()
        stream.write('SSH_RETURN_CODE='+str(rc)+'\n')
    if rc:raise SystemExit('UNKNOWN connection; no state/submission mutation')


if __name__=='__main__':main()
