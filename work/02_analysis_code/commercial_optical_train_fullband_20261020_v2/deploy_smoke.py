"""Frozen explicit allowlist, bounded account checks and durable single receipt."""
import argparse,ast,hashlib,importlib.util,json,re,subprocess,tarfile
from pathlib import Path
from remote_status import HERE,ROOT,OUT,SSH,query
DEST='/data/run01/scxl838/commercial_optical_train_fullband_20261020_v2_smoke_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2)
def sources():
    files={'code/'+p:HERE/p for p in ('gpu_smoke.py','gpu_runtime.py','model.py','config.json','remote_batch_smoke.sbatch','deploy_smoke.py')}
    a=ROOT/'work/02_analysis_code'
    files.update({'code/receiver_port.py':a/'system_realism_stage2_ports_20261019_v1/receiver_port.py',
                  'code/power_contract.py':a/'system_realism_stage2_ports_20261019_v1/power_contract.py',
                  'code/device_probe.py':a/'system_realism_stage2_gpu_pilot_20261019_v2/device_probe.py'})
    base=OUT/'packed_smoke_01'
    for name in ('field_400.000000.npz','field_400.000000.json'):files['data/'+name]=base/name
    for name in ('instrument.npz','instrument.json'):files['data/'+name]=OUT/'instrument_01'/name
    files['data/CPU_reference.npz']=OUT/'cpu_smoke_01/reference.npz';files['data/CPU_reference.json']=OUT/'cpu_smoke_01/reference.json'
    return files
def prepare():
    OUT.mkdir(parents=True,exist_ok=True);mapping=sources()
    for path in mapping.values():
        if not path.is_file():raise FileNotFoundError(path)
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8'))
    hashes={name:sha(path) for name,path in mapping.items()};manifest={'remote':DEST,'files':hashes,'origins':{n:str(p) for n,p in mapping.items()}}
    save(OUT/'smoke_deployment.json',manifest)
    sums=OUT/'smoke_files.sha256';sums.write_text(''.join(h+'  '+n+'\n' for n,h in hashes.items()),encoding='utf-8',newline='\n')
    bundle=OUT/'smoke_deployment.tar'
    with tarfile.open(bundle,'x') as tar:
        for name,path in mapping.items():tar.add(path,arcname=name,recursive=False)
        tar.add(sums,arcname='files.sha256',recursive=False)
    exists=query(f'if test -e {DEST}; then echo EXISTS; else echo ABSENT; fi','smoke_remote_probe').strip()
    if exists!='ABSENT':raise RuntimeError('Remote version already exists; reconcile, do not overwrite')
    query(f'mkdir {DEST}','smoke_mkdir')
    r=subprocess.run(['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8',str(bundle),'Paratera-scxl838:'+DEST+'/deployment.tar'],capture_output=True,timeout=60)
    (OUT/'smoke_upload.stdout').write_bytes(r.stdout);(OUT/'smoke_upload.stderr').write_bytes(r.stderr)
    if r.returncode:raise RuntimeError('Upload failed; no submission')
    query(f'cd {DEST} && echo "{sha(bundle)}  deployment.tar" | sha256sum -c - && tar -xf deployment.tar && sha256sum -c files.sha256','smoke_hashes')
def submit():
    receipt=OUT/'smoke_submission.json'
    if receipt.exists():raise FileExistsError('Existing submit receipt; never blindly resubmit')
    active=query('source /etc/profile; timeout 12s squeue -u scxl838 -h -o "%i|%j|%T"','smoke_active')
    if any(line.strip() for line in active.splitlines()):raise RuntimeError('Other active job; do not start a second science allocation')
    prior=query('source /etc/profile; timeout 12s sacct -j 1716673 -X -n -P -o JobID,State,ExitCode','smoke_prior')
    if '1716673|COMPLETED|0:0' not in prior:raise RuntimeError('Previous science job not confirmed terminal')
    raw=query('source /etc/profile; timeout 12s scontrol show partition','smoke_resources')
    spec=importlib.util.spec_from_file_location('four_policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py')
    policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy);counts=policy.availability(raw)
    eligible=[];tests={}
    for part in policy.PARTITIONS:
        cpu=policy.PARTITION_CPUS[part];account=' --account='+policy.PARTITION_ACCOUNTS[part] if part in policy.PARTITION_ACCOUNTS else ''
        check=query(f'source /etc/profile; timeout 12s sbatch --test-only --partition={part}{account} --gres=gpu:1 --cpus-per-task={cpu} --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc','smoke_access_'+part)
        tests[part]=check
        if 'ACCESS_RC=0' in check:eligible.append(part)
    choices=[p for p in eligible if counts[p]>0] or eligible[:1]
    if not choices:raise RuntimeError('No eligible partition')
    part=choices[0];account=' --account='+policy.PARTITION_ACCOUNTS[part] if part in policy.PARTITION_ACCOUNTS else ''
    query(f'cd {DEST} && sha256sum -c files.sha256','smoke_final_hashes')
    state={'remote':DEST,'status':'SUBMITTING_UNKNOWN','partition':part,'counts':counts,'test_results':tests,'time_limit':'01:00:00','cpus':policy.PARTITION_CPUS[part]}
    save(receipt,state)
    raw=query(f'source /etc/profile; cd {DEST} && sbatch --parsable --partition={part}{account} --cpus-per-task={state["cpus"]} code/remote_batch_smoke.sbatch','smoke_submit')
    job=raw.strip().split(';')[0]
    if not job.isdigit():raise RuntimeError('Unknown receipt; reconcile before retry')
    state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2),encoding='utf-8');print(json.dumps(state),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('prepare','submit','status','collect'));a=p.parse_args()
    if a.action=='prepare':prepare()
    elif a.action=='submit':submit()
    else:
        receipt=json.loads((OUT/'smoke_submission.json').read_text());job=receipt['job_id']
        if a.action=='status':
            query(f'source /etc/profile; timeout 12s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed; cd {DEST}; tail -c 5000 smoke_{job}.out smoke_{job}.err','smoke_status')
        else:
            r=subprocess.run(SSH+[f'cd {DEST} && tar -cf - output smoke_{job}.out smoke_{job}.err'],capture_output=True,timeout=45)
            archive=OUT/f'smoke_job_{job}.tar';archive.write_bytes(r.stdout);(OUT/f'smoke_job_{job}.stderr').write_bytes(r.stderr)
            if r.returncode:raise RuntimeError('Collection failed')
            folder=OUT/f'smoke_job_{job}';folder.mkdir()
            with tarfile.open(archive) as tar:
                for member in tar.getmembers():
                    if member.name.startswith('/') or '..' in Path(member.name).parts or member.issym() or member.islnk():raise ValueError('Unsafe archive')
                tar.extractall(folder,filter='data')
            print(folder)
