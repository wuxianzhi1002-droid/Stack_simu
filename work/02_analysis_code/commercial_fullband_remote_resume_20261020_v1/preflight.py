"""Read-only account, storage, original deployment and four-row resource audit."""
import shlex,sys
from pathlib import Path
from connection_probe import run,BASE,OUT,ROOT
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    checks=[('restored_account',
      'source /etc/profile; date -Is; timeout 8s sacctmgr show assoc where user=scxl838 format=User,Account,Partition,QOS,MaxJobs,MaxSubmit -P; timeout 8s squeue -u scxl838; timeout 8s sacct -j 1716673 -X -n -P -o JobID,State,ExitCode'),
      ('storage_paths',
      'ls -ld /data/run01/scxl838 /data/run01/scxl838/commercial_optical_train_fullband_20261020_v2_smoke_v1 /data/run01/scxl838/system_realism_stage01_20261017_v2/frozen_snapshot/work/02_analysis_code; df -h /data/run01/scxl838; test -x /data/home/scxl838/.conda/envs/tmm5090/bin/python && echo BASEPY_PRESENT; ls -ld /vast/scxl838/multi_roi_gpu_20261010_v01/wheels'),
      ('deployed_smoke_hashes',
      'cd /data/run01/scxl838/commercial_optical_train_fullband_20261020_v2_smoke_v1 && sha256sum -c files.sha256; source /etc/profile; module avail cuda 2>&1 | tail -n 12')]
    capacity=ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v2/read_capacity.py'
    checks.append(('four_partition_capacity','timeout 18s /usr/bin/python3 -c '+shlex.quote(capacity.read_text(encoding='utf-8'))))
    for label,command in checks:
        result=run(label,BASE+['Paratera-scxl838',command],limit=30)
        if result['returncode']!=0:sys.exit('Preflight UNKNOWN/failed; no submission')
