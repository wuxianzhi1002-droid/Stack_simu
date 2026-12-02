"""Hash verification via coreutils only; no repeat extraction or login Python."""
import datetime,hashlib,json,subprocess,sys
from remote_ops import OUT,SSH
DEST='/data/run01/scxl838/system_realism_stage01_20261017_v1'
def query(command,label,limit=30):
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    try:
        p=subprocess.run(SSH+[command],capture_output=True,timeout=limit);stdout,stderr,status=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as e:stdout,stderr,status=e.stdout or b'',e.stderr or b'','UNKNOWN_TIMEOUT'
    (OUT/f'{label}_{stamp}.stdout').write_bytes(stdout);(OUT/f'{label}_{stamp}.stderr').write_bytes(stderr)
    print(stdout.decode('utf-8',errors='replace'),flush=True)
    if status!=0:raise RuntimeError(f'{label}: {status}; no implicit submission/retry')
    return stdout.decode()
if (OUT/'submission.json').exists():raise RuntimeError('Receipt exists; do not resubmit')
manifest=json.loads((OUT/'deployment_manifest.json').read_text())
checksum=OUT/'code_hashes_lf.sha256'
checksum.write_bytes(''.join(h+'  '+name+'\n' for name,h in manifest['files'].items()).encode('ascii'))
p=subprocess.run(['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8',str(checksum),'Paratera-scxl838:'+DEST+'/code_hashes_lf.sha256'],capture_output=True,timeout=30)
(OUT/'hashfile_upload.stdout').write_bytes(p.stdout);(OUT/'hashfile_upload.stderr').write_bytes(p.stderr)
assert p.returncode==0
query(f'cd {DEST} && timeout 12s sha256sum -c code_hashes_lf.sha256','source_verify_v4')
resources=query('date -Is; squeue -u scxl838 -h -o "%i|%j|%T|%R"; sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090','resources_v3')
if 'realism01-v1' in resources:raise RuntimeError('Existing task detected')
import importlib.util
spec=importlib.util.spec_from_file_location('policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py');policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
free=policy.availability(resources);eligible=[p for p in ('gpu_5090','gpu_4090') if free.get(p,0)>0]
if not eligible:raise RuntimeError('No free eligible public partition')
partition=eligible[0];cpus=8 if partition.endswith('5090') else 6
receipt=OUT/'submission.json';state=dict(status='SUBMITTING_UNKNOWN_UNTIL_RECEIPT',remote=DEST,partition=partition,cpus=cpus,local_time=datetime.datetime.now().isoformat(),archive_sha256=hashlib.sha256((OUT/'deployment.tar').read_bytes()).hexdigest(),source_verification='coreutils sha256sum: all deployment files verified')
receipt.write_text(json.dumps(state,indent=2))
raw=query(f'cd {DEST} && sbatch --parsable -p {partition} --cpus-per-task={cpus} code/remote_batch.sbatch','submit_v3')
job=raw.strip().split(';')[0];assert job.isdigit(),raw
state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2));print(json.dumps(state),flush=True)
