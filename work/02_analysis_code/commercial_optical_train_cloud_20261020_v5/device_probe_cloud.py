"""Record actual direct-cloud one-GPU runtime; no Slurm impersonation."""
import json,os,platform,subprocess,sys
from pathlib import Path
import cupy as cp

root=Path(os.environ['CLOUD_PROJECT_ROOT']);run=os.environ['CLOUD_RUN_ID']
count=cp.cuda.runtime.getDeviceCount()
report={'job_id':run,'hostname':platform.node(),'executable':sys.executable,'python':sys.version,
        'visible_devices':count,'CUDA_VISIBLE_DEVICES':os.environ.get('CUDA_VISIBLE_DEVICES'),
        'nvidia_smi':subprocess.check_output(['nvidia-smi','--query-gpu=name,uuid,driver_version,memory.total','--format=csv'],text=True),
        'driver':cp.cuda.runtime.driverGetVersion(),'runtime':cp.cuda.runtime.runtimeGetVersion(),'passed':count==1}
folder=root/'output'/('job_'+run);folder.mkdir(exist_ok=False)
(folder/'device.json').write_text(json.dumps(report,indent=2))
if not report['passed']:raise SystemExit('Exactly one visible GPU required')
print(json.dumps(report),flush=True)
