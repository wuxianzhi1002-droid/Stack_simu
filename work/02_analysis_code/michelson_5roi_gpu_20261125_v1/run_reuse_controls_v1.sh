#!/bin/bash
set -euo pipefail
root="${PROJECT_ROOT:?}"
runner="$root/work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_reuse_audit_v1.sh"
for w in 400 600 200; do
 bash "$runner" --wavelength "$w" --jones-run "gpu_jones_smoke_${w}_01" --run "reuse_power_${w}_01" > "$root/logs/reuse_power_${w}_01.log" 2>&1
 echo 0 > "$root/logs/reuse_power_${w}_01.exit"
done
