"""Four-partition availability-first selection; one confirmed live job at most."""
import re
import shlex

VERSION='20261017-four-partition-v1'
PARTITIONS=('gpu_5090','hp_5090','gpu_4090','hp_4090')
GPU_POLICIES={'available_first':'gpu_5090','only_5090':'gpu_5090','only_4090':'gpu_4090'}
POLICY_CANDIDATES={'available_first':PARTITIONS,'only_5090':('gpu_5090','hp_5090'),'only_4090':('gpu_4090','hp_4090')}
PARTITION_CPUS={p:6 if p.endswith('4090') else 8 for p in PARTITIONS}
PARTITION_ACCOUNTS={'hp_5090':'hp5090','hp_4090':'hp4090'}

def validate_gpu_policy(value):
    if value not in GPU_POLICIES:raise ValueError('未知GPU资源策略；仅允许优先可用、只用5090、只用4090')
    return value

def availability(raw):
    """Read free/total table, not the later 1..8 GPU job-size table."""
    counts={}
    for line in raw.splitlines():
        match=re.fullmatch(r'\s*(gpu_5090|gpu_4090|hp_5090|hp_4090)\s+(\d+)\s+(\d+)\s*',line)
        if match:
            name,free,total=match.groups();free,total=int(free),int(total)
            if free>total or (name in counts and counts[name]!=free):raise RuntimeError('GPU资源表不一致')
            counts[name]=free
    if set(counts)!=set(PARTITIONS):raise RuntimeError('四分区资源数据不完整；状态未知，不假称空闲或回退CPU')
    return counts

def hp_access(partition,ssh):
    """No job created; a rejected account must not cause a real submit loop."""
    ssh(f'timeout 6s sbatch --test-only --account={PARTITION_ACCOUNTS[partition]} --partition={partition} '
        f"--gres=gpu:1 --cpus-per-task={PARTITION_CPUS[partition]} --time=01:00:00 --wrap='/bin/true'")

def choose_partition(policy,ssh,current=None,diagnostics=None,allowed=None):
    candidates=POLICY_CANDIDATES[validate_gpu_policy(policy)]
    if allowed is not None:
        if not set(allowed)<=set(PARTITIONS):raise ValueError('Invalid partition candidates')
        candidates=tuple(p for p in candidates if p in allowed)
        if not candidates:raise ValueError('No permitted candidates')
    counts=availability(ssh('sinfo -p '+','.join(PARTITIONS)))
    rejected={}
    order=([current] if current in candidates else [])+[p for p in candidates if p!=current]
    for partition in order:
        if not counts[partition]:continue
        if partition in PARTITION_ACCOUNTS:
            try:hp_access(partition,ssh)
            except RuntimeError as error:rejected[partition]=str(error)[-800:];continue
        if diagnostics is not None:diagnostics.update(counts=counts,rejected=rejected,selected=partition,version=VERSION)
        return partition
    selected=current if current in candidates else next((p for p in candidates if p.startswith('gpu_')),candidates[0])
    if diagnostics is not None:diagnostics.update(counts=counts,rejected=rejected,selected=selected,version=VERSION)
    return selected

def transfer_pending(remote,folder,job,ssh,put,update,save_script):
    """Cancel PENDING only; confirm CANCELLED before one durable replacement."""
    policy=validate_gpu_policy(job.get('gpu_policy','available_first'))
    current=job.get('selected_partition',GPU_POLICIES[policy])
    old=job.get('pending_transfer_old') or job['slurm_id']
    target=job.get('pending_transfer_target')
    if not job.get('pending_transfer_old'):
        details={};target=choose_partition(policy,ssh,current=current,diagnostics=details)
        update(resource_selection=details)
        if target==current:return False
        update(pending_transfer_old=old,pending_transfer_target=target,message=target+'有空闲且检查通过，核对尚未运行作业后转交')
    target=target or 'gpu_4090'  # Recover legacy interrupted transfer records.
    if target not in POLICY_CANDIDATES[policy] or not re.fullmatch(r'\d+',str(old)):raise ValueError('Invalid transfer record')
    state_command='sacct -X -j '+str(old)+' --format=State --noheader --parsable2'
    def state():
        rows=ssh(state_command).splitlines()
        return rows[0].split('|')[0].strip().split()[0] if rows and rows[0].strip() else 'UNKNOWN'
    status=state()
    if status=='PENDING':ssh('scancel --state=PENDING '+str(old));status=state()
    if not status.startswith('CANCELLED'):
        running=status in ('RUNNING','CONFIGURING','COMPLETING','SUSPENDED')
        update(message='原作业未确认取消，不提交第二份',pending_transfer_old=None if running else old,pending_transfer_target=None if running else target)
        return False
    receipt=f'{remote}/slurm_id_from_{old}_to_{target}.txt'
    save_script(target)
    path=f'{remote}/job_{target}.sbatch'
    new=ssh(f'if test -s {shlex.quote(receipt)}; then cat {shlex.quote(receipt)}; else sbatch --parsable {shlex.quote(path)} | tee {shlex.quote(receipt)}; fi').strip().split(';')[0]
    if not re.fullmatch(r'\d+',new):raise RuntimeError('资源转交回执无效：'+new)
    history=job.get('resource_transfers',[])+[dict(old_job_id=old,new_job_id=new,old_partition=current,new_partition=target,reason='available partition; original confirmed CANCELLED')]
    update(slurm_id=new,selected_partition=target,state='queued',resource_transfers=history,pending_transfer_old=None,pending_transfer_target=None,message='已安全转交'+target+'；无并行重复作业')
    return True
