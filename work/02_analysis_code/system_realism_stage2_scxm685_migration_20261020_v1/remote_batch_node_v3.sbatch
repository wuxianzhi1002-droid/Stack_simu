#!/bin/bash
#SBATCH --job-name=realism-stage2-scxm685-v3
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
sha256sum -c node_runtime.sha256
set +u
source /etc/profile
module load cuda/12.8
set -u
test "$(df -P /tmp | awk 'NR==2 {print $4}')" -gt 4194304
TASK_TEMP=$(mktemp -d "/tmp/stage2-scxm685-$SLURM_JOB_ID-XXXXXX")
export TMPDIR="$TASK_TEMP" CUPY_CACHE_DIR="$TASK_TEMP/cupy" CUDA_CACHE_PATH="$TASK_TEMP/cuda"
mkdir "$TASK_TEMP/environment"
timeout -k 10s 150s tar -xzf "$PROJECT_ROOT/environment_node_v3.tar.gz" -C "$TASK_TEMP/environment"
PYTHON="$TASK_TEMP/environment/bin/python"
timeout -k 10s 90s "$PYTHON" "$TASK_TEMP/environment/bin/conda-unpack"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
cp node_runtime.sha256 "$PROJECT_ROOT/output/node_runtime_$SLURM_JOB_ID.sha256"
cp code/remote_batch_node_v3.sbatch "$PROJECT_ROOT/output/actual_batch_$SLURM_JOB_ID.sbatch"
"$PYTHON" -m pip freeze > "$PROJECT_ROOT/output/environment_$SLURM_JOB_ID.txt"
nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv > "$PROJECT_ROOT/output/nvidia_$SLURM_JOB_ID.txt"
"$PYTHON" -u "$PROJECT_ROOT/code/driver.py"
