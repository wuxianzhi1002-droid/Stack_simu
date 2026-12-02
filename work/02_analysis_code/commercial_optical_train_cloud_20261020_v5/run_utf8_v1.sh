#!/usr/bin/env bash
# Independent encoding-only bootstrap. Original frozen science/inputs remain unchanged.
set -euo pipefail
root="$1"; run="$2"; uuid="$3"
cd "$root"
sha256sum -c utf8_bootstrap_v1.sha256
export PYTHONUTF8=1 LANG=C.UTF-8 LC_ALL=C.UTF-8
"$root/.venv_gpu_v2/bin/python" -c 'import sys,locale; assert sys.flags.utf8_mode==1; print("UTF8_MODE",sys.flags.utf8_mode,locale.getpreferredencoding(False))'
bash code/run_wrapper_v3.sh "$root" finalize "$run" "$uuid"
