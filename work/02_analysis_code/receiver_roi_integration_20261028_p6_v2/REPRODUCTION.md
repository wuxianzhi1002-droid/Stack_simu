# P6 v2 — extended DE convergence follow-up

## Scope and separation from formal P4

This independent follow-up extends the DE cap to 1000 generations to determine whether the same frozen M0 fits meet the unchanged SciPy stopping criterion. It is a separate follow-up protocol; it does not rewrite or replace the formal P4 v5 six-fit record, whose cap was 60 and whose six DE runs did not converge within that cap. The already completed P6 v1 A_D47/seed `2026102601` is preserved separately and is not duplicated here. This v2 run contains only the five remaining registered case/seed pairs.

The scientific question is convergence behavior under a larger DE iteration allowance, not experimental accuracy, model adequacy, or uniqueness. A convergence flag is reported per case/seed. If a fit reaches 1000 without the frozen SciPy criterion, record nonconvergence; do not silently extend the cap or resume it. Any further cap change requires a new explicit scope decision.

## Frozen settings

- Cases: `A_D47`, `B0`, `A_Yp`; seeds: `2026102601`, `2026102602`.
- Population: 56 fresh bounds-uniform candidates derived from the registered seed; four independent bounds-uniform local starts. No fitted values/populations from earlier runs are starts.
- DE: at most 1000 generations, `tol=1e-8`, `atol=0`, `updating=deferred`, `vectorized=True`, `polish=False`; SciPy convergence rule unchanged.
- Local stage: original three film templates, 501-point cavity profile scan, at most 12 deduplicated candidates, original local bounds/tolerances and 100-evaluation cap.
- Bounds and frozen P3 observation/source/material/instrument/reference identities are those in `p4_cases.json`; sample/reference processing and loss are unchanged.
- One GPU and one case/seed at a time. Soft budget 3300 s; hard timeout 3495 s. Do not interrupt an active block or launch a duplicate. A soft-budget stop may be resumed only from that same pair's verified continuation and checkpoint, under this exact frozen P6 v2 package, within the same total approved per-block budgets.

## Package and output identity

- Local package: `work/02_analysis_code/receiver_roi_integration_20261028_p6_v2/`
- Local results: `work/04_results_and_datasets/receiver_roi_integration_20261028_p6_v2/run_20261028_03/`
- Remote package: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v2/`
- Remote output root: `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v2/results/run_20261028_03/`
- Frozen package manifest SHA-256 is stored in the local/remote `package_manifest.json`; verify identity before each run.

## Reproduction

From the local package, regenerate the deterministic code manifest with the configured project Python:

```powershell
python work/02_analysis_code/receiver_roi_integration_20261028_p6_v2/code/freeze_package.py
bash -n work/02_analysis_code/receiver_roi_integration_20261028_p6_v2/code/launch_p4.sh
bash -n work/02_analysis_code/receiver_roi_integration_20261028_p6_v2/code/locked_run_p4.sh
```

After explicit package synchronization and remote static verification, launch one registered pair at a time:

```bash
bash /mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261028_p6_v2/code/launch_p4.sh B0 2026102601
```

Repeat only for the remaining pairs, checking the previous receipt, process, shared lock, continuation, and output before each launch. The complete target matrix for this follow-up is the six registered pairs, with A_D47/seed `2026102601` already archived under P6 v1 and not repeated in v2. Store each pair's terminal receipt and outputs under `run_20261028_03/`; preserve failures and do not overwrite prior runs.

## Validation limits

Static validation, GPU execution, DE convergence, local least-squares success, output integrity, and scientific validity are separate claims. Do not score against sealed truth until fit outputs are sealed and integrity-audited. If scoring is later performed, label it conditional noiseless M0 recovery; finite search is not experimental precision or a global uniqueness certificate. The M_R path remains unsupported without independent full-band spatial calibration arrays.
