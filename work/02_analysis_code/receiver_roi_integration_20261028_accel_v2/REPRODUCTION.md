# Receiver ROI integration accelerator v4r18_accel_v2

Task `TASK_RECEIVER_ROI_INTEGRATION_20261027_01`. This is an independent copy of the verified r17 execution package. It preserves the r17 calibration-selection flattening fix; r17 remains byte-preserved.

## Scope and changes

- `code/receiver_fourf.py`: when all five channel Jones matrices are exactly equal (A and the ideal equal-split B0), construct the polarization/dual coefficients once and transform 52 path-component rows to all five ROI target sets. The original path remains the generic fallback for non-identical matrices (including B1) and is exposed only to the comparison harness through `_force_general_transform=True`. Every ROI quadrature point, path, polarization, phase, flux convention, `complex128`/`float64`, NUFFT tolerance `1e-12`, and Hermitian Gram construction is retained.
- `code/run_stage34.py`: adds a bounded GPU old/new comparison stage, checks a completed read-only r17 A_D47 cache node, recognizes `STOP_AFTER_NODE` only after complete cache and continuation commits, and reads the generated gap from merged `cfg['case']` during spectrum finalization. This is generation-only and is not passed to inverse starts.
- Scientific settings remain unchanged: GH5/25 source points × 2 polarizations, 512x512 / 1.6 mm, 644 Gram knots at 0.625 nm, 13 return paths, strict detector/ILS, five ROIs and 20,001 output samples.

## Paths and commands

- Local result/recovery directory: `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v2/`.
- Remote package root: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_accel_v2/`.
- Remote result root: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_accel_v2/runs/run_20261027_01/output/`.

## Commands

Run from package root on the verified direct cloud host, after checking exact host, data-disk UUID, GPU UUID, process and shared lock:

- `bash code/launch_stage34.sh block_27 compare`
- After comparison passes and the old block exits/relinquishes lock, run `/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment/bin/python code/prepare_accel_resume.py --new-root "$PWD" --old-root /mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261027_v4r17`. This copies only the selected-case JSON and writes a read-only cache index; it never changes r17 files.
- Resume production in unique serialized blocks: `bash code/launch_stage34.sh block_28 spectrum A_D47`, then selected B cases only after terminal-state/continuation checks.

Environment is the already installed immutable `/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment`; Python/CUDA/CuPy/cuFINUFFT versions are recorded by each launcher block. One RTX 4090, shared `flock`, 3300 s soft/3495 s hard limit per block.

## Verification boundary

Local unit tests and syntax/package checks are not GPU equivalence. After block_26 in accelerator v1 exposed a wrong three-value unpack of the four-value `load_native()` interface, the failure and logs were preserved in the v1 result directory. This v2 fixes only that interface unpack and adds a regression guard; it does not change equations. The comparison stage must pass all selected source/polarization/case/wavelength Gram comparisons and 1e-10 direct closure, B1 fallback, and old cached node validation before any new production spectrum block. It emits `receiver_accel_compare.json` with timings and memory-pool high-water allocation. No physics threshold is relaxed.

`run_stage34.py` relies on the already qualified r17 P1/P2 predecessor at `receiver_roi_integration_20261027_v4r12`; no P1/P2 is re-run. The r17 P3 cache is read-only and imported only through the separately hashed index after package/input identity, per-node completion, array hashes, selected-case identity, and GPU numerical comparison are confirmed.
