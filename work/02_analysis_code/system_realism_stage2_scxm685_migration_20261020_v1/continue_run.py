"""One new-account chunk: guarded submit, <=1h foreground wait and readback."""
from pathlib import Path
from types import SimpleNamespace
import argparse
import datetime as dt
import importlib.util
import json
import sys
import ops

RECEIPT=ops.OUT/'submission_chunk_001.json'


def deploy():
    manifest=ops.read(ops.OUT/'bundle_manifest.json');bundle=ops.OUT/'bundle.tar.gz'
    assert ops.sha(bundle)==manifest['bundle_sha256']
    _,state,_=ops.query(f'if test -f {ops.REMOTE}/PACKAGE_READY; then echo READY; elif test -e {ops.REMOTE}/bundle.tar.gz; then echo INCOMPLETE; else echo ABSENT; fi\n','deployment_probe')
    if state.strip()=='READY':
        ops.query(f'cd {ops.REMOTE}\nsha256sum -c package_hashes.sha256\n','package_recheck',timeout=240);return
    assert state.strip()=='ABSENT','Existing partial deployment: investigate, never overwrite'
    ops.upload_file(bundle,ops.REMOTE+'/bundle.tar.gz','bundle_upload')
    ops.query(f'''set -e
test "$(id -un)" = scxm685
cd {ops.REMOTE}
test -f ENVIRONMENT_READY
printf '%s  bundle.tar.gz\n' '{ops.sha(bundle)}' | sha256sum -c -
tar -xzf bundle.tar.gz --keep-old-files
sha256sum -c package_hashes.sha256
printf '%s\n' '{ops.sha(ops.OUT/'bundle_manifest.json')}' > PACKAGE_READY
''','deployment_hash_check',timeout=240)


def previous_guard():
    snapshot=ops.ROOT/ops.CONFIG['previous_snapshot']
    report=ops.read(snapshot/'migration_readback.json')
    assert report['passed'] and report['completed_groups']==106 and report['mode_cache_entries']==3530
    assert not report['continuation']['failed_sampled_convergence']
    spec=importlib.util.spec_from_file_location('prior_readonly_ops',ops.PRIOR/'ops.py')
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    _,text,_=old.query('set -e\ntimeout 15s squeue -u scvk030 -h -o "%i|%j|%T"\nprintf TERMINAL\\n\ntimeout 15s sacct -X -j 277286 -n -P -o JobID,State,ExitCode\n','new_account_previous_guard',timeout=40)
    assert '277286|COMPLETED|0:0' in text and 'realism-stage2' not in text


def submit():
    assert not RECEIPT.exists(),'Receipt exists: status/reconcile only'
    manifest=ops.read(ops.OUT/'bundle_manifest.json')
    assert manifest['local_helpers']['config.json']==ops.sha(ops.HERE/'config.json')
    assert manifest['local_helpers']['remote_batch.sbatch']==ops.sha(ops.HERE/'remote_batch.sbatch')
    previous_guard()
    ops.query(f'''set -e
test "$(id -un)" = scxm685
timeout 15s scontrol ping
active=$(timeout 15s squeue -u scxm685 -h -o '%i|%j|%T')
printf '%s\n' "$active"
test -z "$active"
timeout 15s sinfo -p gpu_5090
cd {ops.REMOTE}
test -f PACKAGE_READY
test -f ENVIRONMENT_READY
sha256sum -c package_hashes.sha256
timeout 20s sbatch --test-only -p gpu_5090 -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch.sbatch
''','submission_precheck',timeout=240)
    now=dt.datetime.now(dt.timezone.utc)
    state=dict(status='SUBMITTING_UNKNOWN',remote=ops.REMOTE,account='scxm685',partition='gpu_5090',
        gpus=1,cpus=8,time_limit='01:00:00',submitted_at_utc=now.isoformat(),
        wait_deadline_utc=(now+dt.timedelta(seconds=3600)).isoformat(),maximum_wait_seconds=3600,
        bundle_manifest_sha256=ops.sha(ops.OUT/'bundle_manifest.json'),
        config_sha256=ops.sha(ops.HERE/'config.json'),submit_source_sha256=ops.sha(Path(__file__)))
    ops.save(RECEIPT,state)
    _,raw,_=ops.query(f'''set -e
cd {ops.REMOTE}
exec 9>submission.lock
flock -n 9
test -z "$(timeout 15s squeue -u scxm685 -h -o '%i|%j|%T')"
mkdir receipt_chunk001
printf '%s\n' SUBMITTING_UNKNOWN > receipt_chunk001/state
job=$(sbatch --parsable -p gpu_5090 -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch.sbatch)
printf '%s\n' "$job" > receipt_chunk001/jobid
printf 'SUBMITTED_JOB=%s\n' "$job"
''','unique_submit',timeout=70)
    jobs=[line.split('=',1)[1].split(';')[0] for line in raw.splitlines() if line.startswith('SUBMITTED_JOB=')]
    assert len(jobs)==1 and jobs[0].isdigit(),'Unknown submission: reconcile persistent receipt'
    state.update(status='SUBMITTED',job_id=jobs[0])
    temporary=RECEIPT.with_suffix('.confirmed.json');ops.save(temporary,state);temporary.replace(RECEIPT)
    print(json.dumps(state),flush=True)


def status(timeout=60):
    state=ops.read(RECEIPT);job=str(state.get('job_id',''))
    assert job.isdigit(),'Unconfirmed submission: read remote receipt_chunk001/jobid first'
    return ops.query(f'''set -e
date -Is
timeout 15s sacct -X -j {job} -n -P -o JobID,State,ExitCode,Elapsed,Start,End,NodeList
timeout 15s squeue -j {job} -h -o '%i|%T|%M|%R'
cd {ops.REMOTE}
for name in output/migration_control_{job}.json output/migration_failure_{job}.json output/continuation.json output/progress.json; do
 if test -f "$name"; then printf '\nFILE %s\n' "$name"; cat "$name"; fi
done
if test -f stage2_migrate_{job}.err; then tail -n 20 stage2_migrate_{job}.err; fi
''','job_status',timeout=timeout)


def terminal(raw,job):
    rows=[line.split('|') for line in raw.splitlines() if line.startswith(job+'|')]
    rows=[row for row in rows if len(row)>=7]
    if rows and rows[0][1] in ('COMPLETED','FAILED','TIMEOUT','CANCELLED','OUT_OF_MEMORY','NODE_FAIL','PREEMPTED'):
        return dict(job_id=job,state=rows[0][1],exit_code=rows[0][2],raw=raw)


def collect(result):
    spec=importlib.util.spec_from_file_location('prior_preserved_collector',ops.PRIOR/'workflow.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.ops=SimpleNamespace(HERE=ops.PRIOR,ROOT=ops.ROOT,OUT=ops.OUT,REMOTE=ops.REMOTE,
                               SSH=ops.SSH,sha=ops.sha,save=ops.save)
    snapshot,report=module.collect(RECEIPT,result)
    print(json.dumps(dict(snapshot=str(snapshot),completed_groups=report['completed_groups'],
        mode_cache_entries=report['mode_cache_entries'],continuation=report['continuation'])),flush=True)


def wait():
    sys.path.insert(0,str(ops.PRIOR))
    from foreground_wait_1h import WaitBudget,WaitLimitReached,parse_utc
    state=ops.read(RECEIPT);job=str(state['job_id'])
    budget=WaitBudget(parse_utc(state['wait_deadline_utc'])-3600);failures=0
    try:
        while True:
            budget.check()
            try:
                _,raw,_=status(timeout=budget.timeout(60))
                budget.check();failures=0
            except WaitLimitReached:raise
            except Exception:
                budget.check();failures+=1
                if failures>=3:raise RuntimeError('Status UNKNOWN repeatedly: no restart or resubmit')
                budget.pause();continue
            result=terminal(raw,job)
            if result:
                collect(result);return
            budget.pause()
    except WaitLimitReached:
        ops.save(ops.OUT/('wait_limit_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json'),
            dict(state='LOCAL_WAIT_LIMIT_REACHED',job_id=job,no_cancel=True,no_restart=True,scientific_failure=False))
        print('WAIT_LIMIT_REACHED_NO_CANCEL_NO_RESTART',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['deploy','submit','status','wait','collect'])
    action=parser.parse_args().action
    if action=='collect':
        _,raw,_=status();result=terminal(raw,str(ops.read(RECEIPT)['job_id']))
        assert result,'Not confirmed terminal';collect(result)
    else:globals()[action]()
