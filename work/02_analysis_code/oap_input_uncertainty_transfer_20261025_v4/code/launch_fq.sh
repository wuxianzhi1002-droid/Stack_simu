#!/usr/bin/env bash
set -euo pipefail
run_id="${1:?usage: launch_fq.sh UNIQUE_RUN_ID}"
[[ "$run_id" =~ ^[A-Za-z0-9_]+$ ]]
root=/mnt/stack_simu_data/STACK_simu/oap_input_uncertainty_transfer_20261025_v1
base=/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5
baseline=/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1
data="$baseline/data"
logs="$root/output/attempts"
mkdir -p "$logs"
test ! -e "$logs/$run_id.stdout" && test ! -e "$logs/$run_id.receipt.json"
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || { echo "GPU_LOCK_BUSY" >&2; exit 73; }
test "$(findmnt -no UUID --target "$root")" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" = GPU-e0823ca1-4c06-76cf-2d5d-1ad040bd8a66
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
(cd "$root" && sha256sum -c code.sha256 > "$logs/$run_id.source_hashes.txt")
(cd "$root" && sha256sum -c task_code.sha256 > "$logs/$run_id.task_hashes.txt")
(cd "$base" && sha256sum -c environment_v2.sha256 > "$logs/$run_id.environment_hashes.txt")
site="$base/.venv_gpu_v2/lib/python3.10/site-packages"
export CLOUD_PROJECT_ROOT="$root" CLOUD_RUN_ID="$run_id" CUDA_VISIBLE_DEVICES=0
export PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export CUDA_PATH="$site/nvidia/cuda_runtime"
export LD_LIBRARY_PATH="$site/nvidia/cuda_runtime/lib:$site/nvidia/cuda_nvrtc/lib:$site/nvidia/cufft/lib:$site/nvidia/cublas/lib:$site/nvidia/cusolver/lib:$site/nvidia/cusparse/lib:$site/nvidia/nvjitlink/lib"
export CPLUS_INCLUDE_PATH="$site/nvidia/cuda_nvcc/include" CUPY_COMPILE_WITH_PTX=0 CUPY_CACHE_DIR="$root/cupy_cache"
started="$(date -Ins)"
set +e
timeout --signal=TERM --kill-after=10s 3500 "$base/.venv_gpu_v2/bin/python" -u "$root/code/run_gh7_fq.py" --data-root "$data" --baseline-root "$baseline" --output "$root/output" --max-seconds 3300 >"$logs/$run_id.stdout" 2>"$logs/$run_id.stderr"
rc=$?
set -e
finished="$(date -Ins)"
printf '{"run_id":"%s","started":"%s","finished":"%s","exit_code":%s,"host":"%s","gpu_uuid":"%s"}\n' "$run_id" "$started" "$finished" "$rc" "$(hostname)" "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" >"$logs/$run_id.receipt.json"
exit "$rc"
