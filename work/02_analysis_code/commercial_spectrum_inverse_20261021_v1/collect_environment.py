"""Read-only collection of the exact reused environment; no installation or optical evaluation."""
from cloud_ops import call
from common import OUT,sha,save
BASE='/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5'
folder=OUT/'environment';folder.mkdir(exist_ok=False)
for name in ('environment_freeze_v2.txt','environment_v2.sha256'):
    blob=call('environment_'+name,f'cat {BASE}/{name}')
    with (folder/name).open('xb') as f:f.write(blob)
assert sha(folder/'environment_freeze_v2.txt')=='599454de3f91075d668397ed4bb35b6b2f9a949881dfccbf58d8fda7b1c7f764'
save(folder/'runtime_paths.json',{'python':BASE+'/.venv_gpu_v2/bin/python','environment_sha256':sha(folder/'environment_freeze_v2.txt'),
     'local_python':'D:/Users/wuxianzhi/anaconda3/python.exe','local_versions':'Python 3.12.4, numpy 1.26.4, matplotlib 3.8.4',
     'GPU_version_reporting':'CuPy 13.6.0 reports driver 12000/runtime12090; wheel version strings not substituted for actual query'})
