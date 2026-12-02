#!/bin/bash
set -euo pipefail
root="${PROJECT_ROOT:?}"
runner="$root/work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_jones_v2.sh"
for w in 200 600; do
 bash "$runner" --wavelength "$w" --cpu-run "vector_fts_${w}_16mm_01" --run "gpu_jones_${w}_02" > "$root/logs/gpu_jones_${w}_02.log" 2>&1
 python3 -c "import json; d=json.load(open('$root/output/gpu_jones_${w}_02/report.json'))['comparison']; assert d['mask_disagreement_count']==0 and max(d['arm_a_relative_l2'],d['arm_b_relative_l2'])<1e-6"
 echo 0 > "$root/logs/gpu_jones_${w}_02.exit"
done
