# Reproduction: 1 nm candidate manifest vs complete 2 nm all-order hit audit

Purpose: compare the frozen 1 nm v1 manifest's 4,481 assigned plus assigned plus adjacent-expanded task keys (8,421 total expanded keys) against exact 2 nm all-order detector-hit masks. This is a finite sampled-geometry omission audit, not a full-band acceptance calculation.

## Inputs and identity gates

- Candidate manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1/task_manifest.json`; SHA256 `2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706`.
- All-order JSONL: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/order_samples.jsonl`; complete 75,375 rows, 547,767,056 bytes; checkpoint and summary bind SHA256 `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4`.
- Checkpoint `stage=complete`; expected row count=75,375; per-order schema contains 37 source nodes ×16 sampled NA directions, integer acceptance masks, and first-loss counts.
- The scanner computes the source row hash while streaming; it aborts if row count, row key uniqueness, node/direction structure, masks, first-loss totals or hash differs.

## Commands

From repository root, run the no-scan preflight:

```powershell
python -B work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_candidate_v1_vs_allorder_hits_v1.py --preflight-only
```

To execute the stream audit (one Python process, no simulation/ray tracing):

```powershell
python -B work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_candidate_v1_vs_allorder_hits_v1.py --run
```

For the recorded run the process was launched BelowNormal priority on one process, with stdout/stderr captured in the audit output directory. Requirements: project Python and standard library only; no new packages.

## Measurements

For each 2 nm all-order row, a sampled detector hit is defined only as a nonzero union of the saved 16-bit direction masks over the 37 source nodes. The audit compares exact `(fiber, wavelength, order)` keys to the 1 nm v1 expanded manifest, categorizes omitted hit orders by assigned/adjacent/nonadjacent status, counts legacy `first_loss_counts.exception` separately, validates the manifest's assigned schedule orders against each all-order row's candidate flag, and emulates the later v4 risk/exception/adjacent task closure for exact even-grid rows. It writes omitted hit and unclassified legacy-exception keys as separate JSONL sidecars.

## Limits

The source scan samples 2 nm wavelengths and 16 NA directions over 37 source nodes. It cannot establish odd-nm or continuous-NA behavior, diffraction efficiency, PSF/LSF, fixed extraction, or mechanical-body obscuration. Legacy all-order `exception` counts are not classified by this audit; they are not detector hits. The v1 runner stores arbitrary ray exceptions as `state=exception`, and its coverage reducer only unions `in_array` masks: these exceptions do not inflate accepted counts, but the aggregate summary does not separate them. The audit does not use `min_edge_margin_px`, which has a known units defect.
