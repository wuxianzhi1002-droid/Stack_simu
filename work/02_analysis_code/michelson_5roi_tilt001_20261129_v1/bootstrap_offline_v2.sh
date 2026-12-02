#!/usr/bin/env bash
set -euo pipefail
umask 027
root="$1"
wheels="$2"
mkdir "$root"
exec > >(tee "$root/install.log") 2>&1
(cd "$wheels"; sha256sum --quiet -c wheels.sha256)
python3 -m venv --without-pip "$root/venv"
bootstrap="$wheels/pip-25.3-py3-none-any.whl"
PYTHONPATH="$bootstrap" "$root/venv/bin/python" -m pip install --no-cache-dir --no-index "$bootstrap"
"$root/venv/bin/python" -m pip install --no-index --find-links "$wheels" --no-cache-dir --only-binary=:all: -r "$wheels/requirements_cuda124_v1.txt"
"$root/venv/bin/python" -m pip check
"$root/venv/bin/python" -m pip freeze > "$root/freeze.txt"
