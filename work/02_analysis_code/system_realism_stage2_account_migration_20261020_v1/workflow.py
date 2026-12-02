"""Foreground migration continuation: exact receipts, full readback, no scheduler.

Only continues the original 150 groups. Stops on unknown submission, repeated
transport failure, execution failure, no progress, or a scientific gate failure.
New runtime code is never uploaded or hot-edited by this local workflow.
"""
from pathlib import Path
import argparse
import datetime
import importlib.util
import json
import os
import shlex
import subprocess
import sys
import time
import ops


def read(path):return json.loads(path.read_text(encoding='utf-8'))


def setup():
    _,raw,_=ops.query(f'''set -u
date -Is
hostname
for name in PACKAGE_READY ENVIRONMENT_STARTED ENVIRONMENT_READY environment.freeze.txt; do
 if test -f {ops.REMOTE}/"$name"; then printf 'PRESENT %s\n' "$name"; fi
done
for name in numpy scipy cupy cufinufft finufft; do
 if test -d {ops.REMOTE}/environment/lib/python3.11/site-packages/"$name"; then printf 'INSTALLED_DIRECTORY %s\n' "$name"; fi
done
''','setup_check',timeout=35)
    return 'PRESENT ENVIRONMENT_READY' in raw and 'PRESENT PACKAGE_READY' in raw


def old_guard():
    body='set -e\ntimeout 15s squeue -h -u scxl838 -o "%i|%j|%T"\nprintf OLD_TERMINAL\\n\ntimeout 15s sacct -X -j 1716673 -n -P -o JobID,State,ExitCode\n'
    command=ops.SSH[:-1]+['Paratera-scxl838','bash -s']
    prefix=ops.OUT/('old_guard_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    prefix.with_suffix('.sh').write_text(body,encoding='utf-8')
    result=subprocess.run(command,input=body.encode(),capture_output=True,timeout=45)
    prefix.with_suffix('.stdout').write_bytes(result.stdout);prefix.with_suffix('.stderr').write_bytes(result.stderr)
    ops.save(prefix.with_suffix('.json'),dict(command=command,returncode=result.returncode,source_sha256=ops.sha(Path(__file__))))
    assert result.returncode==0, 'Old job state UNKNOWN; do not duplicate'
    text=result.stdout.decode(errors='replace')
    assert '1716673|COMPLETED|0:0' in text and 'realism' not in text.lower(), 'Old scientific job unresolved'


def submit(chunk, previous=None):
    receipt=ops.OUT/f'submission_chunk_{chunk:03d}.json'
    assert not receipt.exists(), 'Existing receipt: status/reconcile instead of resubmission'
    if previous is None:old_guard()
    else:
        report=read(previous/'migration_readback.json')
        assert report['passed'] and not report['continuation']['failed_sampled_convergence']
        assert not report['continuation']['all_groups_completed']
        oldjob=report['job_id']
        _,text,_=ops.query(f'timeout 15s sacct -X -j {oldjob} -n -P -o JobID,State,ExitCode\n','previous_terminal')
        assert f'{oldjob}|COMPLETED|0:0' in text
    script=f'''set -euo pipefail
test "$(id -un)" = scvk030
date -Is
hostname
timeout 15s scontrol ping
active=$(timeout 15s squeue -u scvk030 -h -o '%i|%j|%T')
printf '%s\n' "$active"
test -z "$active"
timeout 15s /usr/local/bin/slurm/sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090 -h -o '%P|%a|%t|%G'
for part in gpu_5090 hp_5090 gpu_4090 hp_4090; do
 cpu=6; case "$part" in *5090) cpu=8;; esac
 set +e
 timeout 10s sbatch --test-only -p "$part" -c "$cpu" --gres=gpu:1 --time=01:00:00 --wrap=/bin/hostname
 rc=$?
 set -e
 printf 'OLD_CANDIDATE %s RETURN %s\n' "$part" "$rc"
done
timeout 15s /usr/local/bin/slurm/sinfo -N -p gpu -h -o '%N|%t|%G|%C'
cd {ops.REMOTE}
test -f ENVIRONMENT_READY
test -f PACKAGE_READY
sha256sum -c package_hashes.sha256
timeout 20s sbatch --test-only -p gpu -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch.sbatch
'''
    ops.query(script,'chunk_precheck',timeout=240)
    state=dict(status='SUBMITTING_UNKNOWN',chunk=chunk,remote=ops.REMOTE,partition='gpu',gpus=1,cpus=8,
               time_limit='01:00:00',workflow_sha256=ops.sha(Path(__file__)),
               frozen_bundle_manifest_sha256=ops.sha(ops.OUT/'bundle_manifest.json'),
               previous_local_snapshot=None if previous is None else str(previous))
    ops.save(receipt,state)
    name=f'chunk_{chunk:03d}'
    script=f'''set -euo pipefail
cd {ops.REMOTE}
exec 9>submission.lock
flock -n 9
active=$(timeout 15s squeue -u scvk030 -h -o '%i|%j|%T')
test -z "$active"
mkdir -p receipts
mkdir receipts/{name}
printf '%s\n' SUBMITTING_UNKNOWN > receipts/{name}/state
job=$(sbatch --parsable -p gpu -c 8 --gres=gpu:1 --time=01:00:00 code/remote_batch.sbatch)
printf '%s\n' "$job" > receipts/{name}/jobid
printf 'SUBMITTED_JOB=%s\n' "$job"
'''
    _,raw,_=ops.query(script,'chunk_unique_submit',timeout=70)
    values=[line.split('=',1)[1].split(';')[0] for line in raw.splitlines() if line.startswith('SUBMITTED_JOB=')]
    assert len(values)==1 and values[0].isdigit(), 'UNKNOWN submit response: stop; read persistent receipt'
    state.update(status='SUBMITTED',job_id=values[0])
    temp=receipt.with_suffix('.confirmed.json');ops.save(temp,state);temp.replace(receipt)
    print('CONFIRMED_SUBMISSION '+json.dumps(state),flush=True)
    return receipt


def wait(receipt):
    state=read(receipt);job=state['job_id'];failures=0
    while True:
        try:
            _,text,_=ops.query(f'''set -e
timeout 15s sacct -X -j {job} -n -P -o JobID,State,ExitCode,Elapsed,NodeList
timeout 15s squeue -j {job} -h -o '%i|%T|%M|%R'
if test -f {ops.REMOTE}/output/migration_control_{job}.json; then printf 'MIGRATION_GATE_SAVED\n'; fi
if test -f {ops.REMOTE}/output/progress.json; then cat {ops.REMOTE}/output/progress.json; fi
''','foreground_status',timeout=45)
            failures=0
        except Exception:
            failures+=1
            if failures>=3:raise RuntimeError('Three status transport failures; UNKNOWN, no resubmission')
            time.sleep(30);continue
        rows=[line.split('|') for line in text.splitlines() if line.startswith(job+'|')]
        accounting=[row for row in rows if len(row)>=5 and row[2].count(':')==1]
        if accounting:
            row=accounting[0];status=row[1].split()[0].rstrip('+')
            if status in ('COMPLETED','FAILED','TIMEOUT','CANCELLED','OUT_OF_MEMORY','NODE_FAIL','PREEMPTED'):
                return dict(job_id=job,state=status,exit_code=row[2],raw=text)
        time.sleep(30)


def collect(receipt,terminal):
    job=read(receipt)['job_id'];stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    prefix=ops.OUT/('collection_'+job+'_'+stamp);prefix.mkdir()
    archive=prefix/'full.tar.gz'
    script=f'''set -euo pipefail
cd {ops.REMOTE}
active=$(timeout 15s squeue -u scvk030 -h -o '%j|%T')
if printf '%s' "$active" | grep -qi realism-stage2-scvk030; then exit 21; fi
timeout 900s tar -czf - output stage2_migrate_{job}.out stage2_migrate_{job}.err migration_plan.json package_hashes.sha256 code/driver.py code/remote_batch.sbatch
'''
    (prefix/'remote_archive.sh').write_text(script,encoding='utf-8')
    command=ops.SSH+['bash -s']
    with archive.open('xb') as output,(prefix/'archive.stderr').open('xb') as error:
        process=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=output,stderr=error)
        process.stdin.write(script.encode());process.stdin.close()
        try:rc=process.wait(timeout=1000)
        except subprocess.TimeoutExpired:
            process.kill();process.wait();rc='UNKNOWN_TIMEOUT'
    ops.save(prefix/'collection.json',dict(command=command,returncode=rc,terminal=terminal,
              archive_sha256=ops.sha(archive),archive_bytes=archive.stat().st_size,workflow_sha256=ops.sha(Path(__file__))))
    assert rc==0, 'Incomplete archive retained; do not qualify or resubmit'
    snapshot=prefix/'unpacked'
    unpacker=ops.ROOT/'work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/unpack_longpaths.py'
    run=subprocess.run([sys.executable,str(unpacker),'--archive',str(archive),'--target',str(snapshot)],capture_output=True,timeout=120)
    (prefix/'unpack.stdout').write_bytes(run.stdout);(prefix/'unpack.stderr').write_bytes(run.stderr)
    assert run.returncode==0,'Safe unpack failed; preserve archive'
    local=Path('\\\\?\\'+str(snapshot.resolve())) if os.name=='nt' else snapshot
    if terminal['state']!='COMPLETED' or terminal['exit_code']!='0:0':
        raise RuntimeError('Execution failed; all results retained at '+str(snapshot))
    run=subprocess.run([sys.executable,str(ops.HERE/'verify_migration.py'),'--snapshot',str(local),'--job',job],capture_output=True,timeout=240)
    (prefix/'verify.stdout').write_bytes(run.stdout);(prefix/'verify.stderr').write_bytes(run.stderr)
    assert run.returncode==0,'Actual local verification failed; inspect '+str(prefix)
    report=read(local/'migration_readback.json')
    groups=[read(path) for path in (local/'output/groups').glob('*.json')]
    source=ops.ROOT/'work/02_analysis_code/system_realism_stage2_modes_analysis_20261019_v2/collect_and_analyze.py'
    spec=importlib.util.spec_from_file_location('original_physical_analysis',source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.analyze(local,groups,read(local/'mode_readback.json'))
    ops.save(prefix/'validated_summary.json',dict(snapshot=str(snapshot),groups=report['completed_groups'],
             cache=report['mode_cache_entries'],continuation=report['continuation'],analysis_sha256=ops.sha(source)))
    return local,report


def run(start_chunk,initial_receipt):
    logfile=ops.OUT/('foreground_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
    try:
        assert setup(),'Environment/package not ready'
        receipt=initial_receipt;previous=None;history=[]
        for chunk in range(start_chunk,21):
            if receipt is None:receipt=submit(chunk,previous)
            terminal=wait(receipt);previous,report=collect(receipt,terminal)
            history.append(dict(chunk=chunk,job_id=report['job_id'],groups=report['completed_groups'],cache=report['mode_cache_entries']))
            print('ACTUAL_LOCAL_READBACK '+json.dumps(history[-1]),flush=True)
            assert not report['continuation']['failed_sampled_convergence'], 'Scientific quadrature convergence failure; threshold unchanged'
            if report['continuation']['all_groups_completed']:
                ops.save(logfile,dict(state='REQUESTED_150_GROUPS_COMPLETED',history=history,snapshot=str(previous),fullband_qualified=False));return
            assert report['continuation']['new_modes_this_job']>0, 'No numerical progress; investigate'
            receipt=None
        raise RuntimeError('Safety limit reached before all groups; inspect actual progress')
    except Exception as error:
        ops.save(logfile,dict(state='STOPPED_REQUIRES_INVESTIGATION',type=type(error).__name__,message=str(error)))
        raise


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['setup','submit','run']);ap.add_argument('--chunk',type=int,default=1)
    ap.add_argument('--receipt',type=Path);args=ap.parse_args()
    if args.action=='setup':print('SETUP_READY='+str(setup()),flush=True)
    elif args.action=='submit':submit(args.chunk)
    else:run(args.chunk,args.receipt)
