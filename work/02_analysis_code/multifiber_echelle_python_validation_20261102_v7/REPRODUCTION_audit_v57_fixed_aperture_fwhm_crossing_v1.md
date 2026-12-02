# Reproduction: fixed-aperture FWHM crossing correction audit

Run from repository root:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fixed_aperture_fwhm_crossing_v1.py
```

The script reads completed per-node NPZ pixel maps/profiles from the p101 and p201 400 nm, order 56, fiber 5 calibration pilots; it does not read or write the active solver checkpoints. It reproduces the legacy crossing formula, computes corrected left/right half-height crossings after sorting the coordinate axis, and reports per-node and area-weighted partial-core profiles for each ROI plus a shared-node comparison. Outputs use a timestamped JSON file under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_fwhm_crossing_audit_v1/`. Results remain crop and sampling diagnostics, not a frozen instrument extraction rule or acceptance result.
