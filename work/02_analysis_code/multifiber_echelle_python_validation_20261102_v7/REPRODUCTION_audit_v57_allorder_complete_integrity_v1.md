# Reproduction: completed v57 all-order integrity audit

Run from repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_complete_integrity_v1.py
```

The read-only audit streams the completed `order_samples.jsonl` and `coverage_by_fiber_wavelength.jsonl`, verifies SHA256 bindings against checkpoint and summaries, checks all 75,375 `(fiber, wavelength, order)` keys, 37 nodes ×16-bit direction masks and compressed state totals, then independently recalculates finite all-order and schedule-candidate union fractions from masks. It does not use legacy margin fields, which are known invalid. Output is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_complete_integrity_audit_v1/result.json`. Python standard library only. Geometry screen only; no continuous-domain, physical obstruction, efficiency, diffraction or FWHM claim.
