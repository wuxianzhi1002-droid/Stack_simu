"""Freeze node-local environment entry; exact single-copy submit and <=1h wait."""
from pathlib import Path
import argparse
import datetime as dt
import json
import ops
import continue_run

RECEIPT=ops.OUT/'submission_node_v3_001.json'


def deploy():
    assert not RECEIPT.exists(),'Existing receipt: status/reconcile instead of deploy'
    continue_run.deploy()
    _,text,_=ops.query(f'''set -e
cd {ops.REMOTE}
test -f ENVIRONMENT_READY
sha256sum -c environment_node_v3.sha256
cat environment_node_v3.sha256
test ! -e code/remote_batch_node_v3.sbatch
''','node_runtime_predeploy',timeout=180)
    rows=[line.split() for line in text.splitlines() if line.endswith('environment_node_v3.tar.gz') and len(line.split())==2]
    assert len(rows)==1 and len(rows[0][0])==64
    env_hash=rows[0][0]
    batch=ops.HERE/'remote_batch_node_v3.sbatch'
    hash_file=ops.OUT/'node_runtime.sha256'
    hash_file.write_bytes((env_hash+'  environment_node_v3.tar.gz\n'+ops.sha(batch)+'  code/remote_batch_node_v3.sbatch\n').encode())
    ops.upload_file(batch,ops.REMOTE+'/code/remote_batch_node_v3.sbatch','node_batch_upload')
    ops.upload_file(hash_file,ops.REMOTE+'/node_runtime.sha256','node_hash_upload')
    ops.query(f'''set -e
cd {ops.REMOTE}
sha256sum -c node_runtime.sha256
bash -n code/remote_batch_node_v3.sbatch
''','node_runtime_hash_check',timeout=180)
    ops.save(ops.OUT/'node_runtime_manifest.json',dict(environment_archive_sha256=env_hash,
        actual_batch_sha256=ops.sha(batch),runtime_hashes_sha256=ops.sha(hash_file),
        base_bundle_manifest_sha256=ops.sha(ops.OUT/'bundle_manifest.json'),
        source_sha256=ops.sha(Path(__file__)),scientific_driver_sha256=ops.sha(ops.PRIOR/'driver.py'),
        no_physics_change=True,temporary_compute_environment_only=True))


def submit():
    assert not RECEIPT.exists(),'Existing receipt: status/reconcile only'
    assert not (ops.OUT/'submission_chunk_001.json').exists(),'Another original-entry receipt exists; reconcile'
    manifest=ops.read(ops.OUT/'node_runtime_manifest.json')
    assert manifest['actual_batch_sha256']==ops.sha(ops.HERE/'remote_batch_node_v3.sbatch')
    continue_run.previous_guard()
    ops.query(f'''set -e
test "$(id -un)" = scxm685
date -Is
timeout 15s scontrol ping
active=$(timeout 15s squeue -u scxm685 -h -o '%i|%j|%T')
printf '%s\n' "$active"
if printf '%s' "$active" | grep -Fqi 'realism-stage2'; then exit 21; fi
timeout 15s sinfo -p gpu_5090
cd {ops.REMOTE}
test -f PACKAGE_READY
test -f ENVIRONMENT_READY
sha256sum -c package_hashes.sha256
sha256sum -c node_runtime.sha256
bash -n code/remote_batch_node_v3.sbatch
timeout 20s sbatch --test-only -p gpu_5090 -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch_node_v3.sbatch
''','node_submission_precheck',timeout=240)
    now=dt.datetime.now(dt.timezone.utc)
    state=dict(status='SUBMITTING_UNKNOWN',remote=ops.REMOTE,account='scxm685',partition='gpu_5090',
        gpus=1,cpus=8,time_limit='01:00:00',maximum_wait_seconds=3600,
        submitted_at_utc=now.isoformat(),wait_deadline_utc=(now+dt.timedelta(seconds=3600)).isoformat(),
        node_runtime_manifest_sha256=ops.sha(ops.OUT/'node_runtime_manifest.json'),
        base_bundle_manifest_sha256=ops.sha(ops.OUT/'bundle_manifest.json'),
        source_sha256=ops.sha(Path(__file__)),seed_groups=106,seed_cache=3530)
    ops.save(RECEIPT,state)
    _,raw,_=ops.query(f'''set -e
cd {ops.REMOTE}
exec 9>submission.lock
flock -n 9
active=$(timeout 15s squeue -u scxm685 -h -o '%i|%j|%T')
if printf '%s' "$active" | grep -Fqi 'realism-stage2'; then exit 21; fi
mkdir receipt_node_v3_001
printf '%s\n' SUBMITTING_UNKNOWN > receipt_node_v3_001/state
job=$(sbatch --parsable -p gpu_5090 -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch_node_v3.sbatch)
printf '%s\n' "$job" > receipt_node_v3_001/jobid
printf 'SUBMITTED_JOB=%s\n' "$job"
''','unique_node_v3_submit',timeout=70)
    jobs=[line.split('=',1)[1].split(';')[0] for line in raw.splitlines() if line.startswith('SUBMITTED_JOB=')]
    assert len(jobs)==1 and jobs[0].isdigit(),'Unknown response: reconcile remote receipt, never repeat submit'
    state.update(status='SUBMITTED',job_id=jobs[0]);temporary=RECEIPT.with_suffix('.confirmed.json')
    ops.save(temporary,state);temporary.replace(RECEIPT)
    print(json.dumps(state),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['deploy','submit','status','wait','collect'])
    action=parser.parse_args().action
    continue_run.RECEIPT=RECEIPT
    if action=='deploy':deploy()
    elif action=='submit':submit()
    elif action=='collect':
        _,raw,_=continue_run.status();result=continue_run.terminal(raw,str(ops.read(RECEIPT)['job_id']))
        assert result,'Not confirmed terminal';continue_run.collect(result)
    else:getattr(continue_run,action)()


if __name__=='__main__':main()
