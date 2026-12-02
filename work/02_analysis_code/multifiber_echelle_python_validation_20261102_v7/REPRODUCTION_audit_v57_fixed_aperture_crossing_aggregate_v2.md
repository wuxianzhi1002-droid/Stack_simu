# Reproduction: saved-profile right-crossing audit

Run from the STACK_simu repository root:

```powershell
python -X utf8 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fixed_aperture_crossing_aggregate_v2.py
```

Uses the existing p101 and p201 node NPZ files from f5/400 nm/m56, reads their profile axes, projected profiles, weights, checkpoint node lists, and hashes; it performs no optical tracing. It compares the legacy incorrect right-half interpolation with a corrected bracket-checked interpolation on the same common node IDs and weighted profiles. Dependencies: Python 3, NumPy. Output is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_fwhm_crossing_audit_v2/aggregate_crossing_audit_current.json`. Results are diagnostic only; the ROI is a finite square and does not constitute the frozen taskbook extraction LSF.
