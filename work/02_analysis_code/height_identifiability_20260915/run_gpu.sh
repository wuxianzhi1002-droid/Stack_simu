#!/usr/bin/env bash
#SBATCH --gpus=1
#SBATCH --partition=gpu_5090
#SBATCH --cpus-per-task=8
#SBATCH --time=03:00:00
#SBATCH --job-name=height_id_3levels
#SBATCH --output=height_id_slurm_%j.out
#SBATCH --error=height_id_slurm_%j.err
set -Eeuo pipefail
: "${SLURM_JOB_ID:?sbatch required}"
: "${SLURM_SUBMIT_DIR:?submit directory required}"
TASK_DIR="$SLURM_SUBMIT_DIR"
RESULT_DIR="/vast/scxl838/height_identifiability_20260915_runs/$SLURM_JOB_ID"
mkdir -p "$RESULT_DIR" "$RESULT_DIR/cupy_cache" "$RESULT_DIR/mpl"
exec > >(tee -a "$RESULT_DIR/stdout.log") 2> >(tee -a "$RESULT_DIR/stderr.log" >&2)
trap 'code=$?; printf "%s\n" "$code" > "$RESULT_DIR/exit_code.txt"' EXIT
printf '[BOOTSTRAP] job=%s host=%s submit=%s bash=%s\n' "$SLURM_JOB_ID" "$(hostname)" "$SLURM_SUBMIT_DIR" "$BASH_VERSION"
export CUDA_HOME=/data/apps/cuda/12.8
export PATH="$CUDA_HOME/bin:/data/home/scxl838/.conda/envs/tmm5090/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_HOME/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CUPY_CACHE_DIR="$RESULT_DIR/cupy_cache" MPLCONFIGDIR="$RESULT_DIR/mpl"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1
cd "$TASK_DIR"
nvidia-smi | tee "$RESULT_DIR/nvidia-smi.txt"
sha256sum model.py run.py run_gpu.sh input.npz ../tmm_joint_inversion_v10.py > "$RESULT_DIR/submitted_sha256.txt"
python run.py all --input "$TASK_DIR/input.npz" --output "$RESULT_DIR/results" --device gpu --chunk 8 --cases 4 --global-iterations 40 --slabs 10 --coverage 50
