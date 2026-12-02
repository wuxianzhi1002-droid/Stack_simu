# Corrected v1/v2 handoff margin audit v2

The audit streams the frozen v1/v2 handoff JSONL outputs, recomputes pixel margins from `detector_xy_mm` with `(36.864 - max(abs(x_mm), abs(y_mm))) / 0.009`, compares same fiber/wavelength keys, and verifies identical rho=1 shared directions. It deliberately does not use legacy `edge_margin_px`.

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v2.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v2.py
```

Inputs: v1/v2 `groups.jsonl` SHA values are written into `summary.json`. Output is a corrected finite-sample audit only; the old interior grids are nonnested and this does not establish continuous NA/wavelength coverage.
