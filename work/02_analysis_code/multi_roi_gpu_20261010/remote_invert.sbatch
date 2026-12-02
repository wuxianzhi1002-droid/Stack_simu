#!/bin/bash
#SBATCH --job-name=multi-roi-gpu-inverse
#SBATCH --partition=gpu_5090
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
#SBATCH --output=multi_roi_inverse_%j.out
#SBATCH --error=multi_roi_inverse_%j.err
set -euo pipefail
echo "job=$SLURM_JOB_ID host=$(hostname) cwd=$PWD submit=$SLURM_SUBMIT_DIR bash=$BASH_VERSION"
set +u
source /etc/profile
set -u
module load cuda/12.8
PROJECT_ROOT="${PROJECT_ROOT:-${SLURM_SUBMIT_DIR:?}}"
cd "$PROJECT_ROOT"
QUALIFICATION="${GPU_QUALIFICATION:?Explicit passed qualification required}"
TASK_ENV=$(mktemp -d "/tmp/multi-roi-${SLURM_JOB_ID}-XXXXXX")
/data/home/scxl838/.conda/envs/tmm5090/bin/python -m venv --system-site-packages "$TASK_ENV/env"
export TMPDIR="$TASK_ENV"
PYTHON="$TASK_ENV/env/bin/python"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links "$PROJECT_ROOT/wheels" \
  -r "$PROJECT_ROOT/work/02_analysis_code/multi_roi_gpu_20261010/requirements_gpu.txt"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
CODE="$PROJECT_ROOT/work/02_analysis_code/multi_roi_gpu_20261010"
RESULT="$PROJECT_ROOT/work/04_results_and_datasets/gpu_inverse_${SLURM_JOB_ID}"
"$PYTHON" "$CODE/run_gpu.py" invert --qualification "$QUALIFICATION" \
  --observations "$PROJECT_ROOT/work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/observations.npz" \
  --output "$RESULT" --checkpoint-dir "$RESULT-checkpoints"
echo "INVERSE_FINISHED=$RESULT/summary.json"
