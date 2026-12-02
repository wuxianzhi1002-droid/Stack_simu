#!/bin/bash
#SBATCH --job-name=multi-roi-tmm-only
#SBATCH --partition=gpu_5090
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=01:00:00
#SBATCH --output=multi_roi_tmm_%j.out
#SBATCH --error=multi_roi_tmm_%j.err
set -euo pipefail
set +u
source /etc/profile
set -u
module load cuda/12.8
cd "${SLURM_SUBMIT_DIR:?}"
echo "job=$SLURM_JOB_ID host=$(hostname) project=$PWD"
TASK_ENV=$(mktemp -d "/tmp/tmm-only-${SLURM_JOB_ID}-XXXXXX")
/data/home/scxl838/.conda/envs/tmm5090/bin/python -m venv --system-site-packages "$TASK_ENV/env"
export TMPDIR="$TASK_ENV"
PYTHON="$TASK_ENV/env/bin/python"
CODE="$PWD/work/02_analysis_code/multi_roi_gpu_20261010"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links "$PWD/wheels" -r "$CODE/requirements_gpu.txt"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
OBS="$PWD/work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/observations.npz"
QUAL="$PWD/work/04_results_and_datasets/gpu_qualification_1686832/qualification.json"
OUT="$PWD/work/04_results_and_datasets/tmm_only_${SLURM_JOB_ID}"
# First benchmark GPU; same observed spectra and full bounds, no truth starts.
"$PYTHON" "$CODE/run_tmm_inverse.py" --observations "$OBS" --qualification "$QUAL" --output "$OUT/gpu"
# CPU comparison on the allocated compute node, never the login node.
"$PYTHON" "$CODE/run_tmm_inverse.py" --observations "$OBS" --backend numpy-diagnostic --output "$OUT/cpu"
