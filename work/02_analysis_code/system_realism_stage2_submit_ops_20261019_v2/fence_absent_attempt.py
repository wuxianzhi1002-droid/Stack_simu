"""Fence a request absent on the server; never cancel or submit a Slurm job."""
from pathlib import Path
import base64
import datetime
import importlib.util
import json
import shlex

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('local_submit', HERE / 'submit_once.py')
local = importlib.util.module_from_spec(spec)
spec.loader.exec_module(local)
pilot_spec = importlib.util.spec_from_file_location('pilot_ops', HERE.parent / 'system_realism_stage2_gpu_pilot_20261019_v1/ops.py')
pilot = importlib.util.module_from_spec(pilot_spec)
pilot_spec.loader.exec_module(pilot)
BODY = '''
from pathlib import Path
import fcntl,json,subprocess
base=Path('/data/run01/scxl838/system_realism_stage2_gpu_pilot_20261019_v1/submit_ops_20261019_v2')
with (base/'submission.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    global_state=json.loads((base/'submission_pilot_001.json').read_text())
    assert global_state['status']=='PRECHECK_FAILED' and global_state['attempt']=='attempt_002'
    target=base/'attempt_003'
    assert not target.exists(), 'Request has appeared: reconcile instead'
    queue=subprocess.run(['timeout','20s','squeue','-u','scxl838','-h','-o','%i|%j|%T'],capture_output=True,timeout=25)
    assert queue.returncode==0 and b'realism' not in queue.stdout.lower()
    target.mkdir()  # A delayed dispatch cannot pass its exclusive mkdir after this fence.
    state=dict(status='PRECHECK_FAILED',attempt='attempt_003',fenced_before_start=True,
               error='Request absent under exclusive lock; directory fenced before any sbatch',
               no_scientific_job_created_or_cancelled=True)
    with (target/'state.json').open('x') as stream:
        json.dump(state,stream,indent=2);stream.flush()
        import os;os.fsync(stream.fileno())
    print('FENCE_RESULT='+json.dumps(state))
'''

if __name__ == '__main__':
    target = local.OUT / 'attempt_003.json'
    assert json.loads(target.read_text())['status'] == 'REQUEST_UNKNOWN'
    command = '/data/home/scxl838/.conda/envs/tmm5090/bin/python -c ' + shlex.quote(
        'import base64;exec(base64.b64decode(' + repr(base64.b64encode(BODY.encode()).decode()) + '))')
    raw = pilot.query(command, 'fence_absent_attempt_003', limit=40)
    rows = [row[len('FENCE_RESULT='):] for row in raw.splitlines() if row.startswith('FENCE_RESULT=')]
    assert len(rows) == 1
    state = json.loads(rows[0])
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    local.write(local.OUT / ('attempt_003_fence_' + stamp + '.json'),
                dict(state=state, source_sha256=local.sha(Path(__file__))), True)
    local.write(target, state)
