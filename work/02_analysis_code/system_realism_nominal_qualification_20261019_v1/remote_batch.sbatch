#!/bin/bash
#SBATCH --job-name=realism-nominal-q-v1
#SBATCH --gres=gpu:1
#SBATCH --time=01:00:00
#SBATCH --output=realism01_%j.out
#SBATCH --error=realism01_%j.err
set -euo pipefail
echo "job=$SLURM_JOB_ID host=$(hostname) pwd=$PWD submit=$SLURM_SUBMIT_DIR bash=$BASH_VERSION"
cd "${SLURM_SUBMIT_DIR:?}"
export PROJECT_ROOT="$PWD"
mkdir -p "$PROJECT_ROOT/output"
echo "compute-node durable storage probe" > "$PROJECT_ROOT/output/storage_probe_${SLURM_JOB_ID}.txt"
df -B1 "$PROJECT_ROOT"
sha256sum -c code_hashes.sha256
cd /data/run01/scxl838/system_realism_stage01_20261017_v2
sha256sum -c code_hashes.sha256
cd "$PROJECT_ROOT"
set +u
source /etc/profile
set -u
module load cuda/12.8
TASK_TMP=$(mktemp -d "/tmp/nominal-q-${SLURM_JOB_ID}-XXXXXX")
export TMPDIR="$TASK_TMP" CUPY_CACHE_DIR="$TASK_TMP/cupy" CUDA_CACHE_PATH="$TASK_TMP/cuda"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
/data/home/scxl838/.conda/envs/tmm5090/bin/python -m venv --system-site-packages "$TASK_TMP/env"
PYTHON="$TASK_TMP/env/bin/python"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links /vast/scxl838/multi_roi_gpu_20261010_v01/wheels -r /data/run01/scxl838/system_realism_stage01_20261017_v2/frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010/requirements_gpu.txt
"$PYTHON" -m pip freeze > "$PROJECT_ROOT/output/environment_${SLURM_JOB_ID}.txt"
"$PYTHON" -u "$PROJECT_ROOT/code/audit.py" --output "$PROJECT_ROOT/output"
