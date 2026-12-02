#!/bin/bash
#SBATCH --job-name=commercial-v3-smoke
#SBATCH --partition=gpu
#SBATCH --account=n50r5
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=01:00:00
#SBATCH --output=commercial_%j.out
#SBATCH --error=commercial_%j.err
set -euo pipefail
echo "job=$SLURM_JOB_ID host=$(hostname) cwd=$PWD submit=$SLURM_SUBMIT_DIR bash=$BASH_VERSION mode=${JOB_MODE:-smoke} environment=offline_v2"
cd "${SLURM_SUBMIT_DIR:?}"
test "$(whoami)" = scvk030
test -f ENVIRONMENT_02_READY
sha256sum -c code.sha256
sha256sum -c offline_v2.sha256
sha256sum -c environment_02.sha256
set +u
source /etc/profile
set -u
module load cuda/12.8
TASK_TMP=$(mktemp -d "/tmp/commercial-v3-${SLURM_JOB_ID}-XXXXXX")
export TMPDIR="$TASK_TMP" CUPY_CACHE_DIR="$TASK_TMP/cupy" CUDA_CACHE_PATH="$TASK_TMP/cuda"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
PYTHON="$PWD/.venv_gpu_offline_v2/bin/python"
OUT="output/job_$SLURM_JOB_ID"
mkdir -p "$OUT"
"$PYTHON" code/device_probe.py --mode gpu --output "$OUT/device.json"
case "${JOB_MODE:-smoke}" in
smoke)
    sha256sum -c smoke_data.sha256
    "$PYTHON" -u code/gpu_smoke.py --data data/smoke --output "$OUT"
    ;;
batch)
    sha256sum -c "${INPUT_CHECKSUMS:?}"
    "$PYTHON" -u code/gpu_batch.py --data data --inputs "${INPUT_MANIFEST:?}" --output output --budget-seconds 3180
    if [[ "${FINALIZE:-0}" == 1 ]]; then
        "$PYTHON" -u code/gpu_finalize.py --data data --inputs "${FINAL_INPUT_MANIFEST:?}" --output output
    fi
    ;;
*) echo 'Unknown mode; no numerical work started' >&2; exit 2 ;;
esac
