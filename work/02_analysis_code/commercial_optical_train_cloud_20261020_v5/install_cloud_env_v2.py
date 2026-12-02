"""Independent complete GPU environment; preserve the initial smaller environment."""
import hashlib,os,subprocess,sys,zipfile
from pathlib import Path
root=Path(__file__).resolve().parent.parent
assert subprocess.check_output(['findmnt','-no','UUID','--target',str(root)],text=True).strip()==os.environ['CLOUD_DATA_UUID']
for name in ('code.sha256','inputs.sha256','wheels.sha256','linalg.sha256','operations_v2.sha256'):
    subprocess.run(['sha256sum','-c',name],cwd=root,check=True)
env=root/'.venv_gpu_v2';assert not env.exists()
subprocess.run([sys.executable,'-m','venv','--without-pip',str(env)],check=True)
site=env/'lib/python3.10/site-packages'
with zipfile.ZipFile(root/'wheels/pip-25.0.1-py3-none-any.whl') as z:
    assert all(not n.startswith('/') and '..' not in Path(n).parts for n in z.namelist());z.extractall(site)
py=str(env/'bin/python')
subprocess.run([py,'-m','pip','install','--no-index','--no-cache-dir','--only-binary=:all:',
    '--find-links',str(root/'wheels'),'--find-links',str(root/'linalg_wheels'),'-r',str(root/'code/requirements_runtime.txt'),
    'nvidia-cuda-runtime-cu12==12.0.146','nvidia-cuda-nvrtc-cu12==12.0.140','nvidia-cuda-nvcc-cu12==12.0.140',
    'nvidia-cufft-cu12==11.0.2.54','nvidia-cublas-cu12==12.0.2.224','nvidia-cusolver-cu12==11.4.3.1','nvidia-cusparse-cu12==12.0.1.140','nvidia-nvjitlink-cu12==12.0.140'],check=True)
subprocess.run([py,'-m','pip','check'],check=True)
freeze=subprocess.check_output([py,'-m','pip','freeze'],text=True)
(root/'environment_freeze_v2.txt').write_text(freeze)
with (root/'environment_v2.sha256').open('x') as f:f.write(hashlib.sha256(freeze.encode()).hexdigest()+'  environment_freeze_v2.txt\n')
print(freeze,flush=True)
