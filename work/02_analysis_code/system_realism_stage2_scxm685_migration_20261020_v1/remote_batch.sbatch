#!/bin/bash
#SBATCH --job-name=realism-stage2-scxm685-v1
#SBATCH --partition=gpu_5090
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=01:00:00
#SBATCH --output=stage2_migrate_%j.out
#SBATCH --error=stage2_migrate_%j.err
set -euo pipefail
test -n "$SLURM_SUBMIT_DIR"
cd "$SLURM_SUBMIT_DIR"
export PROJECT_ROOT="$PWD"
printf 'job=%s host=%s submit=%s\n' "$SLURM_JOB_ID" "$(hostname)" "$PWD"
test "$(id -un)" = scxm685
test -f PACKAGE_READY
test -f ENVIRONMENT_READY
sha256sum -c package_hashes.sha256
set +u
source /etc/profile
module load cuda/12.8
set -u
TASK_TEMP=$(mktemp -d "/tmp/stage2-scxm685-$SLURM_JOB_ID-XXXXXX")
export TMPDIR="$TASK_TEMP" CUPY_CACHE_DIR="$TASK_TEMP/cupy" CUDA_CACHE_PATH="$TASK_TEMP/cuda"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
PYTHON="$PROJECT_ROOT/environment/bin/python"
"$PYTHON" -m pip freeze > "$PROJECT_ROOT/output/environment_$SLURM_JOB_ID.txt"
nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv > "$PROJECT_ROOT/output/nvidia_$SLURM_JOB_ID.txt"
"$PYTHON" -u "$PROJECT_ROOT/code/driver.py"
