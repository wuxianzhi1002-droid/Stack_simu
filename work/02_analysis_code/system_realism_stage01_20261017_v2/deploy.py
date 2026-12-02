"""New immutable version after v1 import failure; explicit hashes and one receipt."""
from pathlib import Path
import ast,datetime,hashlib,importlib.util,json,subprocess,tarfile
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets/system_realism_stage01_20261017_v2';OUT.mkdir(parents=True,exist_ok=True)
SNAPSHOT=ROOT/'work/04_results_and_datasets/system_realism_stage01_20261017_v1/frozen_snapshot'
DEST='/data/run01/scxl838/system_realism_stage01_20261017_v2'
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
def query(command,label,limit=35):
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    try:p=subprocess.run(SSH+[command],capture_output=True,timeout=limit);stdout,stderr,rc=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as e:stdout,stderr,rc=e.stdout or b'',e.stderr or b'','UNKNOWN'
    (OUT/f'{label}_{stamp}.stdout').write_bytes(stdout);(OUT/f'{label}_{stamp}.stderr').write_bytes(stderr)
    if rc!=0:raise RuntimeError(f'{label}:{rc}; no automatic retry')
    print(stdout.decode(errors='replace')[-2500:],flush=True);return stdout.decode()
def upload(path):
    p=subprocess.run(['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8',str(path),'Paratera-scxl838:'+DEST+'/'+path.name],capture_output=True,timeout=40)
    (OUT/(path.name+'.upload.stderr')).write_bytes(p.stderr);assert p.returncode==0
receipt=OUT/'submission.json'
if receipt.exists():raise RuntimeError('Existing receipt: reconcile before retry')
old=query('sacct -j 1707779 -n -X -o JobID,State,ExitCode -P; squeue -u scxl838 -h -o "%i|%j|%T|%R"; sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090','resources')
assert '1707779|FAILED|1:0' in old
assert 'realism01-v2' not in old
spec=importlib.util.spec_from_file_location('policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py');policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
free=policy.availability(old);eligible=[p for p in ('gpu_5090','gpu_4090') if free.get(p,0)>0];assert eligible,'No available public candidate'
part=eligible[0];cpu=8 if part.endswith('5090') else 6
manifest={}
for prefix,base in [('code',HERE),('frozen_snapshot',SNAPSHOT)]:
    for p in base.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            manifest[prefix+'/'+p.relative_to(base).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
(OUT/'deployment_manifest.json').write_text(json.dumps(dict(files=manifest,previous_failed_job='1707779',repair='worker module path only; no physics changes',partition=part,cpus=cpu,time='01:00:00'),indent=2),encoding='utf-8')
(OUT/'code_hashes.sha256').write_bytes(''.join(h+'  '+name+'\n' for name,h in manifest.items()).encode('ascii'))
bundle=OUT/'deployment.tar';assert not bundle.exists()
with tarfile.open(bundle,'w') as data:
    for name in manifest:
        pre,rel=name.split('/',1);base=HERE if pre=='code' else SNAPSHOT;data.add(base/rel,arcname=name,recursive=False)
    for name in ('deployment_manifest.json','code_hashes.sha256'):data.add(OUT/name,arcname=name)
query(f'test ! -e {DEST} && mkdir {DEST}','mkdir');upload(bundle)
digest=hashlib.sha256(bundle.read_bytes()).hexdigest()
query(f'cd {DEST} && echo "{digest}  deployment.tar" | sha256sum -c - && timeout 10s tar -xf deployment.tar','extract')
query(f'cd {DEST} && timeout 10s sha256sum -c code_hashes.sha256','hashes')
state=dict(status='SUBMITTING_UNKNOWN',remote=DEST,partition=part,cpus=cpu,archive_sha256=digest,previous_failed_job='1707779')
receipt.write_text(json.dumps(state,indent=2))
raw=query(f'cd {DEST} && sbatch --parsable -p {part} --cpus-per-task={cpu} code/remote_batch.sbatch','submit')
job=raw.strip().split(';')[0];assert job.isdigit(),raw
state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2));print(json.dumps(state),flush=True)
