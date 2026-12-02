#!/bin/bash
#SBATCH --job-name=roi-unknown-film
#SBATCH --partition=gpu_5090
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=02:00:00
#SBATCH --output=stage2_%j.out
#SBATCH --error=stage2_%j.err
set -euo pipefail
set +u
source /etc/profile
set -u
module load cuda/12.8
cd "${SLURM_SUBMIT_DIR:?}"
TASK_ENV=$(mktemp -d "/tmp/stage2-${SLURM_JOB_ID}-XXXXXX")
/data/home/scxl838/.conda/envs/tmm5090/bin/python -m venv --system-site-packages "$TASK_ENV/env"
export TMPDIR="$TASK_ENV"
PYTHON="$TASK_ENV/env/bin/python"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links "$PWD/wheels" -r "$PWD/work/02_analysis_code/multi_roi_gpu_20261010/requirements_gpu.txt"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
CODE="$PWD/work/02_analysis_code/multi_roi_unknown_film_20261011"
OBS="$PWD/work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/observations.npz"
OUT="$PWD/work/04_results_and_datasets/multi_roi_unknown_film_${SLURM_JOB_ID}"
"$PYTHON" "$CODE/run_stage2.py" --observations "$OBS" --output "$OUT"
