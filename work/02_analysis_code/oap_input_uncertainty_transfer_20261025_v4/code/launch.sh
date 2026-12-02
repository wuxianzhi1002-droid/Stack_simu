#!/usr/bin/env bash
set -euo pipefail
root=/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1
base=/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5
cd "$root"
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || exit 73
test "$(findmnt -no UUID --target "$root")" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
sha256sum -c code.sha256
(cd "$base" && sha256sum -c environment_v2.sha256)
export CLOUD_PROJECT_ROOT="$root" CLOUD_RUN_ID=stream01 CUDA_VISIBLE_DEVICES=0
export PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
site="$base/.venv_gpu_v2/lib/python3.10/site-packages"
export CUDA_PATH="$site/nvidia/cuda_runtime"
export LD_LIBRARY_PATH="$site/nvidia/cuda_runtime/lib:$site/nvidia/cuda_nvrtc/lib:$site/nvidia/cufft/lib:$site/nvidia/cublas/lib:$site/nvidia/cusolver/lib:$site/nvidia/cusparse/lib:$site/nvidia/nvjitlink/lib"
export CPLUS_INCLUDE_PATH="$site/nvidia/cuda_nvcc/include" CUPY_COMPILE_WITH_PTX=0 CUPY_CACHE_DIR="$root/cupy_cache"
date -Ins > started.txt
set +e
timeout --signal=TERM --kill-after=10s 3500 "$base/.venv_gpu_v2/bin/python" -u code/cloud_worker.py --root "$root" > console.stdout 2> console.stderr
rc=$?
printf '%s\n' "$rc" > exit_code.txt
date -Ins > finished.txt
exit "$rc"
