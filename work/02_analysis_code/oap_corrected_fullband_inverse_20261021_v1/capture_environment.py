"""Read existing cloud package metadata only, without creating a GPU context."""
import subprocess, sys
from common import OUT, SSH, save, now, sha, Path

if __name__=='__main__':
    folder=OUT/'environment_01';folder.mkdir(exist_ok=False)
    script="""import importlib.metadata as m,json,sys,platform,subprocess
names=['numpy','scipy','cupy-cuda12x','finufft','cufinufft','nvidia-cuda-runtime-cu12','nvidia-cuda-nvrtc-cu12','nvidia-cufft-cu12']
print(json.dumps({'python':sys.version,'platform':platform.platform(),'packages':{n:m.version(n) for n in names}},indent=2))
print(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))
"""
    python='/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5/.venv_gpu_v2/bin/python'
    cmd=python+" -; date -Is; hostname; findmnt -no SOURCE,FSTYPE,UUID --target /mnt/stack_simu_data; nvidia-smi --query-gpu=uuid,name,driver_version,memory.total --format=csv,noheader"
    with (folder/'stdout').open('xb') as so,(folder/'stderr').open('xb') as se:
        result=subprocess.run(SSH+[cmd],input=script.encode(),stdout=so,stderr=se,timeout=30)
    save(folder/'receipt.json',{'time':now(),'command':cmd,'input_script':script,'returncode':result.returncode,
                               'stdout_sha256':sha(folder/'stdout'),'no_GPU_context_created':True,
                               'local_interpreter':sys.executable,'script_sha256':sha(Path(__file__))})
    print((folder/'stdout').read_text(encoding='utf-8',errors='replace'));assert result.returncode==0
