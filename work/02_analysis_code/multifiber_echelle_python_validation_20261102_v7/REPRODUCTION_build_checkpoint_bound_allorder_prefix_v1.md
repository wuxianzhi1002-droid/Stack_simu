# Checkpoint-bound all-order prefix v1

Purpose: preserve the immutable prefix whose content hash is recorded by the source all-order checkpoint, excluding any JSONL tail appended after that checkpoint.

Command (from repository root):

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_checkpoint_bound_allorder_prefix_v1.py --snapshot work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T154350/attempt_02 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T154350_44350
```

Environment: existing project Python (`D:\Users\wuxianzhi\anaconda3\python.exe`); stdlib only. Inputs: snapshot `order_samples.jsonl`, `checkpoint.json`, `snapshot_manifest.json`, and v60 source-node weights. Parameters come from checkpoint row count and checksum; output path must not already exist. The script copies exactly the checkpoint row count, verifies its SHA256 against `checkpoint.order_samples_sha256`, validates the source snapshot full-file hash against its manifest, and records excluded tail-row count. It computes finite-grid any-order geometric union only for complete fiber/wavelength groups. No random seed is used.

Outputs: checkpoint-bound JSONL, `bound_prefix_manifest.json`, and `coverage_audit.json` in the requested output directory. Validation status is reported in the manifest; geometry is finite 37-core-node × 16-angle sampling at the source 2nm grid and does not certify continuous coverage, order efficiency, physical reception, or FWHM.