#!/usr/bin/env bash
#SBATCH --gpus=1
#SBATCH --partition=gpu_4090
#SBATCH --cpus-per-task=6
#SBATCH --time=01:00:00
#SBATCH --job-name=v18_in_spec_50
#SBATCH --output=v18_combined_in_spec_slurm_%j.out
#SBATCH --error=v18_combined_in_spec_slurm_%j.err
set -Eeo pipefail
[ -n "${SLURM_JOB_ID:-}" ] && [ -n "${SLURM_SUBMIT_DIR:-}" ] || { echo '[FAIL] sbatch required' >&2; exit 2; }
set -u
PROJECT_DIR="${TMM_V18_PROJECT_DIR:?Set TMM_V18_PROJECT_DIR}"
INPUT_DIR="${TMM_V18_DATASET:?Set TMM_V18_DATASET}"
CALIBRATION_DIR="${TMM_V18_CALIBRATION:?Set TMM_V18_CALIBRATION}"
RUN_ROOT="${TMM_V18_RUN_ROOT:-/ssd/$USER/v18_in_spec_runs}"
RUN_DIR="$RUN_ROOT/$SLURM_JOB_ID"
CASE_COUNT="${TMM_V18_CASE_COUNT:-50}"
ANGLE_SOURCE="${TMM_V18_ANGLE_SOURCE:-measured}"
case "$ANGLE_SOURCE" in measured|oracle_true);; *) echo '[FAIL] angle source must be measured or oracle_true' >&2; exit 2;; esac
case "$CASE_COUNT" in 1|50);; *) echo '[FAIL] count must be 1 or 50' >&2; exit 2;; esac
case "${SLURM_JOB_PARTITION:-}" in
  gpu_5090) EXPECTED_GPU_MODEL=5090 ;;
  gpu_4090) EXPECTED_GPU_MODEL=4090 ;;
  *) echo '[FAIL] gpu_5090 or gpu_4090 required' >&2; exit 2 ;;
esac
mkdir -p "$RUN_DIR" "$RUN_DIR/cupy_cache" "$RUN_DIR/tmp" "$RUN_DIR/mpl" "$RUN_DIR/dataset_audit"
export CUPY_CACHE_DIR="$RUN_DIR/cupy_cache" TMPDIR="$RUN_DIR/tmp" TEMP="$RUN_DIR/tmp" TMP="$RUN_DIR/tmp" MPLCONFIGDIR="$RUN_DIR/mpl"
export PYTHONPATH="$PROJECT_DIR:$PROJECT_DIR/..${PYTHONPATH:+:$PYTHONPATH}"
exec > >(tee -a "$RUN_DIR/stdout.log") 2> >(tee -a "$RUN_DIR/stderr.log" >&2)
finish(){ code=$?; printf '%s\n' "$code" > "$RUN_DIR/exit_code.txt"; exit "$code"; }; trap finish EXIT
printf '[BOOTSTRAP] job=%s host=%s pwd=%s submit=%s project=%s bash=%s\n' "$SLURM_JOB_ID" "$(hostname)" "$PWD" "$SLURM_SUBMIT_DIR" "$PROJECT_DIR" "$BASH_VERSION"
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
nvidia-smi --query-gpu=name --format=csv,noheader | grep -q "$EXPECTED_GPU_MODEL"
python -m v10_gpu.cluster_machine_info --output "$RUN_DIR/machine_info.json"
python - "$INPUT_DIR" "$CALIBRATION_DIR" "${TMM_V18_TRUE_ANGLE_DEG:-}" <<'PY'
import json,pathlib,sys,numpy as np
root=pathlib.Path(sys.argv[1]);paths=sorted(root.glob('static_spectrum_combined_in_spec_r*.npz'));assert len(paths)==50,len(paths)
expected_angle=float(sys.argv[3]) if sys.argv[3] else None
for i,p in enumerate(paths):
 with np.load(p,allow_pickle=False) as d:
  assert str(d['noise_case'])=='combined_in_spec' and str(d['noise_level'])=='in_spec'
  assert int(d['realization_index'])==i and int(d['random_seed'])==57260831+i
  axis=np.asarray(d['reported_wavelengths_nm']);assert axis.shape==(20001,) and axis[0]==200.0 and axis[-1]==600.0
  true_angle=float(d['true_reflector_angle_deg'])
  assert (0.1<=true_angle<=0.2) if expected_angle is None else abs(true_angle-expected_angle)<1e-12
  assert abs(float(d['angle_measurement_sigma_deg'])-0.01)<1e-15
  audit=json.loads(str(d['noise_realization_json']));assert audit['amplitude_fraction_range']==[0.8,1.0]
  assert abs(audit['profile']['calibration_residual_max_nm']-0.018)<1e-15
  assert str(d['generator_version'])=='main_v15' and str(d['optical_backend'])=='api'
cal=pathlib.Path(sys.argv[2]);manifest=json.loads((cal/'multiframe_manifest.json').read_text());assert manifest['overall']=='PASS' and manifest['noise_case']=='detector_in_spec'
files=sorted(cal.glob('multiframe_g*.npz'));assert len(files)==10
for p in files:
 with np.load(p,allow_pickle=False) as d:assert str(d['noise_case'])=='detector_in_spec' and int(d['multiframe_count'])==16
print('[PASS] V18 combined_in_spec and detector_in_spec gates')
PY
sha256sum "$INPUT_DIR"/*.npz | sort -k2 > "$RUN_DIR/dataset_audit/source_npz_sha256.txt"
sha256sum "$CALIBRATION_DIR"/multiframe_g*.npz "$CALIBRATION_DIR"/multiframe_manifest.json | sort -k2 > "$RUN_DIR/dataset_audit/calibration_sha256.txt"
ARGS=(--input-dir "$INPUT_DIR" --noise-calibration-dir "$CALIBRATION_DIR" --output-dir "$RUN_DIR/results" --machine "$RUN_DIR/machine_info.json" --count "$CASE_COUNT" --global-maxiter "${TMM_V18_GLOBAL_MAXITER:-40}" --max-nfev "${TMM_V18_MAX_NFEV:-600}")
[ "$CASE_COUNT" -eq 50 ] && ARGS+=(--require-production-count)
[ -n "${TMM_V18_TRUE_ANGLE_DEG:-}" ] && ARGS+=(--expected-true-angle-deg "$TMM_V18_TRUE_ANGLE_DEG")
ARGS+=(--angle-source "$ANGLE_SOURCE")
python -m v18_optimizer.combined_in_spec_runner "${ARGS[@]}"
