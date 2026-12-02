# Reproduction: partial all-order exception classification

This diagnostic freezes the currently persisted exception keys from the live 2 nm all-order JSONL, then re-traces all 37 source nodes × 16 angular samples for each frozen key. It writes a manifest, checkpoint, classified rows, and summary under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_exception_partial_classification_v1/`. It never edits the main scan files.

Run from repository root:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_partial_allorder_exceptions_v1.py --snapshot-only
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_partial_allorder_exceptions_v1.py
```

The snapshot is append-only and records the exact source-prefix hash, row/key checks, scan checkpoints before and after reading, and whether the file was stable. The result is explicitly partial even if every frozen exception is classified; a separate full-scan, hash-gated classifier remains required. Classification distinguishes `ValueError: nonpropagating grating order` from unclassified exceptions and returned states.
