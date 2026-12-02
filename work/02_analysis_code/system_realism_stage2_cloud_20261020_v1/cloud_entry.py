"""Cloud execution metadata and strict controls precede the unchanged science continuation."""
from pathlib import Path
import datetime as dt
import hashlib
import importlib.util
import json
import os
import socket
import sys
import time
import traceback

def main():
    started=time.monotonic();root=Path(os.environ['PROJECT_ROOT']);run=os.environ['CLOUD_RUN_ID']
    out=root/'output'
    assert run.isdigit() and not os.environ.get('SLURM_JOB_ID')
    def save(name,value):
        with (out/name).open('x') as stream:json.dump(value,stream,indent=2,allow_nan=False)
    save('cloud_started_'+run+'.json',dict(run_id=run,scheduler='none',hostname=socket.gethostname(),
         pid=os.getpid(),utc=dt.datetime.now(dt.timezone.utc).isoformat(),source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    try:
        import cpu_gpu_control
        cpu_gpu_control.main()
        spec=importlib.util.spec_from_file_location('cloud_scientific_driver',root/'code/driver.py')
        module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
        module.main()
        save('cloud_finished_'+run+'.json',dict(run_id=run,passed=True,elapsed_seconds=time.monotonic()-started,
             continuation=json.loads((out/'continuation.json').read_text())))
    except Exception as error:
        save('cloud_failure_'+run+'.json',dict(run_id=run,passed=False,type=type(error).__name__,
             message=str(error),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started))
        raise

if __name__=='__main__':main()
