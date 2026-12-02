#!/bin/bash
set -euo pipefail
root="${PROJECT_ROOT:?}"
runner="$root/work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_q_support_v2.sh"
for w in 400 600; do
 bash "$runner" --wavelength "$w" --rf-run "rf_${w}_mode00_01" --jones-run "gpu_qwide_jones_${w}_01" --run "q_support_${w}_01" > "$root/logs/q_support_${w}_01.log" 2>&1
 echo 0 > "$root/logs/q_support_${w}_01.exit"
done
