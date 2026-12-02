#!/bin/bash
#SBATCH --job-name=roi-stage3-sampling
#SBATCH --partition=gpu_5090
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
#SBATCH --output=stage3_sampling_%j.out
#SBATCH --error=stage3_sampling_%j.err
set -euo pipefail
echo "job=$SLURM_JOB_ID host=$(hostname) submit=$SLURM_SUBMIT_DIR"
set +u
source /etc/profile
set -u
module load cuda/12.8
cd "${SLURM_SUBMIT_DIR:?}"
TASK_ENV=$(mktemp -d "/tmp/stage3-${SLURM_JOB_ID}-XXXXXX")
/data/home/scxl838/.conda/envs/tmm5090/bin/python -m venv --system-site-packages "$TASK_ENV/env"
export TMPDIR="$TASK_ENV"
PYTHON="$TASK_ENV/env/bin/python"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links "$PWD/wheels" -r "$PWD/work/02_analysis_code/multi_roi_gpu_20261010/requirements_gpu.txt"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
CODE="$PWD/work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012"
if [ "${1:-production}" = smoke ]; then
    "$PYTHON" "$CODE/smoke.py" --output "$PWD/work/04_results_and_datasets/stable_path_smoke_${SLURM_JOB_ID}"
else
    "$PYTHON" "$CODE/run_batch.py" --output "$PWD/work/04_results_and_datasets/multi_roi_stage3_stable_${SLURM_JOB_ID}"
fi
