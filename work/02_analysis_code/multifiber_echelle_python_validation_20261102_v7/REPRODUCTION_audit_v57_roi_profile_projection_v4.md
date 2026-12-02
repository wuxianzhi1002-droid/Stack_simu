# Reproduction: corrected ROI/cross-strip profile audit v4

V2 stopped because the completeness guard read node counts from the wrong JSON level; v3 corrected that guard but expected a center-coordinate field absent from the v6 metadata. Both failed versions are preserved and emitted no result. V4 reconstructs the fixed projection origin from the saved detector pixel-center indices and 9 µm pitch, matching the v6 audit method.

Run from repository root:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v4.py
```

Reads complete 37-node, 365.5 nm, m61, f5 p101/p201 maps. It checks central-map overlap, varies cross-dispersion widths 31/51/101/151/201 rows while holding 101 dispersion columns, and reports legacy and corrected right half-height crossings. Output is under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v4/result.json`. This remains a single-anchor extraction-window sensitivity diagnostic.
