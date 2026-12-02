#!/usr/bin/env bash
set -u

PACKAGE=/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p4_v5
ENVROOT=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment
LOCK=/mnt/stack_simu_data/.stack_simu_gpu.lock
EXPECTED_MACHINE=0e62539d025cd1a765069ab2265665d0
EXPECTED_DISK=f6a39a1f-2c71-43c1-af42-23c865183f5d
EXPECTED_GPU=GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d
CASE_ID=$1
SEED=$2
OUT=$3
RECEIPT=$4
OBS=$5
REPORT=$6
CONT=$7

exec 9<"$LOCK" || exit 72
flock -n 9 || exit 73
[[ "$(cat /etc/machine-id)" == "$EXPECTED_MACHINE" ]] || exit 75
[[ "$(findmnt -n -o UUID /mnt/stack_simu_data)" == "$EXPECTED_DISK" ]] || exit 76
[[ "$(nvidia-smi --query-gpu=uuid --format=csv,noheader | head -n1)" == "$EXPECTED_GPU" ]] || exit 77
cd "$PACKAGE" || exit 74
printf '%s\n' "task_id=TASK_RECEIVER_ROI_INTEGRATION_20261027_01" "version=receiver_roi_integration_20261028_p4_v5" "case=$CASE_ID" "seed=$SEED" "pid=$$" "host=$(hostname)" "machine_id=$(cat /etc/machine-id)" "disk_uuid=$(findmnt -n -o UUID /mnt/stack_simu_data)" "gpu_uuid=$(nvidia-smi --query-gpu=uuid --format=csv,noheader | head -n1)" "started_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$RECEIPT/started.txt"
printf '%s\n' "python=$ENVROOT/bin/python $PACKAGE/code/run_receiver_p4.py --case-id $CASE_ID --seed $SEED --observation $OBS --spectrum-report $REPORT --continuation $CONT --output $OUT --soft-budget 3300" > "$RECEIPT/command.txt"
set +e
SITE="$ENVROOT/lib/python3.11/site-packages/nvidia"
LIBDIRS=()
for rel in cuda_runtime/lib cuda_nvrtc/lib cufft/lib cublas/lib cusolver/lib cusparse/lib nvjitlink/lib; do [[ ! -d "$SITE/$rel" ]] || LIBDIRS+=("$SITE/$rel"); done
export LD_LIBRARY_PATH="$(IFS=:; printf '%s' "${LIBDIRS[*]}")${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CUDA_PATH="$ENVROOT/lib/python3.11/site-packages/nvidia/cuda_runtime"
export CPLUS_INCLUDE_PATH="$SITE/cuda_nvcc/include${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
export PYTHONDONTWRITEBYTECODE=1 CUPY_COMPILE_WITH_PTX=0 CUPY_CACHE_DIR="$PACKAGE/results/run_20261028_01/cupy_cache" PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=0
mkdir -p "$CUPY_CACHE_DIR"
"$ENVROOT/bin/python" -c 'import sys,numpy,scipy,cupy; print(sys.version); print("numpy",numpy.__version__,"scipy",scipy.__version__,"cupy",cupy.__version__,"devices",cupy.cuda.runtime.getDeviceCount())' > "$RECEIPT/runtime_versions.txt" 2>&1 || { echo "runtime import preflight failed" >> "$RECEIPT/started.txt"; exit 78; }
"$ENVROOT/bin/python" -c 'import cupy as cp; x=cp.asarray([1.0,2.0,3.0],dtype=cp.float64); y=cp.sum(x*x); value=float(y.get()); print("cupy_nvrtc_smoke_sum_squares",value); assert value==14.0' > "$RECEIPT/cupy_smoke.txt" 2>&1 || { echo "CuPy NVRTC smoke failed" >> "$RECEIPT/started.txt"; exit 79; }
timeout --signal=TERM --kill-after=5s 3495s "$ENVROOT/bin/python" -u "$PACKAGE/code/run_receiver_p4.py" \
  --case-id "$CASE_ID" --seed "$SEED" --observation "$OBS" --spectrum-report "$REPORT" \
  --continuation "$CONT" --output "$OUT" --soft-budget 3300
RC=$?
set -e
printf '%s\n' "exit_code=$RC" "finished_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$RECEIPT/finished.txt"
exit "$RC"
