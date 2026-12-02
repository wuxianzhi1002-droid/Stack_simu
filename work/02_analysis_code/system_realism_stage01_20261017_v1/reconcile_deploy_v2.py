"""Recover pre-submit interface timeout; never repeat an ambiguous sbatch."""
from pathlib import Path
import datetime,hashlib,json,subprocess,shlex
from remote_ops import OUT,SSH
DEST='/data/run01/scxl838/system_realism_stage01_20261017_v1'
def query(command,label,limit=30):
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    try:
        p=subprocess.run(SSH+[command],capture_output=True,timeout=limit)
        stdout,stderr=p.stdout,p.stderr;status=p.returncode
    except subprocess.TimeoutExpired as e:
        stdout,stderr=e.stdout or b'',e.stderr or b'';status='UNKNOWN_TIMEOUT'
    (OUT/f'{label}_{stamp}.stdout').write_bytes(stdout);(OUT/f'{label}_{stamp}.stderr').write_bytes(stderr)
    print(stdout.decode('utf-8',errors='replace'),flush=True)
    if status!=0:raise RuntimeError(f'{label}: {status}; no implicit submission/retry')
    return stdout.decode()
if (OUT/'submission.json').exists():raise RuntimeError('Existing submit receipt must be reconciled, not resubmitted')
raw=query('date -Is; timeout 6s squeue -u scxl838 -h -o "%i|%j|%T|%R"; timeout 6s ls -l '+DEST,'reconcile')
if 'realism01-v1' in raw:raise RuntimeError('Existing task found')
# Check uploaded archive digest before extraction; preserve the previously
# uploaded frozen code and do not regenerate its manifest.
digest=hashlib.sha256((OUT/'deployment.tar').read_bytes()).hexdigest()
check="import hashlib,json,pathlib; m=json.load(open('deployment_manifest.json')); assert all(hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h for p,h in m['files'].items()); print('HASHES_OK')"
raw=query(f'cd {DEST} && echo "{digest}  deployment.tar" | sha256sum -c - && tar -xf deployment.tar && timeout 10s /usr/bin/python3 -c '+shlex.quote(check),'verify_uploaded',40)
assert 'HASHES_OK' in raw
resources=query('sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090','recheck_resources')
import importlib.util
spec=importlib.util.spec_from_file_location('policy',Path('C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py'));policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
free=policy.availability(resources);eligible=[p for p in ('gpu_5090','gpu_4090') if free.get(p,0)>0]
if not eligible:raise RuntimeError('No free eligible public partition')
partition=eligible[0];cpus=8 if partition.endswith('5090') else 6
receipt=OUT/'submission.json';state=dict(status='SUBMITTING_UNKNOWN_UNTIL_RECEIPT',remote=DEST,partition=partition,cpus=cpus,local_time=datetime.datetime.now().isoformat(),archive_sha256=digest)
receipt.write_text(json.dumps(state,indent=2))
raw=query(f'cd {DEST} && sbatch --parsable -p {partition} --cpus-per-task={cpus} code/remote_batch.sbatch','submit_v2')
job=raw.strip().split(';')[0]
assert job.isdigit(),raw
state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2));print(json.dumps(state),flush=True)
