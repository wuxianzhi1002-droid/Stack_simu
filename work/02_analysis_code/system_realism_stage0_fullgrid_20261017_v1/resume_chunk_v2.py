"""Continuation v2: independent bounded preflight queries; unchanged GPU source."""
from pathlib import Path
import argparse,datetime,hashlib,importlib.util,json,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1'
ap=argparse.ArgumentParser();ap.add_argument('--previous-receipt',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True);a=ap.parse_args()
assert a.previous_receipt.resolve().parent==OUT.resolve() and a.receipt.resolve().parent==OUT.resolve()
assert not a.receipt.exists(),'Receipt exists: reconcile before any retry'
previous=json.loads(a.previous_receipt.read_text());job=previous['job_id'];dest=previous['remote'];assert job.isdigit()
manifest=json.loads((OUT/'deployment_manifest.json').read_text())
assert all(hashlib.sha256((HERE/k.split('/',1)[1]).read_bytes()).hexdigest()==v for k,v in manifest['files'].items())
ssh=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
def query(cmd,label):
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    try:p=subprocess.run(ssh+[cmd],capture_output=True,timeout=45);out,err,rc=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as e:out,err,rc=e.stdout or b'',e.stderr or b'','UNKNOWN'
    (OUT/f'{label}_{stamp}.stdout').write_bytes(out);(OUT/f'{label}_{stamp}.stderr').write_bytes(err)
    print(label,rc,out.decode(errors='replace')[-1000:],flush=True)
    if rc!=0:raise RuntimeError('UNKNOWN/failed; do not retry ambiguous submit')
    return out.decode(errors='replace')
terminal_raw=query(f'timeout 30s sacct -j {job} -X -n -P -o JobID,State,ExitCode','v2_previous_terminal')
active_raw=query('timeout 30s squeue -u scxl838 -h -o "%i|%j|%T"','v2_active_jobs')
raw=terminal_raw+'\n'+active_raw
terminal=[line.split('|') for line in raw.splitlines() if line.startswith(job+'|')]
assert len(terminal)==1 and terminal[0][1] in ['COMPLETED','FAILED','TIMEOUT','CANCELLED','OUT_OF_MEMORY'],terminal
assert 'realism0-fullgrid' not in raw,'Existing active scientific copy; do not submit'
resources=query('timeout 30s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090','v2_resources')
state=json.loads(query(f'cd {dest} && timeout 8s cat output/continuation.json','continuation_state'))
assert state['pending'],'No remaining tasks; no continuation needed'
query(f'cd {dest} && timeout 12s sha256sum -c code_hashes.sha256','continuation_source_hashes')
spec=importlib.util.spec_from_file_location('policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py');policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
free=policy.availability(resources);eligible=[]
for part in ['gpu_5090','hp_5090','gpu_4090','hp_4090']:
    cpu=8 if part.endswith('5090') else 6
    account=' --account='+('hp5090' if part.endswith('5090') else 'hp4090') if part.startswith('hp_') else ''
    r=query(f'timeout 8s sbatch --test-only -p {part}{account} --gres=gpu:1 --cpus-per-task={cpu} --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc','continuation_access_'+part)
    if 'ACCESS_RC=0' in r:eligible.append(part)
choices=[p for p in eligible if free[p]>0] or eligible[:1];assert choices
part=choices[0];cpu=8 if part.endswith('5090') else 6
record=dict(status='SUBMITTING_UNKNOWN',remote=dest,partition=part,cpus=cpu,time_limit='01:00:00',previous_job=job,
    previous_receipt=str(a.previous_receipt),source_manifest_sha256=hashlib.sha256((OUT/'deployment_manifest.json').read_bytes()).hexdigest())
a.receipt.write_text(json.dumps(record,indent=2))
account=' --account='+('hp5090' if part.endswith('5090') else 'hp4090') if part.startswith('hp_') else ''
new=query(f'cd {dest} && sbatch --parsable -p {part}{account} --cpus-per-task={cpu} code/remote_batch.sbatch','continuation_submit').strip().split(';')[0]
assert new.isdigit(),new
record.update(status='SUBMITTED',job_id=new);a.receipt.write_text(json.dumps(record,indent=2));print(json.dumps(record))
