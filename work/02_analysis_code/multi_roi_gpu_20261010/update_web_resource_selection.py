from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for name in ('optical_spectrum_web_gpu_20261011','optical_spectrum_web_unknown_film_20261011'):
    folder=ROOT/'work/02_analysis_code'/name
    p=folder/'remote_tasks.py';s=p.read_text(encoding='utf-8')
    start=s.index('GPU_POLICIES = ');end=s.index('def script(',start)
    s=s[:start]+'from web_gpu_policy import GPU_POLICIES,validate_gpu_policy,choose_partition,transfer_pending\n\n'+s[end:]
    s=s.replace("def script(kind,remote_folder,gpu_policy='available_first'):\n    partition=GPU_POLICIES[validate_gpu_policy(gpu_policy)]", "def script(kind,remote_folder,gpu_policy='available_first',selected_partition=None):\n    partition=selected_partition or GPU_POLICIES[validate_gpu_policy(gpu_policy)]\n    if partition not in ('gpu_5090','gpu_4090'): raise ValueError('Invalid partition')")
    s=s.replace("            (folder/'job.sbatch').write_text(script(job['kind'],remote_folder,job.get('gpu_policy','available_first'))", "            partition=choose_partition(job.get('gpu_policy','available_first'),ssh)\n            update(selected_partition=partition)\n            (folder/'job.sbatch').write_text(script(job['kind'],remote_folder,job.get('gpu_policy','available_first'),partition)")
    s=s.replace("        sid=job['slurm_id']; failures=0", """        sid=job['slurm_id']; failures=0; resource_checked=0.
        def save_transfer_script(partition):
            target=folder/'job_4090.sbatch'
            target.write_text(script(job['kind'],remote_folder,job.get('gpu_policy','available_first'),partition),encoding='utf-8',newline='\\n')
            put(target,remote_folder+'/job_4090.sbatch')""")
    marker="                if state=='COMPLETED': break"
    s=s.replace(marker,"""                if (state=='PENDING' or job.get('pending_transfer_old')) and time.monotonic()-resource_checked>30:
                    resource_checked=time.monotonic()
                    if transfer_pending(remote_folder,folder,job,ssh,put,update,save_transfer_script):
                        sid=job['slurm_id']; continue
                    if job.get('pending_transfer_old'):
                        cancel.wait(8); continue
"""+marker)
    p.write_text(s,encoding='utf-8',newline='\n')
    p=folder/'static/index.html';s=p.read_text(encoding='utf-8')
    s=s.replace('优先可用：同一作业允许两个分区，由调度器分配；不保证5090优先。不会自动转CPU，运行中不换卡。新设备先通过迁移检查。','优先可用：5090空闲时优先，否则选空闲4090；都忙时先排5090，每30秒检查4090资源，确认原等待作业已取消才转交。不会转CPU，运行中不换卡；新设备先做迁移检查。')
    p.write_text(s,encoding='utf-8',newline='\n')
