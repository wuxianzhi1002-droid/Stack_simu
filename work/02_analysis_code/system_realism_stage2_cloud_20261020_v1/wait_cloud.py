"""Foreground read-only monitoring with a fixed one-hour user-resume anchor."""
from pathlib import Path
import datetime as dt
import json
import subprocess
import sys
import time
import cloud_ops as ops

ANCHOR=dt.datetime.fromisoformat('2026-10-20T12:32:04+00:00').timestamp()
DEADLINE=ANCHOR+3600

def status(run):
    request=f'''set -eu
cd {ops.REMOTE}
python3 - <<'PY'
from pathlib import Path
import json,os,time
root=Path('.');run='{run}';out=root/'payload/output'
result=dict(run_id=run,epoch=time.time(),scheduler='none')
exitfile=root/('run_'+run+'.exit')
result['exitcode']=int(exitfile.read_text().strip()) if exitfile.exists() else None
for key,path in [('progress',out/'progress.json'),('cpu_gpu',out/('cloud_cpu_gpu_'+run+'.json')),
                 ('migration_control',out/('migration_control_'+run+'.json')),('failure',out/('cloud_failure_'+run+'.json'))]:
    if path.exists():
        value=json.loads(path.read_text());result[key]=value
result['complete_group_files']=len(list((out/'groups').glob('*.json')))
result['complete_cache_files']=len(list((out/'mode_cache').glob('*/result.json')))
print(json.dumps(result))
PY
'''
    return json.loads(ops.query('foreground_status',request,timeout=min(40,max(1,int(DEADLINE-time.time())))))

def main():
    run=json.loads((ops.OUT/'cloud_run_001.receipt.json').read_text())['run_id']
    authority=ops.OUT/'foreground_wait_authority.json'
    if not authority.exists():ops.save(authority,dict(run_id=run,anchor_epoch=ANCHOR,deadline_epoch=DEADLINE,
                   maximum_wait_seconds=3600,reconnect_does_not_reset=True,scheduled_automation=False))
    old=json.loads(authority.read_text());assert old['deadline_epoch']==DEADLINE and old['run_id']==run
    while time.time()<DEADLINE:
        try:
            value=status(run)
            print(json.dumps(value),flush=True)
            if value['exitcode'] is not None:
                subprocess.run([sys.executable,str(ops.HERE/'collect_cloud.py')],check=True)
                return
        except Exception as error:
            print('STATUS_UNKNOWN_NO_RELAUNCH '+str(error),flush=True)
        time.sleep(max(0,min(30,DEADLINE-time.time())))
    print('ONE_HOUR_WAIT_LIMIT_NO_CANCEL_NO_RELAUNCH',flush=True)

if __name__=='__main__':main()
