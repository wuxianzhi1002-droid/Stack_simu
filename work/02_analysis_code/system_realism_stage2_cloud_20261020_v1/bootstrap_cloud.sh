#!/usr/bin/env bash
set -euo pipefail
ROOT=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1
cd "$ROOT"
test "$(findmnt -n -o SOURCE -T "$ROOT")" = /dev/vdb
test "$(id -un)" = ubuntu
test ! -e ENVIRONMENT_READY
(set -C; date -Is > ENVIRONMENT_STARTED)
trap 'rc=$?; printf "%s\\n" "$rc" > bootstrap.exit; date -Is > bootstrap.finished' EXIT
export MAMBA_ROOT_PREFIX="$ROOT/mamba_root" CONDA_PKGS_DIRS="$ROOT/conda_packages"
export TMPDIR="$ROOT/tmp" PIP_CACHE_DIR="$ROOT/pip_cache"
mkdir "$ROOT/tmp" "$ROOT/bootstrap" "$ROOT/pip_cache"
sha256sum -c transfer_hashes.sha256
python3 verify_and_unpack.py
tar -xjf micromamba.tar.bz2 -C "$ROOT/bootstrap" bin/micromamba
tar -xf python_packages.tar -C "$ROOT/bootstrap"
tar -xf wheels.tar -C "$ROOT/bootstrap"
timeout -k 10s 300s "$ROOT/bootstrap/bin/micromamba" create --yes --offline --prefix "$ROOT/environment" --file "$ROOT/python_explicit.txt"
PYTHON="$ROOT/environment/bin/python"
"$PYTHON" -m pip install --no-index --no-deps "$ROOT/setuptools-80.9.0-py3-none-any.whl"
timeout -k 10s 300s "$PYTHON" -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links "$ROOT/bootstrap/offline_v4/wheels" -r requirements.lock
timeout -k 10s 300s "$PYTHON" -m pip install --no-index --no-deps --no-cache-dir "$ROOT"/nvidia_*.whl
"$PYTHON" -m pip check
"$PYTHON" configure_cuda_layout.py
export CUDA_PATH="$ROOT/cuda12"
export LD_LIBRARY_PATH="$("$PYTHON" -c 'import json;print(json.load(open("cuda_layout.json"))["LD_LIBRARY_PATH"])'):$ROOT/environment/lib"
"$PYTHON" -m pip freeze > environment.freeze.txt
"$PYTHON" -c 'import sys,numpy,scipy,cupy,cufinufft,finufft,tmm,prysm,numba,pandas,matplotlib; print("IMPORTS_READY",sys.version,numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__)'
date -Is > ENVIRONMENT_READY
