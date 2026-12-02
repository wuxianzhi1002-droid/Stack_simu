#!/usr/bin/env bash
set -euo pipefail
job="$1"
root=/mnt/stack_simu_data/STACK_simu/web_oap8769_20261021_v2
base=/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5
cd "$root"
date -Ins > "$job/started.txt"
rc=1
finish() { printf '%s\n' "$rc" > "$job/exit_code.txt"; date -Ins > "$job/finished.txt"; }
trap finish EXIT
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
deadline=$((SECONDS+3300))
while true; do
  if flock -n 9; then
    if test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"; then break; fi
    flock -u 9
  fi
  if test -f "$job/cancel.request"; then rc=130; exit "$rc"; fi
  if (( SECONDS >= deadline )); then rc=124; exit "$rc"; fi
  sleep 1
done
test "$(findmnt -no UUID --target "$root")" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" = GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
sha256sum -c code.sha256 > "$job/source_verification.log"
export CLOUD_PROJECT_ROOT="$root" CLOUD_RUN_ID="${job##*/}" CUDA_VISIBLE_DEVICES=0
export PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
site="$base/.venv_gpu_v2/lib/python3.10/site-packages"
export CUDA_PATH="$site/nvidia/cuda_runtime"
export LD_LIBRARY_PATH="$site/nvidia/cuda_runtime/lib:$site/nvidia/cuda_nvrtc/lib:$site/nvidia/cufft/lib:$site/nvidia/cublas/lib:$site/nvidia/cusolver/lib:$site/nvidia/cusparse/lib:$site/nvidia/nvjitlink/lib"
export CPLUS_INCLUDE_PATH="$site/nvidia/cuda_nvcc/include" CUPY_COMPILE_WITH_PTX=0 CUPY_CACHE_DIR="$root/cupy_cache"
date -Ins > "$job/gpu_started.txt"
remaining=$((3500-SECONDS)); if ((remaining<=0)); then rc=124; exit "$rc"; fi
set +e
timeout --signal=TERM --kill-after=10s "$remaining" "$base/.venv_gpu_v2/bin/python" -u code/remote_run.py --job "$job" > "$job/stdout.log" 2> "$job/stderr.log"
rc=$?
exit "$rc"
