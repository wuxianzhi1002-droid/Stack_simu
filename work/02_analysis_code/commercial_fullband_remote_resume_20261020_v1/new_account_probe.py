"""Read-only inspection of the newly configured account; no inherited paths."""
from connection_probe import run,BASE,OUT
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    commands=[('new_identity',
      'date -Is; whoami; hostname; pwd; source /etc/profile; timeout 8s scontrol ping; timeout 8s squeue -u scvk030; timeout 8s sacctmgr show assoc where user=scvk030 format=User,Account,Partition,QOS,MaxJobs,MaxSubmit -P'),
      ('new_storage_environment',
      'source /etc/profile; ls -ld /data/home/scvk030 /vast/scvk030 /data/run01/scvk030; df -h /data/home/scvk030 /vast/scvk030; ls -la /data/home/scvk030; module avail cuda miniforge 2>&1 | tail -n 20; command -v python3; command -v sbatch'),
      ('new_capacity','source /etc/profile; timeout 12s sinfo')]
    for label,cmd in commands:
        result=run(label,BASE+['Paratera-scvk030',cmd],limit=30)
        if result['returncode']!=0:raise SystemExit('New-account inspection incomplete; no submission')
