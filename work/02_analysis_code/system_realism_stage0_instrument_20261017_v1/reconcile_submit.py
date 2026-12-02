"""Recover existing immutable upload after SSH loss; never rerun deployment."""
from pathlib import Path
import datetime,hashlib,importlib.util,json,subprocess
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage0_instrument_20261017_v1'
DEST='/data/run01/scxl838/system_realism_stage0_instrument_20261017_v1'
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
def query(cmd,label):
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    try:p=subprocess.run(SSH+[cmd],capture_output=True,timeout=40);stdout,stderr,rc=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as e:stdout,stderr,rc=e.stdout or b'',e.stderr or b'','UNKNOWN'
    (OUT/f'{label}_{stamp}.stdout').write_bytes(stdout);(OUT/f'{label}_{stamp}.stderr').write_bytes(stderr)
    print(label,rc,stdout.decode(errors='replace')[-1000:],flush=True)
    if rc!=0:raise RuntimeError('UNKNOWN/failed; reconcile, never blind resubmit')
    return stdout.decode(errors='replace')
receipt=OUT/'submission.json';assert not receipt.exists(),'Receipt exists; reconcile actual job first'
raw=query('timeout 8s sacct -j 1707860 -X -n -P -o JobID,State,ExitCode; timeout 8s squeue -u scxl838 -h -o "%i|%j|%T"; timeout 8s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090','recover_state')
assert '1707860|COMPLETED|0:0' in raw and 'realism0-instr' not in raw
digest=hashlib.sha256((OUT/'deployment.tar').read_bytes()).hexdigest()
# Prior extraction was timeout-bounded; inspect its completion instead of
# re-extracting an already complete upload. This only manages files, no kernels.
query(f'cd {DEST} && echo "{digest}  deployment.tar" | sha256sum -c - && if test ! -f code_hashes.sha256; then timeout 15s tar -xf deployment.tar; fi && timeout 10s sha256sum -c code_hashes.sha256','recover_hashes')
spec=importlib.util.spec_from_file_location('policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py');policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
free=policy.availability(raw);eligible=[]
for part in ['gpu_5090','hp_5090','gpu_4090','hp_4090']:
    cpus=8 if part.endswith('5090') else 6
    account=' --account='+('hp5090' if part.endswith('5090') else 'hp4090') if part.startswith('hp_') else ''
    r=query(f'timeout 8s sbatch --test-only -p {part}{account} --gres=gpu:1 --cpus-per-task={cpus} --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc','recover_access_'+part)
    if 'ACCESS_RC=0' in r:eligible.append(part)
choices=[p for p in eligible if free[p]>0] or eligible[:1];assert choices
part=choices[0];cpus=8 if part.endswith('5090') else 6
state=dict(status='SUBMITTING_UNKNOWN',remote=DEST,partition=part,cpus=cpus,previous_job='1707860',time_limit='01:00:00',archive_sha256=digest)
receipt.write_text(json.dumps(state,indent=2))
account=' --account='+('hp5090' if part.endswith('5090') else 'hp4090') if part.startswith('hp_') else ''
job=query(f'cd {DEST} && sbatch --parsable -p {part}{account} --cpus-per-task={cpus} code/remote_batch.sbatch','recover_submit').strip().split(';')[0]
assert job.isdigit(),job
state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2));print(json.dumps(state))
