#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v2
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
exec /usr/bin/timeout --signal=TERM --kill-after=20s 3500s /usr/bin/flock -n /mnt/stack_simu_data/.stack_simu_gpu.lock env CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=1 "$ENV/bin/python" -u "$ROOT/code/run_batch.py" --root "$ROOT" --run-dir "$RUN" --soft-budget 3300 --hard-limit 3500 --launch-reserve 300