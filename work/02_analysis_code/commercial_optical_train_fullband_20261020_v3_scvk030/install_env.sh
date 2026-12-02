#!/bin/bash
set -euo pipefail
ROOT=${1:?explicit new-account project root required}
test "$ROOT" = /data/run01/scvk030/commercial_optical_train_fullband_20261020_v3_scvk030
cd "$ROOT"
test ! -e ENVIRONMENT_STARTED
date -Is > ENVIRONMENT_STARTED
set +u
source /etc/profile
set -u
module load miniforge/25.3.0-3 cuda/12.8
python --version
python -m venv .venv_gpu
export PIP_CACHE_DIR="$ROOT/pip_cache"
.venv_gpu/bin/python -m pip install --only-binary=:all: -r code/requirements_runtime.txt
.venv_gpu/bin/python -m pip freeze > environment.txt
.venv_gpu/bin/python -m pip check
.venv_gpu/bin/python -c 'import numpy,scipy,cupy,cufinufft,finufft; print("IMPORTS_ONLY",numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__,finufft.__version__)'
sha256sum code/requirements_runtime.txt environment.txt > environment.sha256
date -Is > ENVIRONMENT_READY
