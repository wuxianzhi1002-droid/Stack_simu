# Receiver ROI P6 DE convergence follow-up package

## Scope

Task: `TASK_RECEIVER_ROI_INTEGRATION_20261027_01`, P4 convergence follow-up.
This independent package reruns the three selected P3 observation spectra
with the frozen seven-parameter M0 approximation and two registered seeds per
observation. It changes only the DE generation cap from 60 to 1000 to test the
existing SciPy convergence criterion.
It does not implement M_R: the available P2 selection record contains only
three-wavelength summary metrics, not independent calibrated spatial response
arrays. No three-point interpolation is treated as a full-band calibration.

The model is conditional and noiseless. A completed fit is not experimental
accuracy, global uniqueness, or qualification of a real receiver assembly.

## Local package

- Code: `work/02_analysis_code/receiver_roi_integration_20261028_p6_v1/`
- Results: `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v1/run_20261028_02/`
- The P3 inputs are reused read-only from
  `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/`.
- `p4_cases.json` binds case IDs to both local block-archive paths and actual cloud `output/spectra/<case>` paths. Local and cloud SHA-256 values must match before each fit starts.
- `package_manifest.json` records SHA-256 for each packaged code, frozen module,
  config and copied small input file. The manifest is generated locally by
  `python code/freeze_package.py` and is verified by the runner before fitting.

## Frozen fit protocol

Cases: `A_D47`, `B0`, `A_Yp`; seeds: `2026102601`, `2026102602`.
For each fit, a fresh bounds-uniform population of 56 seven-parameter vectors
and four additional bounds-uniform local starts are generated from that seed.
Differential evolution uses up to 1000 generations, `tol=1e-8`, `atol=0`,
`updating=deferred`, `vectorized=True`, and `polish=False`. The original three
film templates and 501-point cavity profile scan are retained; at most 12
deduplicated candidates receive local fits with the original maximum 100
function evaluations and tolerances. Fits are independent per case/seed; old
recovered parameters are never supplied as starts.

Bounds: cavity `[95,105] um`, beta x/y `[-0.05,+0.05] deg`, film thicknesses
`[20,40]`, `[1,20]`, `[30,50]`, `[30,50] nm`. The source, material, reference,
instrument and P3 observation are frozen by file hashes. Truth is excluded
from the runner interface and must only be opened for scoring after all six
fit outputs have been sealed.

## Cloud execution

Host alias: `GPU-cloud4090`; machine/GPU/data-disk identity must be verified
against the current run state before execution. The single-GPU shared lock is
`/mnt/stack_simu_data/.stack_simu_gpu.lock`. Cloud environment:
`/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment`.

This is a fresh run from each registered bounds-uniform seed population; it
does not initialize from v5 fitted parameters or its final population. The
same seed regenerates the same initial population, allowing an exact check of
the first 60 generations. The package is synchronized to
`/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v1/`.
One fit is started at a time using:

```bash
bash /mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v1/code/launch_p4.sh A_D47 2026102601
```

Substitute only a registered case and seed. `launch_p4.sh` records a unique
receipt, P3 input hashes, PID and output path. `locked_run_p4.sh` takes the
shared GPU lock and enforces a 3495-second hard timeout; the Python runner has
a 3300-second soft budget and saves generation-boundary DE checkpoints and
per-candidate local results. If paused or interrupted, inspect process, lock,
receipt, continuation and checkpoint; resume the same case/seed/output only
after confirming the prior process has exited and the lock is free. Never
create a second concurrent fit or overwrite a completed case/seed.

The wrapper reproduces the validated P3 runtime setup: it adds the bundled
CUDA runtime/NVRTC/cuFFT/cuBLAS/cuSOLVER/cuSPARSE/nvJitLink library folders to
`LD_LIBRARY_PATH`, sets `CUDA_PATH`, the CUDA include path, `CUDA_VISIBLE_DEVICES=0`,
and a persistent CuPy cache. Before entering the runner it records dependency
versions and performs a small float64 CuPy/NVRTC smoke calculation. A smoke
failure exits before any fit evaluation.

For every invocation retain `started.txt`, `finished.txt`, `command.txt`,
`stdout.log`, `p3_input_sha256.txt`, `progress.json`, continuation/checkpoint,
qualification, candidate pool, full local results and summary. The local
collection must preserve all cloud receipts and output files without replacing
prior failures.

## Verification interpretation

Static syntax/import checks and GPU/CPU semantic qualification are separate
from fit execution. Fit completion, DE convergence, local solver success,
finite residuals and P3 holdout results are reported separately. A generation
limit is not labeled convergence. P3 numerical qualification does not certify
the upstream field as exact; the native-field interpolation caveat remains.
