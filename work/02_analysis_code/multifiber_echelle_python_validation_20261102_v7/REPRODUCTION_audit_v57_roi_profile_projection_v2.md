# Reproduction: corrected ROI/cross-strip profile audit v2

Run from repository root:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v2.py
```

Reads existing complete 37-node, 365.5 nm, m61, f5 p101/p201 weighted pixel maps; preserves v1 and writes `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v2/result.json`. It checks exact central-map overlap, uses the same fixed 101 dispersion columns while varying cross-dispersion widths 31/51/101/151/201 rows, and reports both legacy and corrected half-height crossings. The corrected formula is `x_i + (half-y_i)*(x_{i+1}-x_i)/(y_{i+1}-y_i)` on the descending right side. This remains a one-point aperture-sensitivity diagnostic, not a frozen fullband extraction result.
