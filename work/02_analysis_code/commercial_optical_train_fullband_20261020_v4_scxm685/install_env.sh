#!/bin/bash
set -euo pipefail
ROOT=${1:?explicit new-account project root required}
test "$ROOT" = /data/run01/scxm685/commercial_optical_train_fullband_20261020_v4_scxm685
test "$(whoami)" = scxm685
cd "$ROOT"
test ! -e ENVIRONMENT_STARTED
date -Is > ENVIRONMENT_STARTED
set +u
source /etc/profile
set -u
module load miniforge3/25.11.0-1 cuda/12.8
python --version
sha256sum -c code.sha256
sha256sum -c offline_wheels.sha256
python -c 'import sys; assert sys.version_info[:2] == (3,12), sys.version'
TASK_TMP=$(mktemp -d /tmp/commercial-v4-env-XXXXXX)
export TMPDIR="$TASK_TMP"
python -m venv .venv_gpu
.venv_gpu/bin/python -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links linux_wheels_01 -r code/requirements_runtime.txt
.venv_gpu/bin/python -m pip check
.venv_gpu/bin/python -m pip freeze > environment.txt
.venv_gpu/bin/python -c 'import numpy,scipy,cupy,cufinufft,finufft; print("IMPORTS_ONLY",numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__,finufft.__version__)'
sha256sum code/requirements_runtime.txt environment.txt > environment.sha256
date -Is > ENVIRONMENT_READY
