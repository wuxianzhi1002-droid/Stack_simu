#!/bin/bash
#SBATCH --job-name=realism-stage2-scxm685-v6
#SBATCH --partition=gpu_5090
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=01:00:00
#SBATCH --output=stage2_migrate_%j.out
#SBATCH --error=stage2_migrate_%j.err
set -euo pipefail
test -n "$SLURM_SUBMIT_DIR"
cd "$SLURM_SUBMIT_DIR"
export PERSISTENT_ROOT="$PWD"
printf 'job=%s host=%s submit=%s\n' "$SLURM_JOB_ID" "$(hostname)" "$PWD"
test "$(id -un)" = scxm685
sha256sum -c node_v6_runtime.sha256
test "$(df -P /tmp | awk 'NR==2 {print $4}')" -gt 4194304
TASK_TEMP=$(mktemp -d "/tmp/stage2-scxm685-v6-$SLURM_JOB_ID-XXXXXX")
export TMPDIR="$TASK_TEMP" CUPY_CACHE_DIR="$TASK_TEMP/cupy" CUDA_CACHE_PATH="$TASK_TEMP/cuda"
export PROJECT_ROOT="$TASK_TEMP/project"
mkdir "$TASK_TEMP/environment" "$PROJECT_ROOT"
finish() {
 rc=$?
 trap - EXIT
 set +e
 printf '%s\n' "$rc" > "$PROJECT_ROOT/output/driver_exit_code.txt"
 timeout -k 10s 150s tar -czf "$PERSISTENT_ROOT/full_node_$SLURM_JOB_ID.tar.gz" -C "$PROJECT_ROOT" .
 pack_rc=$?
 printf '%s\n' "$pack_rc" > "$PERSISTENT_ROOT/archive_status_$SLURM_JOB_ID.txt"
 if test "$pack_rc" = 0; then
  cd "$PERSISTENT_ROOT"
  sha256sum "full_node_$SLURM_JOB_ID.tar.gz" > "full_node_$SLURM_JOB_ID.sha256"
 fi
 exit "$rc"
}
trap finish EXIT
timeout -k 10s 120s tar -xzf "$PERSISTENT_ROOT/bundle.tar.gz" -C "$PROJECT_ROOT" --no-same-owner --no-same-permissions
timeout -k 10s 150s tar -xzf "$PERSISTENT_ROOT/environment_node_v3.tar.gz" -C "$TASK_TEMP/environment" --no-same-owner --no-same-permissions
PYTHON="$TASK_TEMP/environment/bin/python"
timeout -k 10s 90s "$PYTHON" "$TASK_TEMP/environment/bin/conda-unpack"
set +u
source /etc/profile
module load cuda/12.8
set -u
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
cp "$PERSISTENT_ROOT/deployment_expected_v5.json" "$PROJECT_ROOT/deployment_expected_v5.json"
cp "$PERSISTENT_ROOT/node_v6_runtime.sha256" "$PROJECT_ROOT/output/actual_node_v6_runtime.sha256"
cp "$PERSISTENT_ROOT/code/remote_batch_node_v6.sbatch" "$PROJECT_ROOT/output/actual_batch_$SLURM_JOB_ID.sbatch"
cp "$PERSISTENT_ROOT/code/node_prepare_v6.py" "$PROJECT_ROOT/code/node_prepare_v6.py"
"$PYTHON" "$PROJECT_ROOT/code/node_prepare_v6.py"
"$PYTHON" -m pip freeze > "$PROJECT_ROOT/output/environment_$SLURM_JOB_ID.txt"
nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv > "$PROJECT_ROOT/output/nvidia_$SLURM_JOB_ID.txt"
"$PYTHON" -u "$PROJECT_ROOT/code/driver.py"
