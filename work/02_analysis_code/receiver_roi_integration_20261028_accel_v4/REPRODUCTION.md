# Receiver ROI integration accelerator v4r18_accel_v4

Task `TASK_RECEIVER_ROI_INTEGRATION_20261027_01`. This is an independent copy of the verified r17 execution package. It preserves the r17 calibration-selection flattening fix; r17 remains byte-preserved.

## Scope and changes

- `code/receiver_fourf.py`: when all five channel Jones matrices are exactly equal (A and the ideal equal-split B0), construct the polarization/dual coefficients once and transform 52 path-component rows to all five ROI target sets. The original path remains the generic fallback for non-identical matrices (including B1) and is exposed only to the comparison harness through `_force_general_transform=True`. Every ROI quadrature point, path, polarization, phase, flux convention, `complex128`/`float64`, NUFFT tolerance `1e-12`, and Hermitian Gram construction is retained.
- `code/run_stage34.py`: adds a bounded GPU old/new comparison stage, checks a completed read-only r17 A_D47 cache node, recognizes `STOP_AFTER_NODE` only after complete cache and continuation commits, and reads the generated gap from merged `cfg['case']` during spectrum finalization. This is generation-only and is not passed to inverse starts.
- Scientific settings remain unchanged: GH5/25 source points × 2 polarizations, 512x512 / 1.6 mm, 644 Gram knots at 0.625 nm, 13 return paths, strict detector/ILS, five ROIs and 20,001 output samples.

## Paths and commands

- Local result/recovery directory: `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/`.
- Remote package root: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_accel_v4/`.
- Remote result root: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/output/`.

## Commands

Run from package root on the verified direct cloud host, after checking exact host, data-disk UUID, GPU UUID, process and shared lock:

- `v3 optical comparison already passed in block_28; its preserved report is `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v3/run_20261028_02/block_28/receiver_accel_compare.json`. No duplicate GPU compare is needed because v4 changes only cache/import checks.`
- After verifying the v4 package and ensuring the shared GPU is idle, run `/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment/bin/python code/prepare_accel_resume.py --new-root /mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_accel_v4 --old-root /mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261027_v4r17`. This copies only the selected-case JSON and writes a read-only cache index; it never changes r17 files.
- Resume production in unique serialized blocks: `bash code/launch_stage34.sh block_29 spectrum A_D47`, then selected B cases only after terminal-state/continuation checks.

Environment is the already installed immutable `/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment`; Python/CUDA/CuPy/cuFINUFFT versions are recorded by each launcher block. One RTX 4090, shared `flock`, 3300 s soft/3495 s hard limit per block.

## Freeze regeneration

From this package root, run `python maintenance/freeze_package.py` to recreate the per-file manifest and SHA list after any pre-freeze edit. This generates metadata only; it does not run optical calculations. Freeze only after unit tests and syntax checks pass.

## Verification boundary

Local unit tests and syntax/package checks are not GPU equivalence. After block_26 in accelerator v1 exposed a wrong three-value unpack of the four-value `load_native()` interface, the failure and logs were preserved in the v1 result directory. v2 fixed the loader arity error but exposed a second comparison-harness contract error: `receiver_power_polar()` returns a five-element array, not a mapping. This v3 validates that array contract at all three comparison call sites, adds a regression test, and records the comparison maxima correctly. The optical equations and gates are unchanged. The v4 checks the legacy importer package version against the actual package manifest and validates imported node wavelength/base phase and selection-copy destination. The v3 comparison receipt is the numerical evidence for the unchanged transform code. The comparison stage must pass all selected source/polarization/case/wavelength Gram comparisons and 1e-10 direct closure, B1 fallback, and old cached node validation before any new production spectrum block. It emits `receiver_accel_compare.json` with timings and memory-pool high-water allocation. No physics threshold is relaxed.

`run_stage34.py` relies on the already qualified r17 P1/P2 predecessor at `receiver_roi_integration_20261027_v4r12`; no P1/P2 is re-run. The r17 P3 cache is read-only and imported only through the separately hashed index after package/input identity, per-node completion, array hashes, selected-case identity, and GPU numerical comparison are confirmed.


The v2 GPU block_27 failed before recording any optical comparison: the harness treated `receiver_power_polar()` array output as a dictionary. Its original stderr and remote identity/runtime/package receipts are preserved under `work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/run_20261028_01/block_27/`; v3 is an independent package, not a modification of v2.


GPU comparison receipt: v3 block_28 passed 24/24 modes in 139.209 s on RTX 4090. Maximum Gram relative delta was 8.62136856792609e-16; maximum direct closure error was 1.59569699137404e-14. The historical v4r17 A_D47 256.5 nm cache node matched at Gram relative 1.4735186840533122e-16, reference relative 3.414875123176577e-16, and zero base-phase difference. The 52-row transform cases measured 3.40-3.69 mean local time ratio (general/optimized); B1 correctly remained at 260 rows and about 1.01 ratio. Full spectra and blind inversions are not yet complete.

The first metadata-only cache import attempt on v3 failed because the new output `p2_calibration` parent did not yet exist; no cache index or optical compute was produced. v4 creates and SHA-verifies that selection parent in `preserve_selection()`, covered by unit tests.


The v3 optical comparison was executed under package manifest `18e1572e596d8d1d4e4594eabfc4cdc1cd99d7f6d3c049260aea3271525e7b76`; its report and receipts are referenced above. v4 is a separate frozen package for the cache import and subsequent spectrum continuation.
