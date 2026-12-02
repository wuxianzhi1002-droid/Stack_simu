#!/usr/bin/env bash
set -euo pipefail
root=/mnt/stack_simu_data/STACK_simu/oap_incident_collimation_20261023_v4
base=/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5
cd "$root"
test ! -e started.txt
date -Ins > started.txt
rc=1
finish() { printf '%s\n' "$rc" > exit_code.txt; date -Ins > finished.txt; }
trap finish EXIT
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || { rc=75; exit "$rc"; }
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
test "$(findmnt -no UUID --target "$root")" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" = GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389
sha256sum -c code.sha256 > source_verification.log
sha256sum -c inputs.sha256 > input_verification.log
export CUDA_VISIBLE_DEVICES=0 PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
site="$base/.venv_gpu_v2/lib/python3.10/site-packages"
export CUDA_PATH="$site/nvidia/cuda_runtime"
export LD_LIBRARY_PATH="$site/nvidia/cuda_runtime/lib:$site/nvidia/cuda_nvrtc/lib:$site/nvidia/cufft/lib:$site/nvidia/cublas/lib:$site/nvidia/cusolver/lib:$site/nvidia/cusparse/lib:$site/nvidia/nvjitlink/lib"
export CPLUS_INCLUDE_PATH="$site/nvidia/cuda_nvcc/include" CUPY_COMPILE_WITH_PTX=0 CUPY_CACHE_DIR="$root/cupy_cache"
set +e
timeout --signal=TERM --kill-after=10s 3400 "$base/.venv_gpu_v2/bin/python" -B -u code/map_and_refine.py > stdout.log 2> stderr.log
rc=$?
exit "$rc"
