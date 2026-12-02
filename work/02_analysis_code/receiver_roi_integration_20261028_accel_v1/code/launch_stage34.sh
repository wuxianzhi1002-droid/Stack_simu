#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RUN_ID=run_20261027_01
RUN="$ROOT/runs/$RUN_ID"
OUT="$RUN/output"
BLOCK="${1:?block id required}"
STAGE="${2:?stage required}"
CASE_ID="${3:-}"
[[ "$BLOCK" =~ ^block_[0-9]{2}$ ]]
[[ "$STAGE" == smoke || "$STAGE" == calibration || "$STAGE" == spectrum || "$STAGE" == compare ]]
[[ "$STAGE" != spectrum || "$CASE_ID" =~ ^(A[0-9A-Za-z_]*|B[01])$ ]]
ENV=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment
EXPECTED_MACHINE=0e62539d025cd1a765069ab2265665d0
EXPECTED_DISK=f6a39a1f-2c71-43c1-af42-23c865183f5d
EXPECTED_GPU=GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d
[[ -x "$ENV/bin/python" ]]
[[ "$(cat /etc/machine-id)" == "$EXPECTED_MACHINE" ]]
[[ "$(findmnt -n -o UUID /mnt/stack_simu_data)" == "$EXPECTED_DISK" ]]
[[ "$(nvidia-smi --query-gpu=uuid --format=csv,noheader | head -n1)" == "$EXPECTED_GPU" ]]
mkdir -p "$RUN" "$OUT"
BDIR="$RUN/$BLOCK"
mkdir "$BDIR"
cd "$ROOT"
sha256sum -c receiver_package.sha256 > "$BDIR/package_sha_check.txt"
SITE="$ENV/lib/python3.11/site-packages/nvidia"
LIBDIRS=()
for rel in cuda_runtime/lib cuda_nvrtc/lib cufft/lib cublas/lib cusolver/lib cusparse/lib nvjitlink/lib; do [[ ! -d "$SITE/$rel" ]] || LIBDIRS+=("$SITE/$rel"); done
export LD_LIBRARY_PATH="$(IFS=:; printf '%s' "${LIBDIRS[*]}")${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CUDA_PATH="$ENV/lib/python3.11/site-packages/nvidia/cuda_runtime"
export CPLUS_INCLUDE_PATH="$SITE/cuda_nvcc/include${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
export PYTHONDONTWRITEBYTECODE=1 CUPY_COMPILE_WITH_PTX=0 CUPY_CACHE_DIR="$RUN/cupy_cache" PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export CLOUD_PROJECT_ROOT="$ROOT" CLOUD_RUN_ID="$RUN_ID" TILT_NATIVE_DATA=/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data CUDA_VISIBLE_DEVICES=0
mkdir -p "$CUPY_CACHE_DIR"
exec 9>/mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || { echo 'shared GPU lock busy' > "$BDIR/launcher.lock_error"; exit 73; }
printf '%s\n' "$(date -Ins)" > "$BDIR/launcher.started"
printf 'machine_id=%s\ndisk_uuid=%s\ngpu_uuid=%s\ngpu_name=%s\n' "$(cat /etc/machine-id)" "$EXPECTED_DISK" "$EXPECTED_GPU" "$(nvidia-smi --query-gpu=name --format=csv,noheader | head -n1)" > "$BDIR/remote_identity.txt"
$ENV/bin/python -c 'import sys,numpy,scipy,cupy,finufft,cufinufft; print(sys.version); print("numpy",numpy.__version__,"scipy",scipy.__version__,"cupy",cupy.__version__,"finufft",finufft.__version__,"cufinufft",cufinufft.__version__)' > "$BDIR/runtime_versions.txt"
set +e
ARGS=(--root "$ROOT" --run-dir "$OUT" --block-dir "$BDIR" --stage "$STAGE" --soft-budget 3300)
[[ -z "$CASE_ID" ]] || ARGS+=(--case-id "$CASE_ID")
/usr/bin/timeout --signal=TERM --kill-after=5s 3495s "$ENV/bin/python" -u "$ROOT/code/run_stage34.py" "${ARGS[@]}" > "$BDIR/console.stdout" 2> "$BDIR/console.stderr"
rc=$?
printf '%s\n' "$rc" > "$BDIR/launcher.exit_code"
printf '%s\n' "$(date -Ins)" > "$BDIR/launcher.finished"
exit "$rc"
