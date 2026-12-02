#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1
cd "$ROOT"
test -f ENVIRONMENT_READY
test -f seed_verified.json
test "$(findmnt -n -o SOURCE -T "$ROOT")" = /dev/vdb
RUN=$1
test -n "$RUN"
test ! -e "run_$RUN.exit"
export PROJECT_ROOT="$ROOT/payload" CLOUD_RUN_ID="$RUN" CUDA_VISIBLE_DEVICES=0
export CUDA_PATH="$ROOT/cuda12"
export LD_LIBRARY_PATH="$(environment/bin/python -c 'import json;print(json.load(open("cuda_layout.json"))["LD_LIBRARY_PATH"])'):$ROOT/environment/lib"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
export TMPDIR="$ROOT/tmp" CUPY_CACHE_DIR="$ROOT/cupy_cache"
export PYTHONUNBUFFERED=1 PYTHONPATH="$ROOT"
trap 'rc=$?; printf "%s\\n" "$rc" > "run_$RUN.exit"; date -Is > "run_$RUN.finished"' EXIT
environment/bin/python -c 'import sys,platform,json; print(json.dumps(dict(python=sys.version,platform=platform.platform())))'
nvidia-smi
environment/bin/python cloud_entry.py
