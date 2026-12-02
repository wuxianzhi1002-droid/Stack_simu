"""Bounded, non-submitting account checks; preserve evidence, no CPU fallback."""
from remote_status import query,OUT
from deploy_smoke import DEST,save
from resource_policy import policy,account_option
if __name__=='__main__':
    result={}
    result['account']=query('source /etc/profile; timeout 12s sacctmgr show assoc where user=scxl838 format=User,Account,Partition,QOS,MaxJobs,MaxSubmit -P; timeout 12s squeue -u scxl838','account_snapshot')
    for part in policy.PARTITIONS:
        result[part]=query(f'source /etc/profile; timeout 12s sbatch --test-only --partition={part}{account_option(part)} --gres=gpu:1 --cpus-per-task={policy.PARTITION_CPUS[part]} --time=01:00:00 {DEST}/code/remote_batch_smoke.sbatch; rc=$?; echo ACCESS_RC=$rc','account_file_test_'+part)
    save(OUT/'account_diagnostic_01.json',result)
