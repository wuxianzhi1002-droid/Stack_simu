"""Freeze locally, upload explicit bundle once, submit once; ambiguous reply forbids retry."""
from pathlib import Path
import ast,datetime,hashlib,json,subprocess,tarfile
from remote_ops import HERE,OUT,SSH,ssh
DEST='/data/run01/scxl838/system_realism_stage01_20261017_v1'
receipt=OUT/'submission.json'
if receipt.exists():raise RuntimeError('Submission receipt exists: reconcile before any new attempt')
pre=ssh('date -Is; squeue -u scxl838 -h -o "%i|%j|%T|%R"; sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090','submit_resources').decode()
print(pre,flush=True)
# Use the shared, inspected four-partition availability parser. HP rejection
# evidence is persisted by remote_ops preflight; no real HP access probes.
import importlib.util
policy_path=Path('C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py')
spec=importlib.util.spec_from_file_location('policy',policy_path);policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
free=policy.availability(pre)
eligible=[p for p in ('gpu_5090','gpu_4090') if free.get(p,0)>0]
if not eligible:raise RuntimeError('No free public candidate; no production job submitted')
partition=eligible[0];cpus=8 if partition.endswith('5090') else 6
if 'realism01-v1' in pre:raise RuntimeError('Existing same-task job: reconcile')
for path in HERE.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'))
manifest={}
for prefix,base in [('code',HERE),('frozen_snapshot',OUT/'frozen_snapshot')]:
    for p in base.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            manifest[prefix+'/'+p.relative_to(base).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
(OUT/'deployment_manifest.json').write_text(json.dumps(dict(files=manifest,partition=partition,cpus=cpus,time_limit='01:00:00',scientific_gates=dict(path_CPU_GPU=1e-9,replay=1e-9,spatial=2e-5,spectral_holdout=2e-5)),indent=2),encoding='utf-8')
bundle=OUT/'deployment.tar'
if bundle.exists():raise RuntimeError('Preserve prior deployment archive')
with tarfile.open(bundle,'w') as archive:
    for name in manifest:
        prefix,relative=name.split('/',1);base=HERE if prefix=='code' else OUT/'frozen_snapshot'
        archive.add(base/relative,arcname=name,recursive=False)
    archive.add(OUT/'deployment_manifest.json',arcname='deployment_manifest.json')
ssh(f'test ! -e {DEST} && mkdir {DEST}','mkdir')
scp=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=10',str(bundle),'Paratera-scxl838:'+DEST+'/deployment.tar']
p=subprocess.run(scp,capture_output=True,timeout=60)
(OUT/'upload.stdout').write_bytes(p.stdout);(OUT/'upload.stderr').write_bytes(p.stderr)
if p.returncode:raise RuntimeError('Upload failed')
digest=hashlib.sha256(bundle.read_bytes()).hexdigest()
ssh(f'cd {DEST} && echo "{digest}  deployment.tar" | sha256sum -c - && tar -xf deployment.tar && /data/home/scxl838/.conda/envs/tmm5090/bin/python -c "import hashlib,json,pathlib; m=json.load(open(\"deployment_manifest.json\")); assert all(hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h for p,h in m[\"files\"].items()); print(\"all remote source hashes verified\")"','remote_hashes')
state=dict(status='SUBMITTING_UNKNOWN_UNTIL_RECEIPT',remote=DEST,partition=partition,cpus=cpus,local_time=datetime.datetime.now().isoformat(),archive_sha256=digest)
receipt.write_text(json.dumps(state,indent=2))
raw=ssh(f'cd {DEST} && sbatch --parsable -p {partition} --cpus-per-task={cpus} code/remote_batch.sbatch','submit',timeout=35).decode().strip()
job=raw.split(';')[0]
if not job.isdigit():raise RuntimeError('Ambiguous submission: '+raw)
state.update(status='SUBMITTED',job_id=job,raw_receipt=raw);receipt.write_text(json.dumps(state,indent=2))
print(json.dumps(state),flush=True)
