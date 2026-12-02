"""Submit recovery: actual site parajobs table, not stock-sinfo assumptions.

This local operations repair does not change the already hash-frozen GPU code.
Original prepare succeeded; original submit rejected incomplete resource data
before creating a receipt/job. All four visible candidates still get test-only.
"""
import importlib.util,json
from deploy_smoke import OUT,DEST,query,save
if __name__=='__main__':
    receipt=OUT/'smoke_submission.json'
    if receipt.exists():raise FileExistsError('Receipt exists; reconcile instead of resubmitting')
    active=query('source /etc/profile; timeout 12s squeue -u scxl838 -h -o "%i|%j|%T"','smoke_v2_active')
    if active.strip():raise RuntimeError('Active job; no parallel allocation')
    prior=query('source /etc/profile; timeout 12s sacct -j 1716673 -X -n -P -o JobID,State,ExitCode','smoke_v2_prior')
    if '1716673|COMPLETED|0:0' not in prior:raise RuntimeError('Prior terminal not confirmed')
    raw=query('source /etc/profile; timeout 12s parajobs','smoke_v2_resources')
    spec=importlib.util.spec_from_file_location('four_policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py')
    policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy);counts=policy.availability(raw)
    eligible=[];tests={}
    for part in policy.PARTITIONS:
        cpu=policy.PARTITION_CPUS[part];account=' --account='+policy.PARTITION_ACCOUNTS[part] if part in policy.PARTITION_ACCOUNTS else ''
        check=query(f'source /etc/profile; timeout 12s sbatch --test-only --partition={part}{account} --gres=gpu:1 --cpus-per-task={cpu} --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc','smoke_v2_access_'+part)
        tests[part]=check
        if 'ACCESS_RC=0' in check:eligible.append(part)
    choices=[p for p in eligible if counts[p]>0] or eligible[:1]
    if not choices:raise RuntimeError('No eligible partition')
    part=choices[0];account=' --account='+policy.PARTITION_ACCOUNTS[part] if part in policy.PARTITION_ACCOUNTS else ''
    query(f'cd {DEST} && sha256sum -c files.sha256','smoke_v2_final_hashes')
    state={'remote':DEST,'status':'SUBMITTING_UNKNOWN','partition':part,'counts':counts,'resource_source':'site parajobs four-partition table',
           'test_results':tests,'time_limit':'01:00:00','cpus':policy.PARTITION_CPUS[part]}
    save(receipt,state)
    raw=query(f'source /etc/profile; cd {DEST} && sbatch --parsable --partition={part}{account} --cpus-per-task={state["cpus"]} code/remote_batch_smoke.sbatch','smoke_v2_submit')
    job=raw.strip().split(';')[0]
    if not job.isdigit():raise RuntimeError('Unknown submit receipt; reconcile')
    state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2),encoding='utf-8');print(json.dumps(state),flush=True)
