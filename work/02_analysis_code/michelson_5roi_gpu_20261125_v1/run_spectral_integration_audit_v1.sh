#!/bin/bash
set -euo pipefail
cd "${PROJECT_ROOT:?}"
venv=/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5/.venv_gpu_v2
site="$venv/lib/python3.10/site-packages"
export LD_LIBRARY_PATH="$site/cufinufft:$site/nvidia/cuda_nvrtc/lib:$site/nvidia/cuda_runtime/lib:$site/nvidia/cufft/lib:$site/nvidia/cublas/lib:$site/nvidia/cusolver/lib:$site/nvidia/cusparse/lib:$site/nvidia/nvjitlink/lib"
export CUDA_VISIBLE_DEVICES=0
export PYTHONPATH="$PROJECT_ROOT/work/02_analysis_code/michelson_5roi_gpu_20261125_v1"
"$venv/bin/python" -B -u "$PYTHONPATH/gpu_spectral_integration_audit_v1.py" "$@"
