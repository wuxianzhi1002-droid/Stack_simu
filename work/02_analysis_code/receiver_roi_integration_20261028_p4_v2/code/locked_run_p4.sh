#!/usr/bin/env bash
set -u

PACKAGE=/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p4_v2
ENVROOT=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment
LOCK=/mnt/stack_simu_data/.stack_simu_gpu.lock
CASE_ID=$1
SEED=$2
OUT=$3
RECEIPT=$4
OBS=$5
REPORT=$6
CONT=$7

exec 9<"$LOCK" || exit 72
flock -n 9 || exit 73
cd "$PACKAGE" || exit 74
printf '%s\n' "task_id=TASK_RECEIVER_ROI_INTEGRATION_20261027_01" "version=receiver_roi_integration_20261028_p4_v2" "case=$CASE_ID" "seed=$SEED" "pid=$$" "host=$(hostname)" "gpu_uuid=$(nvidia-smi --query-gpu=uuid --format=csv,noheader | head -n1)" "started_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$RECEIPT/started.txt"
printf '%s\n' "python=$ENVROOT/bin/python $PACKAGE/code/run_receiver_p4.py --case-id $CASE_ID --seed $SEED --observation $OBS --spectrum-report $REPORT --continuation $CONT --output $OUT --soft-budget 3300" > "$RECEIPT/command.txt"
set +e
timeout --signal=TERM --kill-after=5s 3495s "$ENVROOT/bin/python" "$PACKAGE/code/run_receiver_p4.py" \
  --case-id "$CASE_ID" --seed "$SEED" --observation "$OBS" --spectrum-report "$REPORT" \
  --continuation "$CONT" --output "$OUT" --soft-budget 3300
RC=$?
set -e
printf '%s\n' "exit_code=$RC" "finished_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$RECEIPT/finished.txt"
exit "$RC"
