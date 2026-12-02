# Reproduction: all-order legacy exception classification v1

Read-only preflight:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py --preflight
```

Full classification (requires the completed, hash-bound scan):

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py --classify
```

The script scans saved all-order rows, identifies ray directions encoded as legacy `exception`, re-traces each exception group using the same v57 trace function, separates `ValueError: nonpropagating grating order` from unclassified/mixed outcomes, and saves resumable per-group JSONL/checkpoints. Existing Python, NumPy, and project trace code are used. Output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_exception_classification_v1/`. The classification does not prove physical obstruction or optical throughput.
