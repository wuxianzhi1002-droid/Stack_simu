# v57 candidate manifest vs full all-order hit audit v2 (2026-11-03)

## Purpose and scope
Compare the frozen 1 nm candidate±adjacent task set against the hash-bound completed 2 nm all-order geometry rows. The all-order dataset samples 37 core nodes × 16 directions at even wavelengths only. This is a finite-grid geometry audit; it does not prove continuous-band/NA coverage, detector efficiency, extraction FWHM, or physical-body obstruction.

## Execution
From repository root, using project Python:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -m py_compile 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_candidate_v1_vs_allorder_hits_v2_even_alignment.py'
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_candidate_v1_vs_allorder_hits_v2_even_alignment.py' --preflight-only
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_candidate_v1_vs_allorder_hits_v2_even_alignment.py' --run
```

The production run was single-process, Windows `BelowNormal`, with stdout/stderr redirected to its run-specific directory. No simulation processes are started or modified.

## Inputs and checks
- Candidate manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1/task_manifest.json`, frozen SHA256 `2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706`; 4,481 assigned and 8,421 expanded `(fiber, wavelength, order)` tasks, 200–600 nm at 1 nm.
- All-order source: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/order_samples.jsonl`, exactly 75,375 rows, 547,767,056 bytes, SHA256 `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4`; checkpoint and summary bind the same digest.
- v2 compares schedule-assigned order flags only at wavelengths actually present in the 2 nm source (even λ). It explicitly counts 1,000 odd-λ fiber pairs as not comparable instead of mismatches.
- Each row is checked for 37 distinct core node IDs, 16 directions/node, mask/popcount consistency, and first-loss counts summing to 16. Legacy exceptions are recorded separately and are not treated as hits or confirmed losses.
- Omitted-hit and exception sidecar digests are stored under separate field names.

## Validation level
L1: syntax, preflight, full row count/schema/unique key and SHA checks. L2: finite sampled set comparison only. No L3 scientific acceptance result.
