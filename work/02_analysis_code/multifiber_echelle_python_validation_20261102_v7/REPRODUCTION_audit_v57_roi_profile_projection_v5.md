# Reproduction: corrected ROI/cross-strip profile audit v5

V2–v4 were stopped by incorrect JSON field locations before writing results; all failed versions are preserved and emitted no result. V5 reads the 37-node counts from the result top level and reconstructs the projection origin from saved detector pixel-center indices.

Run from repository root:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v5.py
```

Reads complete 37-node, 365.5 nm, m61, f5 p101/p201 maps. It checks central-map overlap, varies cross-dispersion widths 31/51/101/151/201 rows while holding 101 dispersion columns, and reports legacy and corrected right half-height crossings. Output is under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v5/result.json`. This remains a single-anchor extraction-window sensitivity diagnostic.
