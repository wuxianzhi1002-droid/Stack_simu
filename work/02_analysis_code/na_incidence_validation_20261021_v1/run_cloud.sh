#!/usr/bin/env bash
set -euo pipefail
cd /mnt/stack_simu_data/na_incidence_validation_20261021_v1
OLD=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1
trap 'rc=$?; printf "%s\n" "$rc" > run.exit; date -Is > run.finished' EXIT
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || { echo 'GPU_SHARED_LOCK_BUSY'; exit 73; }
test "$(findmnt -no UUID -T .)" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" = GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
export CUDA_VISIBLE_DEVICES=0 CUDA_PATH="$OLD/cuda12"
export LD_LIBRARY_PATH="$("$OLD/environment/bin/python" -c 'import json;print(json.load(open("/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/cuda_layout.json"))["LD_LIBRARY_PATH"])'):$OLD/environment/lib"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
export TMPDIR="$OLD/tmp" CUPY_CACHE_DIR="$OLD/cupy_cache" PYTHONUNBUFFERED=1
date -Is
nvidia-smi
timeout --signal=TERM --kill-after=10s 3540s "$OLD/environment/bin/python" run.py
