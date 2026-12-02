#!/usr/bin/env bash
set -euo pipefail
root="$1"; mode="$2"; run="$3"; uuid="$4"
cd "$root"
export CLOUD_PROJECT_ROOT="$root" CLOUD_RUN_ID="$run" CLOUD_DATA_UUID="$uuid"
export CUDA_VISIBLE_DEVICES=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
test "$(findmnt -no UUID --target "$root")" = "$uuid"
sha256sum -c code.sha256
sha256sum -c operations_v2.sha256
sha256sum -c inputs.sha256
sha256sum -c environment_v2.sha256
exec 9> /mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9 || { echo 'Another cooperating cloud GPU task is active'; exit 81; }
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" || exit 84
site="$root/.venv_gpu_v2/lib/python3.10/site-packages"
export CUDA_PATH="$site/nvidia/cuda_runtime"
export LD_LIBRARY_PATH="$site/nvidia/cuda_runtime/lib:$site/nvidia/cuda_nvrtc/lib:$site/nvidia/cufft/lib:$site/nvidia/cublas/lib:$site/nvidia/cusolver/lib:$site/nvidia/cusparse/lib:$site/nvidia/nvjitlink/lib:${LD_LIBRARY_PATH:-}"
export CUPY_CACHE_DIR="$root/cupy_cache_v2"
export CUPY_COMPILE_WITH_PTX=0
export CPLUS_INCLUDE_PATH="$site/nvidia/cuda_nvcc/include:${CPLUS_INCLUDE_PATH:-}"
python="$root/.venv_gpu_v2/bin/python"
mkdir -p "$root/output"
date -Is
"$python" code/device_probe_cloud.py
"$python" -m pip freeze > "output/job_$run/environment.txt"
case "$mode" in
 smoke) timeout --signal=TERM 3600 "$python" -u code/cloud_smoke.py --data data/smoke --output "output/job_$run" ;;
 finalize) test -f qualification.json; "$python" -c 'import json; assert json.load(open("qualification.json"))["pass"]'; timeout --signal=TERM 3600 "$python" -u code/cloud_finalize.py --data data/full --inputs data/full/inputs_initial_01.json --output output ;;
 *) exit 82 ;;
esac
date -Is
