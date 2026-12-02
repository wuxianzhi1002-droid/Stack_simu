set -euo pipefail
test "$(id -un)" = scxm685
ROOT='@ROOT@'
cd "$ROOT"
test ! -f ENVIRONMENT_READY
test ! -e NODE_ENVIRONMENT_V3_STARTED
test ! -e environment
if test -d /proc/3045680; then
 test "$(ps -p 3045680 -o user= | xargs)" = scxm685
 command=$(tr '\0' ' ' < /proc/3045680/cmdline)
 printf 'EXACT_STALLED_INSTALLER %s\n' "$command"
 case "$command" in
  *"conda create --yes --offline --prefix $ROOT/environment --file python_packages/explicit.txt"*) kill -KILL 3045680;;
  *) printf 'PID identity changed; stop investigation\n'; exit 23;;
 esac
fi
sleep 1
if pgrep -u scxm685 -af 'conda create.*system_realism_stage2_scxm685_migration_20261020_v1/environment'; then exit 24; fi
printf '%s\n' "$(date -Is)" > NODE_ENVIRONMENT_V3_STARTED
test "$(df -P /tmp | awk 'NR==2 {print $4}')" -gt 5242880
TASK_TEMP=$(mktemp -d /tmp/scxm685_stage2_env_v3_XXXXXX)
printf '%s\n' "$TASK_TEMP" > node_environment_build_location.txt
printf '%s  node_fix_v3.tar\n' '@FIX_SHA@' | sha256sum -c -
printf '%s  wheels_node_v3.tar\n' '@WHEELS_SHA@' | sha256sum -c -
printf '%s  python_packages.tar\n' '@PYTHON_SHA@' | sha256sum -c -
tar -xf node_fix_v3.tar -C "$TASK_TEMP"
tar -xf wheels_node_v3.tar -C "$TASK_TEMP"
tar -xf python_packages.tar -C "$TASK_TEMP"
sed "s|@TEMP@|$TASK_TEMP|g" "$TASK_TEMP/node_fix/explicit_template.txt" > "$TASK_TEMP/explicit.txt"
set +u
source /etc/profile
module load miniforge3/25.11.0-1
module load cuda/12.8
set -u
export TMPDIR="$TASK_TEMP" CONDA_PKGS_DIRS="$TASK_TEMP/conda_packages" PIP_CACHE_DIR="$TASK_TEMP/pip_cache"
timeout -k 10s 300s conda create --yes --offline --prefix "$TASK_TEMP/environment" --file "$TASK_TEMP/explicit.txt"
PYTHON="$TASK_TEMP/environment/bin/python"
"$PYTHON" -m pip install --no-index --no-deps "$TASK_TEMP/node_fix/@SETUPTOOLS_WHEEL@"
timeout -k 10s 300s "$PYTHON" -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links "$TASK_TEMP/offline_v4/wheels" -r "$TASK_TEMP/node_fix/requirements.lock"
"$PYTHON" -m pip install --no-index --no-deps "$TASK_TEMP/node_fix/@PACK_WHEEL@"
"$PYTHON" -m pip check
"$PYTHON" -c 'import pkg_resources,numpy,scipy,cupy,cufinufft,finufft,tmm,prysm,numba,pandas,matplotlib; print("IMPORTS_ONLY_OK",numpy.__version__,scipy.__version__,cupy.__version__,cufinufft.__version__)'
"$PYTHON" -m pip freeze > "$ROOT/environment_node_v3.freeze.txt"
timeout -k 10s 240s "$TASK_TEMP/environment/bin/conda-pack" -p "$TASK_TEMP/environment" -o "$ROOT/environment_node_v3.tar.gz"
cd "$ROOT"
sha256sum environment_node_v3.tar.gz > environment_node_v3.sha256
printf '%s\n' "$(date -Is)" > ENVIRONMENT_READY
cat environment_node_v3.sha256 environment_node_v3.freeze.txt
