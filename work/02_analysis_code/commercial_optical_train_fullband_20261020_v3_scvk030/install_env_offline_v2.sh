#!/bin/bash
set -euo pipefail
ROOT=${1:?new-account project root required}
test "$ROOT" = /data/run01/scvk030/commercial_optical_train_fullband_20261020_v3_scvk030
test "$(whoami)" = scvk030
cd "$ROOT"
test ! -e ENVIRONMENT_02_STARTED
date -Is > ENVIRONMENT_02_STARTED
set +u
source /etc/profile
set -u
module load miniforge/25.3.0-3 cuda/12.8
sha256sum -c offline_wheels.sha256
python -m venv .venv_gpu_offline_v2
.venv_gpu_offline_v2/bin/python -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links linux_wheels_01 -r code/requirements_runtime.txt
.venv_gpu_offline_v2/bin/python -m pip freeze > environment_02.txt
.venv_gpu_offline_v2/bin/python -m pip check
.venv_gpu_offline_v2/bin/python -c 'import numpy,scipy,cupy,cufinufft,finufft; print("IMPORTS_ONLY",numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__,finufft.__version__)'
sha256sum code/requirements_runtime.txt environment_02.txt > environment_02.sha256
date -Is > ENVIRONMENT_02_READY
