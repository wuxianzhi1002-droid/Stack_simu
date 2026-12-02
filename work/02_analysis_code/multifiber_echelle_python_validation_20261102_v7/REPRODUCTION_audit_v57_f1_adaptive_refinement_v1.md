# Reproduction: f1 adaptive refinement audit v1

Run from repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_adaptive_refinement_v1.py
```

The audit binds the completed selection manifest, task manifest, JSONL rows, summary and checkpoint; verifies exact planned task keys, 37 unique source nodes, 16 directions/node, 16-bit masks and direction-state totals. It computes per-task weighted acceptance and selected-order finite-grid unions by wavelength. Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_adaptive_refinement_audit_v1/result.json`. Standard library only. This is an integrity/finite geometry audit, not an acceptance result; no edge margin can be reconstructed because per-ray detector XY was not stored.
