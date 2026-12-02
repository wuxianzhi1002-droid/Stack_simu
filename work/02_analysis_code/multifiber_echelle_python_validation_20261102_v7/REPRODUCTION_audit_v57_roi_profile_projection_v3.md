# Reproduction: corrected ROI/cross-strip profile audit v3

This preserves v2, whose completeness guard referenced the metadata subobject instead of the result's top-level node counts and therefore stopped before producing output. V3 corrects that gate and writes a new output directory.

Run from repository root:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v3.py
```

Reads complete 37-node, 365.5 nm, m61, f5 p101/p201 weighted pixel maps; preserves v1/v2 and writes `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v3/result.json`. It checks exact central-map overlap, varies cross-dispersion strip width over 31/51/101/151/201 rows while holding 101 dispersion columns, and reports both old and corrected right half-height crossing formulas. This is a one-point aperture-sensitivity diagnostic, not a frozen fullband extraction result.
