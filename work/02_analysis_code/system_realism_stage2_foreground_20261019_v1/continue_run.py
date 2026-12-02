"""One foreground calculation chain, NOT a timer or recurring automation.

Wait existing job -> complete immutable archive -> actual local verification ->
physical CSV -> guarded single continuation. Any unknown submission, execution
failure, failed numerical convergence or readback error stops new submissions.
Never cancels, changes a frozen file, creates a second science job or schedules
future execution after this process exits.
"""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import os
import platform
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CODE=ROOT/'work/02_analysis_code'
RESULTS=ROOT/'work/04_results_and_datasets'
SCIENCE=CODE/'system_realism_stage2_modes_run_20261019_v1'
SCIENCE_OUT=RESULTS/SCIENCE.name
OPS=CODE/'system_realism_stage2_mode_ops_20261019_v1'
OPS_OUT=RESULTS/OPS.name
TERMINALS={'COMPLETED','FAILED','CANCELLED','TIMEOUT','OUT_OF_MEMORY','NODE_FAIL','PREEMPTED'}


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def extended(path):return Path('\\\\?\\'+str(path.resolve())) if os.name=='nt' and not str(path).startswith('\\\\?\\') else path


def terminal_from_log(path,job):
    found=None
    for line in path.read_text(encoding='utf-8',errors='replace').splitlines():
        try:row=json.loads(line)
        except (ValueError,TypeError):continue
        if row.get('state') not in TERMINALS:continue
        accounting=[s.split('|') for s in row.get('accounting',[]) if s.startswith(job+'|')]
        if len(accounting)==1 and accounting[0][1]==row['state']:
            found=dict(job_id=job,state=row['state'],exit_code=accounting[0][2],accounting=accounting[0])
    return found


def validate_readback(report,job):
    assert report['all_shapes_inputs_hash_verified'] and report['no_uninvestigated_execution_failure']
    continuation=report['continuation'];assert continuation['job_id']==job
    assert not continuation['failed_sampled_convergence'],'Numerical convergence failure: retain results and investigate, no automatic continuation'
    assert continuation['completed_groups']<=continuation['total_groups']==150
    assert continuation['all_groups_completed']==(continuation['completed_groups']==150)
    return continuation['all_groups_completed']


class Flow:
    def __init__(self,directory,deadline):self.directory=directory;self.deadline=deadline;self.number=0
    def record(self,stage,**kwargs):
        data=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kwargs)
        temp=self.directory/'workflow_status.tmp';temp.write_text(json.dumps(data,indent=2),encoding='utf-8')
        temp.replace(self.directory/'workflow_status.json');print(json.dumps(data),flush=True)
    def run(self,label,arguments,timeout,allow_failure=False):
        self.number+=1;prefix=self.directory/f'{self.number:03d}_{label}'
        with prefix.with_suffix('.stdout').open('xb') as stdout,prefix.with_suffix('.stderr').open('xb') as stderr:
            try:
                result=subprocess.run([str(x) for x in arguments],cwd=ROOT,stdout=stdout,stderr=stderr,timeout=timeout)
                rc=result.returncode
            except subprocess.TimeoutExpired:
                rc=-999  # Potential submit UNKNOWN; same durable request must reconcile.
        with prefix.with_suffix('.json').open('x',encoding='utf-8') as stream:
            json.dump(dict(command=[str(x) for x in arguments],returncode=rc),stream,indent=2)
        if rc and not allow_failure:raise RuntimeError(f'{label} failed ({rc}); original logs retained; no new submission')
        return rc
    def wait(self,receipt,existing=None):
        job=read(receipt)['job_id'];log=existing
        while time.monotonic()<self.deadline:
            if log is not None:
                terminal=terminal_from_log(log,job)
                if terminal:return terminal
                text=log.read_text(encoding='utf-8',errors='replace')
                if existing is not None and 'SSH_RETURN_CODE=' not in text:
                    time.sleep(5);continue
                existing=None;log=None
            self.record('WAIT_EXISTING_JOB',job_id=job,receipt=str(receipt),no_submission=True)
            before=set(OPS_OUT.glob(f'foreground_wait_{job}_*.log'))
            self.run('wait_'+job,[sys.executable,OPS/'watch_foreground.py','--receipt',receipt],4050,allow_failure=True)
            created=set(OPS_OUT.glob(f'foreground_wait_{job}_*.log'))-before
            assert len(created)==1,'Missing/ambiguous foreground wait evidence'
            log=created.pop();terminal=terminal_from_log(log,job)
            if terminal:return terminal
            time.sleep(10)  # Read-only reconnection; never a science retry.
        raise RuntimeError('Foreground wall-time limit reached; running job not cancelled; no future scheduled work')
    def collect(self,receipt):
        job=read(receipt)['job_id']
        self.record('COLLECT_TERMINAL_OUTPUT',job_id=job)
        before=set(SCIENCE_OUT.glob(f'full_archive_{job}_*.tar'))
        for retry in range(3):
            rc=self.run('collect_'+job,[sys.executable,SCIENCE/'ops.py','collect','--receipt',receipt],180,allow_failure=True)
            if rc==0:break
            time.sleep(3)
        else:raise RuntimeError('Complete collection unavailable; no continuation or guessed results')
        created=set(SCIENCE_OUT.glob(f'full_archive_{job}_*.tar'))-before
        assert len(created)==1,'Ambiguous complete archive; investigate'
        archive=created.pop();meta=read(archive.with_suffix('.json'))
        assert meta['job_id']==job and archive.stat().st_size==meta['bytes'] and sha(archive)==meta['sha256']
        stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        snapshot=SCIENCE_OUT/('unpacked_'+stamp)
        self.run('unpack_'+job,[sys.executable,CODE/'system_realism_stage0_fullgrid_20261017_v1/unpack_longpaths.py','--archive',archive,'--target',snapshot],180)
        return snapshot
    def submit(self,chunk,receipt,snapshot):
        official=SCIENCE_OUT/f'submission_chunk_{chunk:03d}.json'
        if official.exists():
            assert read(official)['remote']=='/data/run01/scxl838/'+SCIENCE.name
            assert read(official)['previous_job']==read(receipt)['job_id']
            self.record('COORDINATE_EXISTING_RECEIPT',chunk=chunk,job_id=read(official)['job_id'])
            return official
        attempt=OPS_OUT/f'chunk{chunk:03d}_attempt001.json'
        action='reconcile' if attempt.exists() else 'run'
        base=[sys.executable,OPS/'submit_once.py',action,'--chunk',chunk,'--attempt','attempt_001',
              '--previous-receipt',receipt,'--previous-snapshot',snapshot]
        self.record('GUARDED_CONTINUATION',chunk=chunk,action=action,previous_job=read(receipt)['job_id'])
        rc=self.run('submit_chunk'+str(chunk),base,280,allow_failure=True)
        if rc and action=='run' and attempt.exists():
            base[2]='reconcile'  # Same durable request, read-only; never another run.
            self.run('reconcile_chunk'+str(chunk),base,280,allow_failure=True)
        if not official.exists():
            status=read(attempt).get('status') if attempt.exists() else 'NO_ATTEMPT'
            raise RuntimeError(f'Continuation not confirmed ({status}); no blind retry/new request')
        assert read(official)['previous_job']==read(receipt)['job_id']
        return official


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--existing-watch-log',type=Path);parser.add_argument('--max-hours',type=float,default=12)
    args=parser.parse_args();assert 0<args.max_hours<=12
    receipt=args.receipt.resolve();state=read(receipt)
    assert state['remote']=='/data/run01/scxl838/'+SCIENCE.name
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    directory=RESULTS/HERE.name/('foreground_'+stamp);directory.mkdir(parents=True)
    with (directory/'environment.json').open('x',encoding='utf-8') as stream:
        json.dump(dict(python=sys.version,platform=platform.platform(),cwd=str(ROOT),command=sys.argv,
            source_sha256=sha(Path(__file__)),initial_receipt_sha256=sha(receipt),
            foreground_only=True,no_scheduler=True,no_cancellation=True,scientific_code_modified=False),stream,indent=2)
    flow=Flow(directory,time.monotonic()+args.max_hours*3600)
    try:
        tests=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(HERE),'-p','test_continue.py','-v'],capture_output=True,timeout=30)
        (directory/'tests.stdout').write_bytes(tests.stdout);(directory/'tests.stderr').write_bytes(tests.stderr)
        assert tests.returncode==0,'Foreground guard tests failed; no remote action'
        existing=args.existing_watch_log.resolve() if args.existing_watch_log else None
        chunk=int(receipt.stem.rsplit('_',1)[1])
        while time.monotonic()<flow.deadline:
            job=read(receipt)['job_id'];terminal=flow.wait(receipt,existing);existing=None
            snapshot=flow.collect(receipt)
            if terminal['state']!='COMPLETED' or terminal['exit_code']!='0:0':
                failures=[read(p) for p in extended(snapshot/'output').glob('failure_*.json')]
                flow.record('EXECUTION_FAILURE_COLLECTED',job_id=job,terminal=terminal,failure_evidence=failures,snapshot=str(snapshot))
                raise RuntimeError('Execution failure collected; scientific result not passed; investigate before new job')
            flow.run('verify_'+job,[sys.executable,SCIENCE/'verify_modes.py','--snapshot',extended(snapshot)],300)
            report=read(snapshot/'mode_readback.json')
            flow.run('physical_results_'+job,[sys.executable,CODE/'system_realism_stage2_modes_analysis_20261019_v1/analyze.py','--snapshot',extended(snapshot)],180)
            completed=validate_readback(report,job)
            flow.record('ACTUAL_PHYSICAL_RESULTS_VERIFIED',job_id=job,snapshot=str(snapshot),
                        completed_groups=report['continuation']['completed_groups'],total_groups=150,
                        scientific_scope='two geometries, five designs, three physical wavelengths, registered GH quadrature; not fullband/OAP/experimental accuracy')
            if completed:
                flow.record('FINITE_MODE_DESIGN_CALCULATION_FINISHED',snapshot=str(snapshot),fullband_qualified=False,production_release=False);return
            if time.monotonic()>=flow.deadline:break
            chunk+=1;receipt=flow.submit(chunk,receipt,snapshot)
        raise RuntimeError('Foreground time budget ended; latest completed outputs retained; no scheduled future submissions')
    except Exception as error:
        with (directory/'foreground_failure.json').open('x',encoding='utf-8') as stream:
            json.dump(dict(type=type(error).__name__,reason=str(error),receipt=str(receipt),no_new_submission_after_error=True),stream,indent=2)
        flow.record('STOPPED_WITH_EXPLICIT_REASON',reason=str(error),receipt=str(receipt));raise


if __name__=='__main__':main()
