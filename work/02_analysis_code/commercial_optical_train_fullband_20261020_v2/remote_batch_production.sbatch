#!/bin/bash
#SBATCH --job-name=commercial-fullband-v1
#SBATCH --gres=gpu:1
#SBATCH --time=01:00:00
#SBATCH --output=production_%j.out
#SBATCH --error=production_%j.err
set -euo pipefail
echo "job=$SLURM_JOB_ID host=$(hostname) cwd=$PWD submit=$SLURM_SUBMIT_DIR bash=$BASH_VERSION input=${INPUT_MANIFEST:?}"
cd "${SLURM_SUBMIT_DIR:?}"
export PROJECT_ROOT="$PWD"
mkdir -p output/job_${SLURM_JOB_ID}
sha256sum -c code.sha256
sha256sum -c "${INPUT_CHECKSUMS:?}"
BASEPY=/data/home/scxl838/.conda/envs/tmm5090/bin/python
"$BASEPY" code/device_probe.py --mode metadata --output "output/job_${SLURM_JOB_ID}/device_before_profile.json"
set +u
source /etc/profile
set -u
module load cuda/12.8
"$BASEPY" code/device_probe.py --mode gpu --output "output/job_${SLURM_JOB_ID}/device_after_module.json"
TASK_TMP=$(mktemp -d "/tmp/commercial-fullband-${SLURM_JOB_ID}-XXXXXX")
export TMPDIR="$TASK_TMP" CUPY_CACHE_DIR="$TASK_TMP/cupy" CUDA_CACHE_PATH="$TASK_TMP/cuda"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
"$BASEPY" -m venv --system-site-packages "$TASK_TMP/env"
PYTHON="$TASK_TMP/env/bin/python"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links /vast/scxl838/multi_roi_gpu_20261010_v01/wheels -r /data/run01/scxl838/system_realism_stage01_20261017_v2/frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010/requirements_gpu.txt
"$PYTHON" -m pip freeze > "output/job_${SLURM_JOB_ID}/environment.txt"
"$PYTHON" code/device_probe.py --mode gpu --output "output/job_${SLURM_JOB_ID}/device_venv.json"
"$PYTHON" -u code/gpu_batch.py --data data --inputs "$INPUT_MANIFEST" --output output --budget-seconds 3180
if [[ "${FINALIZE:-0}" == 1 ]]; then
    "$PYTHON" -u code/gpu_finalize.py --data data --inputs "$FINAL_INPUT_MANIFEST" --output output
fi
