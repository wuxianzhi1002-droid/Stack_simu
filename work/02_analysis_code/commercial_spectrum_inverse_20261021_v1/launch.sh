#!/usr/bin/env bash
set -euo pipefail
cd /mnt/stack_simu_data/STACK_simu/commercial_spectrum_inverse_20261021_v1
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || { echo 'GPU cooperative lock occupied'; exit 73; }
test "$(findmnt -n -o UUID /mnt/stack_simu_data)" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
sha256sum -c SHA256SUMS
BASE=/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5
test "$(sha256sum "$BASE/environment_freeze_v2.txt" | cut -d ' ' -f 1)" = 599454de3f91075d668397ed4bb35b6b2f9a949881dfccbf58d8fda7b1c7f764
(cd "$BASE" && sha256sum -c environment_v2.sha256)
export PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 CUDA_VISIBLE_DEVICES=0
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
site="$BASE/.venv_gpu_v2/lib/python3.10/site-packages"
export CUDA_PATH="$site/nvidia/cuda_runtime"
export LD_LIBRARY_PATH="$site/nvidia/cuda_runtime/lib:$site/nvidia/cuda_nvrtc/lib:$site/nvidia/cufft/lib:$site/nvidia/cublas/lib:$site/nvidia/cusolver/lib:$site/nvidia/cusparse/lib:$site/nvidia/nvjitlink/lib"
export CPLUS_INCLUDE_PATH="$site/nvidia/cuda_nvcc/include"
export CUPY_CACHE_DIR="$PWD/cupy_cache" CUPY_COMPILE_WITH_PTX=0
date -Ins > started.txt
hostname >> started.txt
nvidia-smi --query-gpu=name,uuid,driver_version,memory.free --format=csv >> started.txt
printf '%s\n' "$BASE/.venv_gpu_v2/bin/python -u code/run_inverse_v2.py --observations data/observations.npz --instrument data/known.json --output output/run01 --generations 40 --local-nfev 100 --seed 2026102101" > command.txt
set +e
timeout --signal=TERM --kill-after=10s 3000 "$BASE/.venv_gpu_v2/bin/python" -u code/run_inverse_v2.py --observations data/observations.npz --instrument data/known.json --output output/run01 --generations 40 --local-nfev 100 --seed 2026102101
rc=$?
printf '%s\n' "$rc" > exit_code.txt
date -Ins > finished.txt
exit "$rc"
