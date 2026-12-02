#!/bin/bash
#SBATCH --job-name=multi-roi-gpu-qual
#SBATCH --partition=gpu_5090
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
#SBATCH --output=multi_roi_gpu_%j.out
#SBATCH --error=multi_roi_gpu_%j.err
set -euo pipefail
echo "job=$SLURM_JOB_ID host=$(hostname) cwd=$PWD submit=$SLURM_SUBMIT_DIR bash=$BASH_VERSION"
set +u
source /etc/profile
set -u
module load cuda/12.8
PROJECT_ROOT="${PROJECT_ROOT:-${SLURM_SUBMIT_DIR:?}}"
cd "$PROJECT_ROOT"
echo "Storage before setup:"
df -h /tmp "$PROJECT_ROOT"
# Login-node /tmp is full and persistent quota is small. Install only into an
# isolated compute-node temporary venv from the explicit offline wheelhouse.
# Keep this directory for diagnosis; no automatic deletion of user files.
TASK_ENV=$(mktemp -d "/tmp/multi-roi-${SLURM_JOB_ID}-XXXXXX")
/data/home/scxl838/.conda/envs/tmm5090/bin/python -m venv --system-site-packages "$TASK_ENV/env"
export TMPDIR="$TASK_ENV"
PYTHON="$TASK_ENV/env/bin/python"
"$PYTHON" -m pip install --no-index --no-cache-dir --no-build-isolation --find-links "$PROJECT_ROOT/wheels" \
  -r "$PROJECT_ROOT/work/02_analysis_code/multi_roi_gpu_20261010/requirements_gpu.txt"
CODE="$PROJECT_ROOT/work/02_analysis_code/multi_roi_gpu_20261010"
RESULT="$PROJECT_ROOT/work/04_results_and_datasets/gpu_qualification_${SLURM_JOB_ID}"
mkdir -p "$RESULT"
nvidia-smi
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
"$PYTHON" "$CODE/run_gpu.py" inspect
REFERENCE=$("$PYTHON" -c 'import json; print(json.load(open("deployment_manifest.json"))["reference_cache"])')
"$PYTHON" "$CODE/validate_gpu.py" qualify --reference-cache "$PROJECT_ROOT/$REFERENCE" --output "$RESULT/qualification.json"
echo "QUALIFICATION_FINISHED=$RESULT/qualification.json"
