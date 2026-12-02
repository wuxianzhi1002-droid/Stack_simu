#!/usr/bin/env bash
set -uo pipefail
root="$1"; mode="$2"; run="$3"; uuid="$4"
cd "$root"
mkdir -p logs
test ! -e "logs/$run.started" || exit 83
printf '%s\n' "$(date -Is) host=$(hostname) pid=$$ mode=$mode root=$root" > "logs/$run.started"
bash code/run_cloud_v3.sh "$root" "$mode" "$run" "$uuid" > "logs/$run.stdout" 2> "logs/$run.stderr"
rc=$?
printf '%s %s\n' "$rc" "$(date -Is)" > "logs/$run.exit"
exit "$rc"
