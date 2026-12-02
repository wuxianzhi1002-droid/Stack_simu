#!/usr/bin/env bash
set -uo pipefail
root="$1"; id="$2"; uuid="$3"; existing_pid="$4"
cd "$root"
mkdir -p workflows
test ! -e "workflows/$id.started" || exit 83
date -Is > "workflows/$id.started"
echo "WAITING_FOR_EXISTING_GPU pid=$existing_pid" > "workflows/$id.state"
deadline=$(( $(date +%s) + 3600 ))
exec 9> /mnt/stack_simu_data/.stack_simu_gpu.lock
while true; do
    if test "$(date +%s)" -ge "$deadline"; then
        echo WAIT_TIMEOUT > "workflows/$id.state"
        echo 124 > "workflows/$id.exit"
        exit 124
    fi
    # Wait for the existing supervisor, not momentary gaps between its child cases.
    if test ! -d "/proc/$existing_pid" && test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"; then
        if flock -n 9; then
            if test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"; then break; fi
            flock -u 9
        fi
    fi
    sleep 30
done
export CLOUD_WORKFLOW_LOCKED=yes
echo COMPUTING_SMOKE_THEN_FULLBAND > "workflows/$id.state"
date -Is > "workflows/$id.compute_started"
timeout --signal=TERM --kill-after=10s 3600 bash code/compute_pipeline.sh "$root" "$id" "$uuid" > "workflows/$id.stdout" 2> "workflows/$id.stderr"
rc=$?
printf '%s %s\n' "$rc" "$(date -Is)" > "workflows/$id.exit"
if test "$rc" = 0; then echo COMPLETED > "workflows/$id.state"; else echo FAILED_RETAIN_ARTIFACTS > "workflows/$id.state"; fi
exit "$rc"
