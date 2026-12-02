#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3
RUN_ID="${1:?run id required}"
RUN="$ROOT/runs/$RUN_ID"
ENV=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment
EXPECTED_MACHINE=0e62539d025cd1a765069ab2265665d0
EXPECTED_DISK=f6a39a1f-2c71-43c1-af42-23c865183f5d
EXPECTED_GPU=GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d
[[ -x "$ENV/bin/python" && -d "$RUN" && ! -e "$RUN/batch_progress.json" ]]
[[ "$(cat /etc/machine-id)" == "$EXPECTED_MACHINE" ]]
[[ "$(findmnt -n -o UUID /mnt/stack_simu_data)" == "$EXPECTED_DISK" ]]
[[ "$(nvidia-smi --query-gpu=uuid --format=csv,noheader | head -n1)" == "$EXPECTED_GPU" ]]
printf 'hostname=%s\nmachine_id=%s\ndisk_uuid=%s\ngpu_uuid=%s\ngpu_model=%s\n' "$(hostname)" "$(cat /etc/machine-id)" "$EXPECTED_DISK" "$EXPECTED_GPU" "$(nvidia-smi --query-gpu=name --format=csv,noheader | head -n1)" > "$ROOT/remote_identity.txt"
cd "$ROOT"
sha256sum -c package.sha256 > "$RUN/package_sha_check.txt"
# Expose only CUDA libraries shipped in the already frozen environment.
SITE="$ENV/lib/python3.11/site-packages/nvidia"
LIBDIRS=()
for rel in cuda_runtime/lib cuda_nvrtc/lib cufft/lib cublas/lib cusolver/lib cusparse/lib nvjitlink/lib; do
  [[ ! -d "$SITE/$rel" ]] || LIBDIRS+=("$SITE/$rel")
done
export LD_LIBRARY_PATH="$(IFS=:; printf '%s' "${LIBDIRS[*]}")${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CUDA_PATH="$ENV/lib/python3.11/site-packages/nvidia/cuda_runtime"
export CPLUS_INCLUDE_PATH="$SITE/cuda_nvcc/include${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
export CUPY_COMPILE_WITH_PTX=0
export CUPY_CACHE_DIR="$RUN/cupy_cache"
mkdir -p "$CUPY_CACHE_DIR"
export PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
exec /usr/bin/timeout --signal=TERM --kill-after=20s 3500s /usr/bin/flock -n /mnt/stack_simu_data/.stack_simu_gpu.lock env CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=1 "$ENV/bin/python" -u "$ROOT/code/run_batch.py" --root "$ROOT" --run-dir "$RUN" --soft-budget 3300 --hard-limit 3500 --launch-reserve 300