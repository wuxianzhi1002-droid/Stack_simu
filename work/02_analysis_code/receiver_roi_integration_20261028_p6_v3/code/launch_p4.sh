#!/usr/bin/env bash
set -euo pipefail

PACKAGE=/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v3
DATA=/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01
RESULTS="$PACKAGE/results/run_20261028_04"
CASE_ID=${1:?case id required}
SEED=${2:?registered seed required}
case "$CASE_ID" in A_D47|B0|A_Yp) ;; *) echo "unauthorized case: $CASE_ID" >&2; exit 64;; esac
case "$SEED" in 2026102601|2026102602) ;; *) echo "unauthorized seed: $SEED" >&2; exit 64;; esac
EXPECTED_MACHINE=0e62539d025cd1a765069ab2265665d0
EXPECTED_DISK=f6a39a1f-2c71-43c1-af42-23c865183f5d
EXPECTED_GPU=GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d
[[ "$(cat /etc/machine-id)" == "$EXPECTED_MACHINE" ]] || { echo "machine identity mismatch" >&2; exit 65; }
[[ "$(findmnt -n -o UUID /mnt/stack_simu_data)" == "$EXPECTED_DISK" ]] || { echo "persistent disk identity mismatch" >&2; exit 65; }
[[ "$(nvidia-smi --query-gpu=uuid --format=csv,noheader | head -n1)" == "$EXPECTED_GPU" ]] || { echo "GPU identity mismatch" >&2; exit 65; }

mkdir -p "$RESULTS/receipts"
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
RECEIPT="$RESULTS/receipts/${CASE_ID}_seed_${SEED}_${STAMP}_$$"
OUT="$RESULTS/cases/$CASE_ID/seed_$SEED"
mkdir -p "$RECEIPT" "$OUT"
ENVROOT=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment
OBS_REL=$("$ENVROOT/bin/python" -c 'import json,sys; p=json.load(open(sys.argv[1])); print(p["cases"][sys.argv[2]]["cloud"]["observation"])' "$PACKAGE/p4_cases.json" "$CASE_ID")
REPORT_REL=$("$ENVROOT/bin/python" -c 'import json,sys; p=json.load(open(sys.argv[1])); print(p["cases"][sys.argv[2]]["cloud"]["report"])' "$PACKAGE/p4_cases.json" "$CASE_ID")
CONT_REL=$("$ENVROOT/bin/python" -c 'import json,sys; p=json.load(open(sys.argv[1])); print(p["cases"][sys.argv[2]]["cloud"]["continuation"])' "$PACKAGE/p4_cases.json" "$CASE_ID")
OBS="$DATA/$OBS_REL"
REPORT="$DATA/$REPORT_REL"
CONT="$DATA/$CONT_REL"
for file in "$OBS" "$REPORT" "$CONT"; do
  test -s "$file" || { echo "missing P3 input: $file" >&2; exit 66; }
done
sha256sum "$OBS" "$REPORT" "$CONT" > "$RECEIPT/p3_input_sha256.txt"
nohup bash "$PACKAGE/code/locked_run_p4.sh" "$CASE_ID" "$SEED" "$OUT" "$RECEIPT" \
  "$OBS" "$REPORT" "$CONT" > "$RECEIPT/stdout.log" 2>&1 < /dev/null &
PID=$!
printf '%s\n' "$PID" > "$RECEIPT/launcher.pid"
printf '%s\n' "task_id=TASK_RECEIVER_ROI_INTEGRATION_20261027_01" "case=$CASE_ID" "seed=$SEED" \
  "version=receiver_roi_integration_20261028_p6_v3" "package=$PACKAGE" "output=$OUT" "receipt=$RECEIPT" "pid=$PID" > "$RECEIPT/receipt.txt"
echo "$PID $RECEIPT $OUT"
