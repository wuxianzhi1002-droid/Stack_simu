"""Read-only new-cluster GPU facts and non-creating account eligibility tests."""
from connection_probe import run,BASE,OUT
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    result=run('new_partitions_devices_quota',BASE+['Paratera-scvk030',
      'source /etc/profile; timeout 8s scontrol show partition; timeout 8s sinfo -O PARTITION,HOSTNAME,GPU_TOTAL,GPU_AVAIL,STATE; timeout 8s scontrol show nodes; df -h /data/run01/scvk030 /ssd/home/scvk030; ls -ld /ssd/home/scvk030; quota -s 2>&1'],limit=35)
    for part in ('gpu_5090','hp_5090','gpu_4090','hp_4090'):
        # Reuse an existing script on the OLD account only; test-only never creates a job.
        cpu=6 if part.endswith('4090') else 8
        account=' --account=hp'+part[-4:] if part.startswith('hp_') else ''
        command=(f'source /etc/profile; timeout 10s sbatch --test-only --partition={part}{account} '
                 f'--gres=gpu:1 --cpus-per-task={cpu} --time=01:00:00 '
                 '/data/run01/scxl838/commercial_optical_train_fullband_20261020_v2_smoke_v1/code/remote_batch_smoke.sbatch; rc=$?; echo ACCESS_RC=$rc')
        run('old_access_'+part,BASE+['Paratera-scxl838',command],limit=25)
