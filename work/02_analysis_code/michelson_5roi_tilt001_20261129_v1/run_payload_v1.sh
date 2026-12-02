#!/usr/bin/env bash
# Run only from the confirmed new host and the isolated, checksum-verified run root.
set -euo pipefail
export PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
cd "$PROJECT_ROOT"
code='work/02_analysis_code/michelson_5roi_gpu_20261125_v1'
export FTS_GPU_PYTHON="${FTS_GPU_PYTHON:?Set FTS_GPU_PYTHON to the absolute virtualenv python path on this host}"
[[ "$FTS_GPU_PYTHON" = /* && -x "$FTS_GPU_PYTHON" ]]
export CUDA_VISIBLE_DEVICES="${FTS_GPU_DEVICE:-0}"
[[ "$CUDA_VISIBLE_DEVICES" =~ ^[0-9]+$ ]]
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
site="$("$FTS_GPU_PYTHON" -c 'import sysconfig; print(sysconfig.get_path("platlib"))')"
for lib in "$site"/cufinufft "$site"/nvidia/*/lib; do
    [[ ! -d "$lib" ]] || export LD_LIBRARY_PATH="$lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
done

run() { local entry="$1"; shift; "$FTS_GPU_PYTHON" -B -u "$code/$entry" "$@"; }
verify() { sha256sum --quiet -c payload.sha256; }
case "${1:-}" in
    pilot)
        verify
        mkdir -p output logs
        exec 9>logs/full_run.lock
        flock -n 9
        if [[ ! -f output/new_instance_smoke_01/report.json ]]; then
            run gpu_numerics_new_instance_v1.py
        fi
        "$FTS_GPU_PYTHON" -c 'import json; assert json.load(open("output/new_instance_smoke_01/report.json"))["pass"]'
        for wave in 199 400 600; do
            run gpu_production_controller_v1.py --wavelength "$wave" --modes 0_0 2_2 4_4
        done
        "$FTS_GPU_PYTHON" -B -u ./audit_pilot_v1.py
        ;;
    production)
        verify
        test -s output/pilot_polarizations.json
        # The controller itself has a second, narrower lock for checkpoints.
        mkdir -p logs
        exec 9>logs/full_run.lock
        flock -n 9
        if [[ ! -f logs/gpu_fullband_production_01.exit ]]; then
            rc=0
            run gpu_production_controller_v1.py || rc=$?
            (set -o noclobber; printf '%s\n' "$rc" >logs/gpu_fullband_production_01.exit)
            (( rc == 0 ))
        fi
        [[ "$(cat logs/gpu_fullband_production_01.exit)" = 0 ]]
        run cpu_batch_aggregate_v1.py
        post='output/postproduction_dependency_01'
        dep_args=(--poll-seconds 60)
        if [[ -d "$post" ]]; then dep_args+=(--resume); fi
        run postproduction_dependency_v7.py "${dep_args[@]}"
        run export_raw_spectrum_gpu_v1.py --nodes output/aggregate_cpu_fullband_01 --output output/raw_spectrum_fullband_01
        run fullband_recovery_grid_4x8x_v1.py --nodes output/aggregate_cpu_fullband_01 --output "$post/grid_guard_4x8x_01" --boundary guard
        run guard_filon_correction_v1.py
        ;;
    *) printf 'Usage: bash %s {pilot|production}\n' "$0" >&2; exit 2 ;;
esac
