#!/usr/bin/env bash
#SBATCH --gpus=1
#SBATCH --partition=gpu_5090
#SBATCH --cpus-per-task=6
#SBATCH --time=02:00:00
#SBATCH --job-name=v19_wave_nuisance
#SBATCH --output=v19_wavelength_nuisance_slurm_%j.out
#SBATCH --error=v19_wavelength_nuisance_slurm_%j.err
set -Eeo pipefail
[ -n "${SLURM_JOB_ID:-}" ] && [ -n "${SLURM_SUBMIT_DIR:-}" ] || { echo '[FAIL] sbatch required' >&2; exit 2; }
set -u
PROJECT_DIR="${TMM_V19_PROJECT_DIR:-/vast/scxl838/phase5_workspace_20260828/02_analysis_code/gpu_acc}"
INPUT_DIR="${TMM_V19_DATASET:-/vast/scxl838/v18_combined_in_spec_50_20260907/combined_in_spec}"
CALIBRATION_DIR="${TMM_V19_CALIBRATION:-/vast/scxl838/v18_combined_in_spec_50_20260907/detector_in_spec_calibration_10x16}"
RUN_ROOT="${TMM_V19_RUN_ROOT:-/ssd/$USER/v19_wavelength_nuisance_runs}"
RUN_DIR="$RUN_ROOT/$SLURM_JOB_ID"
CASE_COUNT="${TMM_V19_CASE_COUNT:-2}"
case "$CASE_COUNT" in 2|50);; *) echo '[FAIL] count must be 2 or 50' >&2; exit 2;; esac
[ "${SLURM_JOB_PARTITION:-}" = gpu_5090 ] || { echo '[FAIL] gpu_5090 required' >&2; exit 2; }
mkdir -p "$RUN_DIR" "$RUN_DIR/cupy_cache" "$RUN_DIR/tmp" "$RUN_DIR/mpl"
export CUPY_CACHE_DIR="$RUN_DIR/cupy_cache" TMPDIR="$RUN_DIR/tmp" TEMP="$RUN_DIR/tmp" TMP="$RUN_DIR/tmp" MPLCONFIGDIR="$RUN_DIR/mpl"
export PYTHONPATH="$PROJECT_DIR:$PROJECT_DIR/..${PYTHONPATH:+:$PYTHONPATH}"
exec > >(tee -a "$RUN_DIR/stdout.log") 2> >(tee -a "$RUN_DIR/stderr.log" >&2)
finish(){ code=$?; printf '%s\n' "$code" > "$RUN_DIR/exit_code.txt"; exit "$code"; }; trap finish EXIT
printf '[BOOTSTRAP] job=%s host=%s pwd=%s submit=%s project=%s cases=%s bash=%s\n' "$SLURM_JOB_ID" "$(hostname)" "$PWD" "$SLURM_SUBMIT_DIR" "$PROJECT_DIR" "$CASE_COUNT" "$BASH_VERSION"
source "$PROJECT_DIR/cluster_modules.sh"
if tmm_require_module_command; then
  tmm_ensure_cuda_12_8; tmm_ensure_conda; eval "$(conda shell.bash hook)"; conda activate tmm5090
else
  export CUDA_HOME=/data/apps/cuda/12.8
  export PATH="$CUDA_HOME/bin:/data/home/scxl838/.conda/envs/tmm5090/bin:$PATH"
  export LD_LIBRARY_PATH="$CUDA_HOME/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  source /data/apps/miniforge3/26.3.2-3/etc/profile.d/conda.sh
  conda activate /data/home/scxl838/.conda/envs/tmm5090
fi
cd "$PROJECT_DIR"
nvidia-smi | tee "$RUN_DIR/nvidia-smi.txt"
[ "$(nvidia-smi --query-gpu=name --format=csv,noheader | wc -l)" -eq 1 ]
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q 5090
python -m v10_gpu.cluster_machine_info --output "$RUN_DIR/machine_info.json"
FIRST_NPZ="$(find "$INPUT_DIR" -maxdepth 1 -type f -name 'static_spectrum_combined_in_spec_r*.npz' | sort | head -1)"
python -m v19_optimizer.validate_local --npz "$FIRST_NPZ" | tee "$RUN_DIR/local_gate.json"
ARGS=(--input-dir "$INPUT_DIR" --noise-calibration-dir "$CALIBRATION_DIR" --output-dir "$RUN_DIR/results" --machine "$RUN_DIR/machine_info.json" --count "$CASE_COUNT" --global-maxiter 40 --max-nfev 600)
[ "$CASE_COUNT" -eq 50 ] && ARGS+=(--require-production-count)
python -m v19_optimizer.paired_runner "${ARGS[@]}"
