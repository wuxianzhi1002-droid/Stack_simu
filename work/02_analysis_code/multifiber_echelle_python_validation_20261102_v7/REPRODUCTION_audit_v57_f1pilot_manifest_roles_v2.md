# Reproduction — fiber1 1 nm pilot manifest audit v2

V2 preserves v1 and fixes its indentation error before use. It independently re-reads the frozen fiber1 2 nm prefix, recomputes noncandidate-hit and exception parent orders, derives all 401 wavelength assignments plus risk/exception/adjacent-order expansion, and compares exact task keys and role labels with the pilot v3 manifest.

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_manifest_roles_v2.py
```

Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v3/manifest_audit.json`. Python standard library only; no ray tracing.
