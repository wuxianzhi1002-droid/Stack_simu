# Reproduction: f1 1nm pilot completion audit v1

From repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_1nm_pilot_v4_completion_v1.py
```

The audit streams `order_samples.jsonl`, validates input and checkpoint hashes, 20,819 records, 401 ordered 1nm cells, exception classification, and coverage binding. Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4_completion_audit_v1/result.json`. Python standard library only. L1 integrity check only; f1 finite geometry, no full-band acceptance.
