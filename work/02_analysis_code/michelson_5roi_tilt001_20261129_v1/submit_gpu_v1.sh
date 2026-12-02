#!/usr/bin/env bash
# Execute over verified SSH after the persistent run and environment are provisioned.
set -euo pipefail
run="$1"
python="$2"
disk="$3"
phase="$4"
test "$(findmnt -n -o UUID -T "$run")" = "$disk"
test -x "$python"
case "$phase" in
    pilot) session='m5roi_tilt001_pilot_v1' ;;
    production)
        session='m5roi_tilt001_prod_v1'
        test "$(cat "$run/logs/payload_pilot.exit")" = 0
        test -s "$run/output/pilot_polarizations.json"
        ;;
    *) printf 'Expected pilot or production\n' >&2; exit 2 ;;
esac
if tmux has-session -t "=$session" 2>/dev/null; then
    printf 'The session %s already exists\n' "$session" >&2
    exit 1
fi
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
mkdir -p "$run/logs"
test ! -e "$run/logs/payload_$phase.log"
test ! -e "$run/logs/payload_$phase.exit"
printf -v command 'export FTS_GPU_PYTHON=%q; set -o noclobber; rc=0; bash run_payload_v1.sh %q >%q 2>&1 || rc=$?; printf "%%s\\n" "$rc" >%q; exit "$rc"' \
    "$python" "$phase" "logs/payload_$phase.log" "logs/payload_$phase.exit"
printf -v shell_command 'bash -lc %q' "$command"
tmux new-session -d -s "$session" -c "$run" "$shell_command"
printf '%s\t%s\n' "$session" "$run"
