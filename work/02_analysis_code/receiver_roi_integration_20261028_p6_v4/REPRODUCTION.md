# P6 v4 — extended DE convergence follow-up

## Scope

Separate convergence follow-up for the frozen seven-parameter M0 fit, using the unchanged SciPy stopping test and a 1000-generation cap. Formal P4 v5 remains six fits at the 60-generation cap; those outputs are preserved separately and are not rewritten. This follow-up asks whether the same fits satisfy the DE convergence criterion when given more generations; it does not establish experimental accuracy, model adequacy, or uniqueness.

The user directed that the task continue and code-fix attempts not be arbitrarily capped. This independent package corrects the prior P6 packaging failures: v2 omitted frozen sources and exited before model evaluation; v3 included frozen sources but omitted the four model/instrument data inputs and exited before DE. Both failures and receipts remain preserved. V4 includes all required frozen sources and known-only/instrument/reference inputs, each frozen in the package manifest.

## Matrix and protocol

Cases `A_D47`, `B0`, `A_Yp`; seeds `2026102601`, `2026102602`. A_D47/seed 2026102601 already completed in P6 v1 and is not repeated. Five remaining registered case/seed pairs run serially. Every fit uses fresh deterministic bounds-uniform starting populations/starts derived from its seed; no recovered parameters or previous population is reused.

- DE maximum 1000 generations, `tol=1e-8`, `atol=0`, `vectorized=True`, `updating=deferred`, `polish=False`; SciPy convergence criterion unchanged.
- Population 56; same objective, bounds, loss/scaling, film templates, cavity scan, local fit settings, P3 inputs, and model/instrument/reference identity as P4 v5.
- One RTX4090, one case/seed at a time, soft budget 3300 s and hard timeout 3495 s per block.
- A run reaching generation 1000 without the SciPy criterion is nonconverged; no extra generations or continuation beyond that cap.
- Generation truth is not passed to the optimizer. Score truth only after all fit outputs are sealed and integrity-audited.

## Reproduction paths

- Local source/package: `work/02_analysis_code/receiver_roi_integration_20261028_p6_v4/`
- Local outputs: `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v4/run_20261028_05/`
- Remote package: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v4/`
- Remote results: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v4/results/run_20261028_05/`
- Manifest identity: `package_manifest.json`; verify its SHA and all listed files before every launch.

Regenerate the local manifest and run local syntax/static checks before sync. After cloud identity, disk, GPU, package, P3 input, process, receipt and lock checks, launch one registered pair with:

```bash
bash /mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v4/code/launch_p4.sh B0 2026102601
```

Wait for the terminal receipt, collect every case and receipt artifact, compare local/cloud SHA-256 values, and only then launch the next pair. Preserve all prior failures; changes to source must use another package version. P6 convergence results remain separate from P4 v5.

## Limitations

Report DE convergence, local solver success, integrity, and numerical/scientific qualification separately. The calculation is noiseless conditional M0 recovery, not an experimental accuracy statement. M_R remains unsupported without independent full-band spatial calibration arrays.
