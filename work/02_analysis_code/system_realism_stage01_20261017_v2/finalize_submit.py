"""Finish bounded extraction of the already-uploaded immutable bundle, then submit once."""
from pathlib import Path
import datetime,importlib.util,json,subprocess
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage01_20261017_v2'
DEST='/data/run01/scxl838/system_realism_stage01_20261017_v2'
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
def query(cmd,label,limit=35):
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    try:p=subprocess.run(SSH+[cmd],capture_output=True,timeout=limit);stdout,stderr,rc=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as e:stdout,stderr,rc=e.stdout or b'',e.stderr or b'','UNKNOWN'
    (OUT/f'{label}_{stamp}.stdout').write_bytes(stdout);(OUT/f'{label}_{stamp}.stderr').write_bytes(stderr)
    print(stdout.decode(errors='replace')[-1000:],flush=True)
    if rc!=0:raise RuntimeError(f'{label}:{rc}; never retry ambiguous submission')
    return stdout.decode()
receipt=OUT/'submission.json'
if receipt.exists():raise RuntimeError('Receipt exists: reconcile first')
# Extraction is already complete: independent all-file checksum verified it.
# Do not repeat extraction merely because the prior SSH exit was unknown.
query(f'cd {DEST} && timeout 12s sha256sum -c code_hashes.sha256','resume_hashes')
raw=query('sacct -j 1707779 -n -X -o JobID,State,ExitCode -P; squeue -u scxl838 -h -o "%i|%j|%T|%R"; sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090','resume_resources')
assert '1707779|FAILED|1:0' in raw and 'realism01-v2' not in raw
spec=importlib.util.spec_from_file_location('policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py');policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
free=policy.availability(raw);eligible=[p for p in ('gpu_5090','gpu_4090') if free.get(p,0)>0];assert eligible
part=eligible[0];cpus=8 if part.endswith('5090') else 6
manifest=json.loads((OUT/'deployment_manifest.json').read_text())
state=dict(status='SUBMITTING_UNKNOWN',remote=DEST,partition=part,cpus=cpus,previous_failed_job='1707779',time_limit='01:00:00')
receipt.write_text(json.dumps(state,indent=2))
raw=query(f'cd {DEST} && sbatch --parsable -p {part} --cpus-per-task={cpus} code/remote_batch.sbatch','resume_submit')
job=raw.strip().split(';')[0];assert job.isdigit(),raw
state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2));print(json.dumps(state))
