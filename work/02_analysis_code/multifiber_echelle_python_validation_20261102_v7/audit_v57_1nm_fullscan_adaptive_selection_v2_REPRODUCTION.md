# v57 1 nm full-scan adaptive selection audit v2

Version 2 fixes the final state-counter aggregation in v1; v1 and its failure log are retained unchanged.

Run from repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_1nm_fullscan_adaptive_selection_v2.py --scan-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1 --out work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_1nm_final_adaptive_selection_audit_v2
```

It validates the completed checkpoint and all three bound products, exact task keys, node/direction masks, and reconstructs assigned versus expanded per-ray unions. It selects endpoint, handoff neighbors, incomplete assigned coverage, lowest accepted margin and abrupt-coverage-change points for later optical follow-up. No ray tracing is executed. Python standard library only; outputs are `result.json` and `gpu_adaptive_plan.json`. The selection is finite-grid geometry screening only and does not prove optical/FWHM acceptance or continuous-domain coverage.
