"""Single node-local scientific copy; persistent compressed artifacts and receipt."""
from pathlib import Path
import argparse
import datetime as dt
import json
import subprocess
import ops
import continue_run
import run_node_v3

RECEIPT=ops.OUT/'submission_node_v6_001.json'


def deploy():
    assert not RECEIPT.exists() and not run_node_v3.RECEIPT.exists()
    # Retire only the obsolete local file-copy waiter, never a GPU process.
    command=['powershell','-NoProfile','-Command',
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -like '*system_realism_stage2_scxm685_migration_20261020_v1/finish_deployment_fast_v5.py*' } | Select-Object ProcessId,CommandLine | ConvertTo-Json -Compress"]
    result=subprocess.run(command,capture_output=True,timeout=20,check=True)
    old=json.loads(result.stdout.decode('utf-8-sig')) if result.stdout.strip() else None
    assert not isinstance(old,list)
    ops.save(ops.OUT/'node_v6_deployment_authority.json',dict(obsolete_local_copier=old,
        no_gpu_cancellation=True,source_sha256=ops.sha(Path(__file__))))
    if old:
        subprocess.run(['powershell','-NoProfile','-Command','Stop-Process -Id '+str(int(old['ProcessId']))],check=True,timeout=15)
    ops.query(f'''set -e
test "$(id -un)" = scxm685
test ! -e {ops.REMOTE}/receipt_node_v6_001
if test -d /proc/3580115; then
 test "$(ps -p 3580115 -o user= | xargs)" = scxm685
 command=$(tr '\\0' ' ' < /proc/3580115/cmdline)
 case "$command" in *"code/repair_archive_v5.py --root {ops.REMOTE}"*) kill -TERM 3580115;; *) exit 23;; esac
fi
test -f {ops.REMOTE}/ENVIRONMENT_READY
cd {ops.REMOTE}
sha256sum -c environment_node_v3.sha256
sha256sum bundle.tar.gz deployment_expected_v5.json
''','node_v6_single_archive_precheck',timeout=120)
    env_records=sorted(ops.OUT.glob('build_packed_node_environment_*.stdout'))
    env_hash=next(line.split()[0] for line in env_records[-1].read_text().splitlines()
                  if line.endswith('  environment_node_v3.tar.gz') and len(line.split())==2)
    files={'environment_node_v3.tar.gz':env_hash,
           'bundle.tar.gz':ops.read(ops.OUT/'bundle_manifest.json')['bundle_sha256'],
           'deployment_expected_v5.json':ops.sha(ops.OUT/'deployment_expected_v5.json')}
    for name in ['node_prepare_v6.py','remote_batch_node_v6.sbatch']:
        ops.upload_file(ops.HERE/name,ops.REMOTE+'/code/'+name,'node_v6_'+name.split('.')[0]+'_upload')
        files['code/'+name]=ops.sha(ops.HERE/name)
    hashes=ops.OUT/'node_v6_runtime.sha256'
    hashes.write_bytes(''.join(digest+'  '+name+'\n' for name,digest in files.items()).encode())
    ops.upload_file(hashes,ops.REMOTE+'/node_v6_runtime.sha256','node_v6_hash_upload')
    ops.query(f'cd {ops.REMOTE}\nsha256sum -c node_v6_runtime.sha256\nbash -n code/remote_batch_node_v6.sbatch\n','node_v6_runtime_verify',timeout=120)
    ops.save(ops.OUT/'node_v6_runtime_manifest.json',dict(files=files,source_sha256=ops.sha(Path(__file__)),
        seed_groups=106,seed_cache=3530,no_scientific_math_change=True,source_relocation_AST_gate=True))


def submit():
    assert not RECEIPT.exists() and not run_node_v3.RECEIPT.exists()
    assert not (ops.OUT/'submission_chunk_001.json').exists()
    continue_run.previous_guard()
    ops.query(f'''set -e
test "$(id -un)" = scxm685
timeout 15s scontrol ping
active=$(timeout 15s squeue -u scxm685 -h -o '%i|%j|%T')
printf '%s\n' "$active"
if printf '%s' "$active" | grep -Fqi 'realism-stage2'; then exit 21; fi
timeout 15s sinfo -p gpu_5090
cd {ops.REMOTE}
sha256sum -c node_v6_runtime.sha256
timeout 20s sbatch --test-only -p gpu_5090 -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch_node_v6.sbatch
''','node_v6_submission_precheck',timeout=180)
    now=dt.datetime.now(dt.timezone.utc)
    state=dict(status='SUBMITTING_UNKNOWN',remote=ops.REMOTE,account='scxm685',partition='gpu_5090',
        gpus=1,cpus=8,time_limit='01:00:00',maximum_wait_seconds=3600,
        submitted_at_utc=now.isoformat(),wait_deadline_utc=(now+dt.timedelta(seconds=3600)).isoformat(),
        runtime_manifest_sha256=ops.sha(ops.OUT/'node_v6_runtime_manifest.json'),seed_groups=106,seed_cache=3530)
    ops.save(RECEIPT,state)
    _,raw,_=ops.query(f'''set -e
cd {ops.REMOTE}
exec 9>submission.lock
flock -n 9
active=$(timeout 15s squeue -u scxm685 -h -o '%i|%j|%T')
if printf '%s' "$active" | grep -Fqi 'realism-stage2'; then exit 21; fi
mkdir receipt_node_v6_001
echo SUBMITTING_UNKNOWN > receipt_node_v6_001/state
job=$(sbatch --parsable -p gpu_5090 -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch_node_v6.sbatch)
printf '%s\n' "$job" > receipt_node_v6_001/jobid
printf 'SUBMITTED_JOB=%s\n' "$job"
''','unique_node_v6_submit',timeout=70)
    jobs=[line.split('=',1)[1].split(';')[0] for line in raw.splitlines() if line.startswith('SUBMITTED_JOB=')]
    assert len(jobs)==1 and jobs[0].isdigit(),'Unknown response: reconcile, never repeat submit'
    state.update(status='SUBMITTED',job_id=jobs[0]);temp=RECEIPT.with_suffix('.confirmed.json')
    ops.save(temp,state);temp.replace(RECEIPT);print(json.dumps(state),flush=True)


def status(timeout=60):
    job=str(ops.read(RECEIPT)['job_id']);assert job.isdigit()
    return ops.query(f'''set -e
date -Is
timeout 15s sacct -X -j {job} -n -P -o JobID,State,ExitCode,Elapsed,Start,End,NodeList
timeout 15s squeue -j {job} -h -o '%i|%T|%M|%R'
cd {ops.REMOTE}
if test -f stage2_migrate_{job}.out; then tail -n 10 stage2_migrate_{job}.out; fi
if test -f stage2_migrate_{job}.err; then tail -n 20 stage2_migrate_{job}.err; fi
if test -f archive_status_{job}.txt; then cat archive_status_{job}.txt; fi
''','node_v6_status',timeout=timeout)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['deploy','submit','status'])
    globals()[parser.parse_args().action]()
