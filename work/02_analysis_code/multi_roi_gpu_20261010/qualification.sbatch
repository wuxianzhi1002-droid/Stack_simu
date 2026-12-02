#!/bin/bash
#SBATCH --job-name=roi-gpu-closure
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=04:00:00
#SBATCH --output=roi_gpu_%j.out
#SBATCH --error=roi_gpu_%j.err
set -euo pipefail
# Supply cluster-specific partition/account and initialized Python environment
# at submission. This template does NOT submit, sync or install automatically.
PROJECT_ROOT="${PROJECT_ROOT:-${SLURM_SUBMIT_DIR:?}}"
CODE="$PROJECT_ROOT/work/02_analysis_code/multi_roi_gpu_20261010"
OUTPUT="$PROJECT_ROOT/work/04_results_and_datasets/multi_roi_gpu_qualification_${SLURM_JOB_ID}.json"
cd "$PROJECT_ROOT"
python "$CODE/run_gpu.py" inspect
python "$CODE/validate_gpu.py" qualify --output "$OUTPUT"
