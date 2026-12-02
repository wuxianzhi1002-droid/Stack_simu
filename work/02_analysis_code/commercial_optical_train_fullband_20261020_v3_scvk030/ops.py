"""Versioned new-account operations; bounded SSH, exact hashes, unique receipts."""
import argparse,datetime,json,shlex,subprocess,tarfile
from pathlib import Path
from build import HERE,ROOT,OUT,REMOTE,SSH,sha,save

def query(command,label,limit=35):
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ');stem=OUT/(label+'_'+stamp)
    try:r=subprocess.run(SSH+['Paratera-scvk030',command],capture_output=True,timeout=limit);rc,so,se=r.returncode,r.stdout,r.stderr
    except subprocess.TimeoutExpired as e:rc,so,se='UNKNOWN',e.stdout or b'',e.stderr or b''
    stem.with_suffix('.stdout').write_bytes(so);stem.with_suffix('.stderr').write_bytes(se)
    save(stem.with_suffix('.json'),{'command':command,'time_utc':stamp,'returncode':rc})
    print(so.decode(errors='replace'),flush=True)
    if rc!=0:raise RuntimeError(f'{label}: failed/UNKNOWN; raw evidence saved, no blind resubmit')
    return so.decode(errors='replace')

def deploy():
    probe=query(f'test "$(whoami)" = scvk030 && if test -e {REMOTE}; then echo EXISTS; else echo ABSENT; fi','target_probe')
    if probe.strip()!='ABSENT':raise RuntimeError('Remote version exists, reconcile instead of overwrite')
    query(f'mkdir {REMOTE}','target_mkdir')
    bundle=OUT/'deployment.tar.gz'
    args=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8',str(bundle),'Paratera-scvk030:'+REMOTE+'/deployment.tar.gz']
    r=subprocess.run(args,capture_output=True,timeout=90)
    (OUT/'upload.stdout').write_bytes(r.stdout);(OUT/'upload.stderr').write_bytes(r.stderr)
    if r.returncode:raise RuntimeError('Upload failed; do not submit')
    query(f'cd {REMOTE} && echo "{sha(bundle)}  deployment.tar.gz" | sha256sum -c - && tar -xzf deployment.tar.gz && sha256sum -c code.sha256 && sha256sum -c smoke_data.sha256','deployment_hashes',60)

def install():
    # Logs are streamed and retained; no physical model or benchmark is run.
    with (OUT/'environment_install.stdout').open('xb') as so,(OUT/'environment_install.stderr').open('xb') as se:
        r=subprocess.run(SSH+['Paratera-scvk030',f'bash {REMOTE}/code/install_env.sh {REMOTE}'],stdout=so,stderr=se,timeout=1200)
    save(OUT/'environment_install.json',{'returncode':r.returncode,'remote':REMOTE,'numerical_work_executed':False})
    if r.returncode:raise RuntimeError('Environment install failed; preserve and use a new version for repair')
    query(f'cd {REMOTE} && cat environment.txt && sha256sum -c environment.sha256','installed_environment')

def submit_smoke():
    receipt=OUT/'smoke_submission.json'
    if receipt.exists():raise RuntimeError('Receipt exists; reconcile, no duplicate')
    active=query('source /etc/profile; timeout 10s squeue -u scvk030 -h -o "%i|%j|%T"','active_pre_submit')
    if active.strip():raise RuntimeError('Another live account job; no second science allocation')
    query(f'cd {REMOTE} && test -f ENVIRONMENT_READY && sha256sum -c code.sha256 && sha256sum -c smoke_data.sha256 && sha256sum -c environment.sha256','final_hashes',60)
    query(f'source /etc/profile; cd {REMOTE} && timeout 15s sbatch --test-only code/remote_batch.sbatch','access_test')
    state={'status':'SUBMITTING_UNKNOWN','remote':REMOTE,'partition':'gpu','account':'n50r5','time_limit':'01:00:00','cpus':8,'gpus':1,'mode':'smoke'}
    save(receipt,state)
    raw=query(f'source /etc/profile; cd {REMOTE} && set -o pipefail; sbatch --parsable code/remote_batch.sbatch | tee smoke_submit_receipt.txt','submit_smoke')
    job=raw.strip().split(';')[0]
    if not job.isdigit():raise RuntimeError('Unknown receipt; reconcile before any retry')
    state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2),encoding='utf-8');print(json.dumps(state),flush=True)

def status():
    state=json.loads((OUT/'smoke_submission.json').read_text());job=state['job_id']
    query(f'source /etc/profile; timeout 12s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed; cd {REMOTE}; if test -f commercial_{job}.out; then tail -c 4000 commercial_{job}.out commercial_{job}.err; fi','smoke_status')

def collect():
    state=json.loads((OUT/'smoke_submission.json').read_text());job=state['job_id']
    terminal=query(f'source /etc/profile; timeout 10s sacct -X -j {job} -n -P -o JobID,State,ExitCode','collect_terminal')
    if f'{job}|COMPLETED|0:0' not in terminal:raise RuntimeError('Not completed; do not label scientific success')
    r=subprocess.run(SSH+['Paratera-scvk030',f'cd {REMOTE} && tar -czf - output/job_{job} commercial_{job}.out commercial_{job}.err environment.txt'],capture_output=True,timeout=60)
    archive=OUT/f'smoke_job_{job}.tar.gz';archive.write_bytes(r.stdout);(OUT/f'smoke_job_{job}.stderr').write_bytes(r.stderr)
    if r.returncode:raise RuntimeError('Collection failed')
    folder=OUT/f'smoke_job_{job}';folder.mkdir(exist_ok=False)
    with tarfile.open(archive) as tar:
        for m in tar.getmembers():
            if m.name.startswith('/') or '..' in Path(m.name).parts or m.issym() or m.islnk():raise ValueError('Unsafe archive')
        tar.extractall(folder,filter='data')
    print(folder,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('deploy','install','submit','status','collect'));a=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    {'deploy':deploy,'install':install,'submit':submit_smoke,'status':status,'collect':collect}[a.action]()
