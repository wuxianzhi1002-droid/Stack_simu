#!/usr/bin/env bash
set -euo pipefail
run_id="${1:?usage: launch_gh9.sh UNIQUE_RUN_ID}"
[[ "$run_id" =~ ^[A-Za-z0-9_]+$ ]]
root=/mnt/stack_simu_data/STACK_simu/oap_input_uncertainty_transfer_20261025_v3; f0=/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1; gh7=/mnt/stack_simu_data/STACK_simu/oap_input_uncertainty_transfer_20261025_v1; base=/mnt/stack_simu_data/STACK_simu/commercial_optical_train_cloud_20261020_v5
logs="$root/output/attempts"; mkdir -p "$logs"
test ! -e "$logs/$run_id.stdout" && test ! -e "$logs/$run_id.receipt.json"
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || { echo GPU_LOCK_BUSY >&2; exit 73; }
test "$(findmnt -no UUID --target "$root")" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test "$(cat /etc/machine-id)" = 0e62539d025cd1a765069ab2265665d0
test "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" = GPU-3f0da1c6-ece1-6a02-7620-5f505adf84f8
test "$(nvidia-smi --query-gpu=name --format=csv,noheader)" = "NVIDIA GeForce RTX 4090"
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
timeout --signal=TERM --kill-after=10s 3500 "$base/.venv_gpu_v2/bin/python" -u "$root/code/run_gh9_fq.py" --data-root "/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data" --baseline-root "/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1" --gh7-root "/mnt/stack_simu_data/STACK_simu/oap_input_uncertainty_transfer_20261025_v1" --output "/mnt/stack_simu_data/STACK_simu/oap_input_uncertainty_transfer_20261025_v3/output" --max-seconds 3300 >"$logs/$run_id.stdout" 2>"$logs/$run_id.stderr"
rc="$?"
set -e
finished="$(date -Ins)"
printf '{"run_id":"%s","started":"%s","finished":"%s","exit_code":%s,"host":"%s","machine_id":"%s","gpu_uuid":"%s","gpu_name":"%s","data_disk_uuid":"%s"}\n' "$run_id" "$started" "$finished" "$rc" "$(hostname)" "$(cat /etc/machine-id)" "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" "$(nvidia-smi --query-gpu=name --format=csv,noheader)" "$(findmnt -no UUID --target "$root")" >"$logs/$run_id.receipt.json"
exit "$rc"
