"""Expose pinned pip CUDA12 headers without replacing the system CUDA11.8 toolkit."""
from pathlib import Path
import json
import sys

root=Path('/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1')
site=Path(sys.prefix)/'lib/python3.11/site-packages/nvidia'
runtime=site/'cuda_runtime'
nvcc=site/'cuda_nvcc'
cuda=root/'cuda12';cuda.mkdir()
(cuda/'include').symlink_to(runtime/'include',target_is_directory=True)
(cuda/'bin').symlink_to(nvcc/'bin',target_is_directory=True)
if not (runtime/'include/crt').exists():
    (runtime/'include/crt').symlink_to(nvcc/'include/crt',target_is_directory=True)
libraries=[runtime/'lib',site/'cuda_nvrtc/lib',site/'cufft/lib',site/'cublas/lib']
assert all(path.is_dir() for path in libraries)
with (root/'cuda_layout.json').open('x') as stream:
    json.dump(dict(CUDA_PATH=str(cuda),LD_LIBRARY_PATH=':'.join(map(str,libraries)),
                   toolkit='12.0 pinned wheel runtime, no system toolkit modification'),stream,indent=2)
