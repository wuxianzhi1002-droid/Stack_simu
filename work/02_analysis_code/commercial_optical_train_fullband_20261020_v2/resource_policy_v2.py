"""Operations recovery: site's supported public query returns all four rows.

Do not query the HP sinfo wrappers interactively: hp_4090 hung in v1.
Account permission remains a separate bounded test-only check for EACH row.
"""
from resource_policy import policy,account_option
from remote_status import query

def select(label):
    raw=query('source /etc/profile; timeout 12s sinfo -p gpu_5090',label+'_capacity')
    counts=policy.availability(raw)
    eligible=[];tests={}
    for part in policy.PARTITIONS:
        cmd=(f'source /etc/profile; timeout 12s sbatch --test-only --partition={part}'
             f'{account_option(part)} --gres=gpu:1 --cpus-per-task={policy.PARTITION_CPUS[part]}'
             ' --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc')
        try:
            result=query(cmd,label+'_access_'+part)
            tests[part]=result
            if 'ACCESS_RC=0' in result:eligible.append(part)
        except RuntimeError as error:
            tests[part]={'status':'UNKNOWN_OR_REJECTED','error':str(error)}
    choices=[p for p in eligible if counts[p]>0] or eligible[:1]
    if not choices:raise RuntimeError('No confirmed account-eligible candidate; no submission')
    return choices[0],dict(counts=counts,eligible=eligible,tests=tests,
        source='site sinfo -p gpu_5090; all four capacity rows required')
