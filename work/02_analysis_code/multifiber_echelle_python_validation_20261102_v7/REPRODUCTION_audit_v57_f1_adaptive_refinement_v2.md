# Reproduction: f1 adaptive refinement audit v2

Run from repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_adaptive_refinement_v2.py
```

The audit binds the completed plan manifest, task manifest, JSONL rows, summary, checkpoint, and 1nm pilot coverage; verifies exact task keys, full 37×16 node/direction masks, and state totals. It reports per-order fractions, finite adjacent-order unions, and direct 0.0625nm results at matched integer wavelengths versus the 1nm pilot assigned-order union. Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_adaptive_refinement_audit_v2/result.json`. It cannot establish detector margin because per-ray XY was not retained. Standard library only; finite sampled geometry only, not acceptance.
