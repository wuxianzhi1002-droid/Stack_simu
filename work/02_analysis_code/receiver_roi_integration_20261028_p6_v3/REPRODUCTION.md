# P6 v3 — extended DE convergence follow-up

## Purpose and scientific boundary

This independent follow-up tests whether the same frozen seven-parameter M0 fits meet the unchanged SciPy DE stopping criterion when the generation cap is 1000. The formal P4 v5 matrix remains six runs at the frozen 60-generation cap; all six were nonconverged at that cap. P6 is a separate convergence sensitivity study and cannot replace or be pooled into the P4 v5 table.

The user requested that the task continue until completed and that implementation repairs not be arbitrarily capped. This version addresses a packaging failure in v2 by including the four frozen model files. A generation cap of 1000 is the current bounded setting, not permission to extend beyond it. Reaching the cap without SciPy convergence is reported as nonconvergence; no continuation past the cap. This test is noiseless conditional M0 recovery, not experimental accuracy or proof of a global optimum/uniqueness.

## Matrix and frozen settings

Cases `A_D47`, `B0`, `A_Yp`; registered seeds `2026102601`, `2026102602`. The completed A_D47/seed 2026102601 is preserved under P6 v1 and is not repeated. This package runs the five remaining pairs, one at a time, each from a fresh deterministic bounds-uniform population and independent bounds-uniform local starts derived from that seed. Previous recovered values/populations are never used as starts.

- DE: maximum 1000 generations, `tol=1e-8`, `atol=0`, vectorized deferred updating, no polishing; unchanged SciPy convergence test.
- Population size 56; unchanged loss, scales, bounds, three film templates, 501-point cavity scan, local rules, 100-evaluation cap, P3 observations and instrument/source/reference inputs.
- Single RTX4090; per-block soft budget 3300 s, hard timeout 3495 s; no concurrent duplicate.
- P3 observations remain read-only. Truth is not exposed to the fit runner and is not used to seed the search.

## Package identity

- Local code: `work/02_analysis_code/receiver_roi_integration_20261028_p6_v3/`
- Local result root: `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v3/run_20261028_04/`
- Cloud code: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v3/`
- Cloud result root: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v3/results/run_20261028_04/`
- `frozen/` contains the four frozen model source files needed by the P4 adapter. All code, config, frozen dependencies and this reproduction note are hashed in `package_manifest.json`.

P6 v2 is retained as a failed packaging attempt: its package omitted `frozen/seven_backend.py` and the fit exited before any model evaluations. The failure receipt remains in `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v2/run_20261028_03/`.

## Reproduction commands

Regenerate the local manifest and statically parse Python sources:

```powershell
python work/02_analysis_code/receiver_roi_integration_20261028_p6_v3/code/freeze_package.py
```

Before launching each pair, verify cloud machine ID, persistent disk UUID, GPU UUID, package manifest, process list, shared lock, case output, and receipt. The static checker validates all P3 identities/shapes/closure and package files. After synchronization and static checks, run one registered pair:

```bash
bash /mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v3/code/launch_p4.sh B0 2026102601
```

Wait for that pair's terminal receipt, copy all case and receipt files locally, compare SHA-256 values, and only then proceed to the next registered pair. Preserve all failures; use a new package version for any source change.

## Interpretation

Report DE convergence per case/seed separately from local solver success, output integrity, numerical qualification, and physical validity. Do not score truth until all fits are sealed and integrity-audited. Existing M_R spatial calibration remains unsupported because only three anchor summaries exist, not independent full-band calibration arrays.
