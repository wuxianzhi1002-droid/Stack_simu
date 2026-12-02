"""Bounded, no-delete, single-job deployment of supplemental qualification."""
from pathlib import Path
import ast,datetime,hashlib,importlib.util,json,subprocess,tarfile
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets/system_realism_stage0_instrument_20261017_v1';OUT.mkdir(parents=True,exist_ok=True)
DEST='/data/run01/scxl838/system_realism_stage0_instrument_20261017_v1'
OLD='/data/run01/scxl838/system_realism_stage01_20261017_v2'
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
def query(cmd,label,limit=40):
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    try:p=subprocess.run(SSH+[cmd],capture_output=True,timeout=limit);a,e,rc=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as ex:a,e,rc=ex.stdout or b'',ex.stderr or b'','UNKNOWN'
    (OUT/f'{label}_{stamp}.stdout').write_bytes(a);(OUT/f'{label}_{stamp}.stderr').write_bytes(e)
    print(label,rc,a.decode(errors='replace')[-700:],flush=True)
    if rc!=0:raise RuntimeError(f'{label} {rc}: reconcile; do not resubmit blindly')
    return a.decode(errors='replace')

if (OUT/'submission.json').exists():raise RuntimeError('Receipt exists; reconcile first')
raw=query('timeout 8s sacct -j 1707860 -n -X -P -o JobID,State,ExitCode; timeout 8s squeue -u scxl838 -h -o "%i|%j|%T"; timeout 8s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090','resources')
assert '1707860|COMPLETED|0:0' in raw and 'realism0-instr' not in raw
spec=importlib.util.spec_from_file_location('policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py');policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
free=policy.availability(raw)
eligible=[]
for part in ['gpu_5090','hp_5090','gpu_4090','hp_4090']:
    cpus=8 if part.endswith('5090') else 6
    account=' --account='+('hp5090' if part.endswith('5090') else 'hp4090') if part.startswith('hp_') else ''
    result=query(f'timeout 8s sbatch --test-only -p {part}{account} --gres=gpu:1 --cpus-per-task={cpus} --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc','access_'+part)
    if 'ACCESS_RC=0' in result:eligible.append(part)
choices=[p for p in eligible if free[p]>0]
if not choices:choices=eligible[:1]  # retain exactly one waiter when all permitted GPUs are busy
assert choices,'No account-eligible candidate; no job submitted'
part=choices[0];cpus=8 if part.endswith('5090') else 6
query(f'cd {OLD} && timeout 15s sha256sum -c code_hashes.sha256','old_frozen_hashes')
files={}
for p in HERE.iterdir():
    if not p.is_file():continue
    if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8'))
    files['code/'+p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
manifest=dict(files=files,frozen_source_manifest=str(ROOT/'work/04_results_and_datasets/system_realism_stage01_20261017_v2/deployment_manifest.json'),previous_job='1707860',purpose='strict instrument-grid qualification with unchanged geometry; no physical model change',partition=part,cpus=cpus,time_limit='01:00:00')
(OUT/'deployment_manifest.json').write_text(json.dumps(manifest,indent=2))
(OUT/'code_hashes.sha256').write_bytes(''.join(h+'  '+p+'\n' for p,h in files.items()).encode())
bundle=OUT/'deployment.tar';assert not bundle.exists()
with tarfile.open(bundle,'w') as tf:
    for p in files:tf.add(HERE/p.split('/',1)[1],arcname=p,recursive=False)
    for p in ['deployment_manifest.json','code_hashes.sha256']:tf.add(OUT/p,arcname=p,recursive=False)
query(f'test ! -e {DEST} && mkdir {DEST}','mkdir')
p=subprocess.run(['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8',str(bundle),'Paratera-scxl838:'+DEST+'/deployment.tar'],capture_output=True,timeout=35)
(OUT/'upload.stderr').write_bytes(p.stderr);assert p.returncode==0
digest=hashlib.sha256(bundle.read_bytes()).hexdigest()
query(f'cd {DEST} && echo "{digest}  deployment.tar" | sha256sum -c - && timeout 15s tar -xf deployment.tar && timeout 8s sha256sum -c code_hashes.sha256','deploy_hashes')
state=dict(status='SUBMITTING_UNKNOWN',remote=DEST,partition=part,cpus=cpus,previous_job='1707860',time_limit='01:00:00',archive_sha256=digest)
(OUT/'submission.json').write_text(json.dumps(state,indent=2))
account=' --account='+('hp5090' if part.endswith('5090') else 'hp4090') if part.startswith('hp_') else ''
raw=query(f'cd {DEST} && sbatch --parsable -p {part}{account} --cpus-per-task={cpus} code/remote_batch.sbatch','submit')
job=raw.strip().split(';')[0];assert job.isdigit(),raw
state.update(status='SUBMITTED',job_id=job);(OUT/'submission.json').write_text(json.dumps(state,indent=2));print(json.dumps(state))
