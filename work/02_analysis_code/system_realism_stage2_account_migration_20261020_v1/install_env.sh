#!/usr/bin/env bash
# New independent environment on the new account's 300 GB run filesystem.
set -euo pipefail
test "$(id -un)" = scvk030
ROOT='@REMOTE@'
test -d /data/run01/scvk030
if test ! -e "$ROOT"; then mkdir "$ROOT"; fi
if test -f "$ROOT/ENVIRONMENT_READY"; then
    "$ROOT/environment/bin/python" -m pip freeze
    exit 0
fi
test ! -e "$ROOT/ENVIRONMENT_STARTED"
printf '%s\n' "$(date -Is)" > "$ROOT/ENVIRONMENT_STARTED"
set +u
source /etc/profile
module load miniforge/25.3.0-3
set -u
export CONDA_PKGS_DIRS="$ROOT/conda_packages"
export PIP_CACHE_DIR="$ROOT/pip_cache"
timeout 600s conda create --yes --prefix "$ROOT/environment" python=3.11 pip
timeout 500s "$ROOT/environment/bin/python" -m pip install --disable-pip-version-check --timeout 25 --retries 1 \
 numpy==1.26.4 scipy==1.17.1 finufft==2.5.1 cufinufft==2.5.1 cupy-cuda12x==13.6.0 \
 prysm==0.21.1 tmm==0.2.0 numba==0.68.0 pandas==2.3.3 matplotlib==3.11.1 threadpoolctl==3.7.0
"$ROOT/environment/bin/python" -m pip freeze > "$ROOT/environment.freeze.txt"
"$ROOT/environment/bin/python" -c 'import numpy,scipy,cupy,cufinufft,finufft,tmm,prysm,numba,pandas,matplotlib; print("IMPORTS_ONLY_OK", numpy.__version__, scipy.__version__, cupy.__version__, cufinufft.__version__)'
printf '%s\n' "$(date -Is)" > "$ROOT/ENVIRONMENT_READY"
cat "$ROOT/environment.freeze.txt"
