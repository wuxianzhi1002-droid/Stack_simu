# Reproduction — fiber1 1 nm pilot manifest audit v3

V3 checks the corrected f1pilot v4 manifest. It independently re-reads the frozen 2 nm prefix, recomputes assigned, true risk, exception, and adjacent-order keys for every wavelength, then compares exact task sets and provenance roles.

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_manifest_roles_v3.py
```

Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/manifest_audit.json`. No ray tracing is performed.
