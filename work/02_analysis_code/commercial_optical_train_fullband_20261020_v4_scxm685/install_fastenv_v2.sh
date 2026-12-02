#!/bin/bash
set -euo pipefail
ROOT=${1:?explicit root required}
test "$ROOT" = /data/run01/scxm685/commercial_optical_train_fullband_20261020_v4_scxm685
test "$(whoami)" = scxm685
cd "$ROOT"
test ! -e ENVIRONMENT_FAST_02_STARTED
date -Is > ENVIRONMENT_FAST_02_STARTED
sha256sum -c code.sha256
sha256sum -c fastenv_scripts_v2.sha256
sha256sum -c offline_wheels.sha256
set +u
source /etc/profile
set -u
module load miniforge3/25.11.0-1 cuda/12.8
TASK_TMP=$(mktemp -d /tmp/commercial-v4-fastenv-XXXXXX)
export TMPDIR="$TASK_TMP" PYTHONPYCACHEPREFIX="$TASK_TMP/pycache"
echo "LOCAL_DISK_ENVIRONMENT=$TASK_TMP/.venv_gpu"
python -m venv "$TASK_TMP/.venv_gpu"
"$TASK_TMP/.venv_gpu/bin/python" -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links "$ROOT/linux_wheels_01" -r code/requirements_runtime.txt
"$TASK_TMP/.venv_gpu/bin/python" -m pip check
"$TASK_TMP/.venv_gpu/bin/python" -m pip freeze > environment_fast_v2.txt
"$TASK_TMP/.venv_gpu/bin/python" -c 'import sys,numpy,scipy,cupy,cufinufft,finufft; print("IMPORTS_ONLY",sys.version,numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__,finufft.__version__)'
test ! -e environment_fast_v2.tar
tar -cf environment_fast_v2.tar -C "$TASK_TMP" .venv_gpu
CHECK_TMP=$(mktemp -d /tmp/commercial-v4-envcheck-XXXXXX)
tar -xf environment_fast_v2.tar -C "$CHECK_TMP"
"$CHECK_TMP/.venv_gpu/bin/python" -m pip check
"$CHECK_TMP/.venv_gpu/bin/python" -m pip freeze > environment_fast_v2_relocated.txt
cmp environment_fast_v2.txt environment_fast_v2_relocated.txt
"$CHECK_TMP/.venv_gpu/bin/python" -c 'import sys,numpy,scipy,cupy,cufinufft,finufft; print("RELOCATED_IMPORTS_ONLY",sys.executable,sys.prefix,numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__,finufft.__version__)'
sha256sum code/requirements_runtime.txt environment_fast_v2.txt environment_fast_v2.tar > environment_fast_v2.sha256
date -Is > ENVIRONMENT_FAST_02_READY
