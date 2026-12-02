#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/stack_simu_data/STACK_simu/oap_tilt_default_20261026_v2
RUN_ID="${1:?run id required}"
BLOCK="${2:?block index required}"
[[ "$BLOCK" == 01 || "$BLOCK" == 02 ]] || exit 64
RUN="$ROOT/runs/$RUN_ID"
BDIR="$RUN/block_$BLOCK"
ENV=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment
NATIVE=/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data
EXPECTED_MACHINE=0e62539d025cd1a765069ab2265665d0
EXPECTED_DISK=f6a39a1f-2c71-43c1-af42-23c865183f5d
EXPECTED_GPU=GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d
[[ -x "$ENV/bin/python" && -d "$RUN" && -d "$BDIR" && -d "$NATIVE" ]]
[[ "$(cat /etc/machine-id)" == "$EXPECTED_MACHINE" ]]
[[ "$(findmnt -n -o UUID /mnt/stack_simu_data)" == "$EXPECTED_DISK" ]]
[[ "$(nvidia-smi --query-gpu=uuid --format=csv,noheader | head -n1)" == "$EXPECTED_GPU" ]]
[[ ! -e "$BDIR/launcher.started" && ! -e "$BDIR/launcher.exit_code" ]]
if [[ "$BLOCK" == 02 ]]; then
  [[ -f "$RUN/block_01/launcher.exit_code" && "$(cat "$RUN/block_01/launcher.exit_code")" == "75" ]]
  [[ -f "$RUN/output/continuation.json" ]]
  "$ENV/bin/python" -c 'import json,sys; s=json.load(open(sys.argv[1]))["status"]; sys.exit(0 if s in ("paused_soft_budget","paused_soft_budget_inverse") else 1)' "$RUN/output/continuation.json"
fi
cd "$ROOT"
sha256sum -c package.sha256 > "$BDIR/package_sha_check.txt"
SITE="$ENV/lib/python3.11/site-packages/nvidia"
LIBDIRS=()
for rel in cuda_runtime/lib cuda_nvrtc/lib cufft/lib cublas/lib cusolver/lib cusparse/lib nvjitlink/lib; do
  [[ ! -d "$SITE/$rel" ]] || LIBDIRS+=("$SITE/$rel")
done
export LD_LIBRARY_PATH="$(IFS=:; printf '%s' "${LIBDIRS[*]}")${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CUDA_PATH="$ENV/lib/python3.11/site-packages/nvidia/cuda_runtime"
export CPLUS_INCLUDE_PATH="$SITE/cuda_nvcc/include${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
export CUPY_COMPILE_WITH_PTX=0 CUPY_CACHE_DIR="$RUN/cupy_cache"
export PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export CLOUD_PROJECT_ROOT="$ROOT" CLOUD_RUN_ID="$RUN_ID" TILT_NATIVE_DATA="$NATIVE" CUDA_VISIBLE_DEVICES=0
mkdir -p "$CUPY_CACHE_DIR"
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || { echo 'shared GPU lock busy' > "$BDIR/launcher.lock_error"; exit 73; }
printf '%s\n' "$(date -Ins)" > "$BDIR/launcher.started"
printf 'machine_id=%s\ndisk_uuid=%s\ngpu_uuid=%s\ngpu_name=%s\n' "$(cat /etc/machine-id)" "$EXPECTED_DISK" "$EXPECTED_GPU" "$(nvidia-smi --query-gpu=name --format=csv,noheader | head -n1)" > "$BDIR/remote_identity.txt"
$ENV/bin/python -c 'import sys,numpy,scipy,cupy,finufft,cufinufft; print(sys.version); print("numpy",numpy.__version__,"scipy",scipy.__version__,"cupy",cupy.__version__,"finufft",finufft.__version__,"cufinufft",cufinufft.__version__)' > "$BDIR/runtime_versions.txt"
set +e
/usr/bin/timeout --signal=TERM --kill-after=20s 3500s "$ENV/bin/python" -u "$ROOT/code/cloud_worker_tilt.py" --root "$ROOT" --run-dir "$RUN" --block-dir "$BDIR" --block-index "${BLOCK#0}" --soft-budget 3300 > "$BDIR/console.stdout" 2> "$BDIR/console.stderr"
rc=$?
printf '%s\n' "$rc" > "$BDIR/launcher.exit_code"
printf '%s\n' "$(date -Ins)" > "$BDIR/launcher.finished"
exit "$rc"
