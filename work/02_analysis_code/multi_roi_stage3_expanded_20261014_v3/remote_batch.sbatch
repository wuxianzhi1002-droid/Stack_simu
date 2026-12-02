#!/bin/bash
#SBATCH --job-name=roi-expanded28-v18
#SBATCH --partition=gpu_5090,gpu_4090
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --time=01:00:00
#SBATCH --output=expanded28_%j.out
#SBATCH --error=expanded28_%j.err
set -euo pipefail
echo "job=$SLURM_JOB_ID host=$(hostname) submit=$SLURM_SUBMIT_DIR"
set +u
source /etc/profile
set -u
module load cuda/12.8
cd "${SLURM_SUBMIT_DIR:?}"
TASK_ENV=$(mktemp -d "/tmp/expanded28-${SLURM_JOB_ID}-XXXXXX")
/data/home/scxl838/.conda/envs/tmm5090/bin/python -m venv --system-site-packages "$TASK_ENV/env"
export TMPDIR="$TASK_ENV"
PYTHON="$TASK_ENV/env/bin/python"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links "$PWD/wheels" -r "$PWD/work/02_analysis_code/multi_roi_gpu_20261010/requirements_gpu.txt"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
CODE="$PWD/work/02_analysis_code/multi_roi_stage3_expanded_20261014_v3"
"$PYTHON" "$CODE/web_device_gate.py" --original "$PWD/work/04_results_and_datasets/gpu_qualification_1686832/qualification.json" --output "$CODE/device_gate_${SLURM_JOB_ID}.json" --code "$PWD/work/02_analysis_code/multi_roi_gpu_20261010"
"$PYTHON" -u -X faulthandler "$CODE/run_chunk.py" --output "$PWD/work/04_results_and_datasets/multi_roi_stage3_expanded_resume_v3"
