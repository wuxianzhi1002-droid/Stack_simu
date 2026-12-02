#!/bin/bash
set -euo pipefail
root="${PROJECT_ROOT:?}"
runner="$root/work/02_analysis_code/michelson_5roi_gpu_20261125_v1/run_mode_v1.sh"
for spec in '400 2_2 vector_fts_400_16mm_01 pilot_400_mode22_01 mode_400_22_01' '600 2_2 vector_fts_600_16mm_01 batch_gram_00600p000_2_2 mode_600_22_01' '600 0_0 vector_fts_600_16mm_01 batch_gram_00600p000_0_0 mode_600_00_01'; do
 read -r wavelength mode jones cpu run <<< "$spec"
 bash "$runner" --wavelength "$wavelength" --mode "$mode" --jones-run "$jones" --cpu-run "$cpu" --run "$run" > "$root/logs/$run.log" 2>&1
 echo "$?" > "$root/logs/$run.exit"
done
