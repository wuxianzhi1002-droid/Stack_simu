"""Operations-only v4; no modification to the already frozen science package."""
import json
from deploy_smoke import OUT,DEST,query,save
from resource_policy_v2 import select,account_option,policy

if __name__=='__main__':
    receipt=OUT/'smoke_submission.json'
    if receipt.exists():raise FileExistsError('Receipt exists; reconcile before any retry')
    active=query('source /etc/profile; timeout 12s squeue -u scxl838 -h -o "%i|%j|%T"','smoke_v4_active')
    if active.strip():raise RuntimeError('Active allocation; no duplicate')
    prior=query('source /etc/profile; timeout 12s sacct -j 1716673 -X -n -P -o JobID,State,ExitCode','smoke_v4_prior')
    if '1716673|COMPLETED|0:0' not in prior:raise RuntimeError('Prior terminal unknown')
    part,details=select('smoke_v4')
    query(f'cd {DEST} && sha256sum -c files.sha256','smoke_v4_hashes')
    state={'remote':DEST,'status':'SUBMITTING_UNKNOWN','partition':part,'selection':details,
           'time_limit':'01:00:00','cpus':policy.PARTITION_CPUS[part]}
    save(receipt,state)
    raw=query(f'source /etc/profile; cd {DEST} && sbatch --parsable --partition={part}{account_option(part)} --cpus-per-task={state["cpus"]} code/remote_batch_smoke.sbatch','smoke_v4_submit')
    job=raw.strip().split(';')[0]
    if not job.isdigit():raise RuntimeError('Unknown receipt; reconcile, never blindly retry')
    state.update(status='SUBMITTED',job_id=job)
    receipt.write_text(json.dumps(state,indent=2),encoding='utf-8')
    print(json.dumps(state),flush=True)
