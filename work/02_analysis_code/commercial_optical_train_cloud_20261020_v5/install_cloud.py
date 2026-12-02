"""Create isolated offline environment on the mounted data disk, not system CUDA."""
import hashlib,json,os,subprocess,sys,sysconfig,zipfile
from pathlib import Path

root=Path(__file__).resolve().parent.parent
expected_mount=os.environ['CLOUD_DATA_UUID']
actual=subprocess.check_output(['findmnt','-no','UUID','--target',str(root)],text=True).strip()
assert actual==expected_mount and expected_mount
for manifest in ('code.sha256','inputs.sha256','wheels.sha256'):
    subprocess.run(['sha256sum','-c',manifest],cwd=root,check=True)
venv=root/'.venv_gpu'
assert not venv.exists()
subprocess.run([sys.executable,'-m','venv','--without-pip',str(venv)],check=True)
site=venv/'lib/python3.10/site-packages'
with zipfile.ZipFile(root/'wheels/pip-25.0.1-py3-none-any.whl') as wheel:
    for name in wheel.namelist():
        assert not name.startswith('/') and '..' not in Path(name).parts
    wheel.extractall(site)
python=str(venv/'bin/python')
subprocess.run([python,'-m','pip','install','--no-index','--no-cache-dir','--only-binary=:all:',
                '--find-links',str(root/'wheels'),'-r',str(root/'code/requirements_runtime.txt'),
                'nvidia-cuda-runtime-cu12==12.0.146','nvidia-cuda-nvrtc-cu12==12.0.140',
                'nvidia-cuda-nvcc-cu12==12.0.140','nvidia-cufft-cu12==11.0.2.54'],check=True)
subprocess.run([python,'-m','pip','check'],check=True)
result=subprocess.check_output([python,'-m','pip','freeze'],text=True)
(root/'environment_freeze.txt').write_text(result)
print(result,flush=True)
