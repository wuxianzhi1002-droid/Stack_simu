#!/usr/bin/env bash
set -euo pipefail
umask 027
root="$1"
mkdir -p "$(dirname "$root")"
mkdir "$root"
exec > >(tee "$root/install.log") 2>&1
python3 -m venv --without-pip "$root/venv"
"$root/venv/bin/python" - "$root" <<'PYTHON'
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import urlopen

directory = Path(sys.argv[1])
with urlopen("https://pypi.org/pypi/pip/25.3/json", timeout=30) as response:
    manifest = json.load(response)
spec = next(item for item in manifest["urls"] if item["filename"] == "pip-25.3-py3-none-any.whl")
with urlopen(spec["url"], timeout=30) as response:
    data = response.read()
if hashlib.sha256(data).hexdigest() != spec["digests"]["sha256"]:
    raise ValueError("pip wheel SHA-256 mismatch")
(directory / spec["filename"]).write_bytes(data)
(directory / "pip-wheel.json").write_text(json.dumps(spec, indent=2))
PYTHON
PYTHONPATH="$root/pip-25.3-py3-none-any.whl" "$root/venv/bin/python" -m pip install --no-cache-dir --no-index "$root/pip-25.3-py3-none-any.whl"
"$root/venv/bin/python" -m pip install --no-cache-dir --only-binary=:all: \
    numpy==1.26.4 scipy==1.13.1 cupy-cuda12x==13.6.0 cufinufft==2.5.1 \
    nvidia-cuda-runtime-cu12==12.4.127 nvidia-cuda-nvrtc-cu12==12.4.127 \
    nvidia-cufft-cu12==11.2.1.3 nvidia-cublas-cu12==12.4.5.8 \
    nvidia-cusolver-cu12==11.6.1.9 nvidia-cusparse-cu12==12.3.1.170 \
    nvidia-nvjitlink-cu12==12.4.127
"$root/venv/bin/python" -m pip check
"$root/venv/bin/python" -m pip freeze > "$root/freeze.txt"
