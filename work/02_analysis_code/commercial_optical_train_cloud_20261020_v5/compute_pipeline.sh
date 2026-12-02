#!/usr/bin/env bash
set -euo pipefail
root="$1"; id="$2"; uuid="$3"
cd "$root"
test "${CLOUD_WORKFLOW_LOCKED:-}" = yes
sha256sum -c workflow.sha256
smoke="smoke_$id"; full="fullband_$id"
bash code/run_wrapper_v4.sh "$root" smoke "$smoke" "$uuid"
"$root/.venv_gpu_v2/bin/python" code/remote_verify_smoke.py --collection "$root" --job "$smoke" --output "$root/qualification.json"
bash code/run_wrapper_v4.sh "$root" finalize "$full" "$uuid"
