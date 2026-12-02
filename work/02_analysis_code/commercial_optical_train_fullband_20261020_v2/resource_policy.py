"""Site sinfo is a shell wrapper: query individual partition, parse all 4 rows.

Comma-separated stock-Slurm sinfo invocation gives no free-GPU table here;
parajobs is the job listing, not the capacity table. Preserve both discoveries.
"""
import importlib.util
from remote_status import query
spec=importlib.util.spec_from_file_location('four_policy','C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation/scripts/partition_policy.py')
policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
def select(label):
    complete=[];diagnostics={}
    for part in policy.PARTITIONS:
        raw=query(f'source /etc/profile; timeout 12s sinfo -p {part}; rc=$?; echo RESOURCE_RC=$rc',label+'_capacity_'+part)
        try:counts=policy.availability(raw);complete.append(counts);diagnostics[part]={'complete':True,'counts':counts}
        except RuntimeError:diagnostics[part]={'complete':False,'raw_recorded':True}
    if not complete:raise RuntimeError('No complete four-partition capacity table; UNKNOWN, no submission')
    counts=complete[-1];eligible=[];tests={}
    for part in policy.PARTITIONS:
        cpu=policy.PARTITION_CPUS[part];account=' --account='+policy.PARTITION_ACCOUNTS[part] if part in policy.PARTITION_ACCOUNTS else ''
        raw=query(f'source /etc/profile; timeout 12s sbatch --test-only --partition={part}{account} --gres=gpu:1 --cpus-per-task={cpu} --time=01:00:00 --wrap=true; rc=$?; echo ACCESS_RC=$rc',label+'_access_'+part)
        tests[part]=raw
        if 'ACCESS_RC=0' in raw:eligible.append(part)
    choices=[p for p in eligible if counts[p]>0] or eligible[:1]
    if not choices:raise RuntimeError('No account-eligible partition')
    return choices[0],{'counts':counts,'eligible':eligible,'tests':tests,'queries':diagnostics,'source':'site sinfo -p ONE partition returns four-row capacity table'}
def account_option(part):return ' --account='+policy.PARTITION_ACCOUNTS[part] if part in policy.PARTITION_ACCOUNTS else ''
