# v57 primary-NA stratified selector v4

Run from repository root with Python 3.12.4:

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v4.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v4.py
```

This is an output-isolated revision of selector v3. It includes the actual saved `top50_minimum` role in addition to edge and handoff roles. It snapshots each JSONL by its initial byte count, truncates any partial trailing row, and records the complete-prefix SHA. Candidate acceptance counts every candidate-order node-direction; no detector intersection is rejected and counted separately. Margin uses `(36.864-max(abs(x_mm),abs(y_mm)))/0.009`; absent margin is JSON null.

As with v3, it only selects groups. It does not trace rays. It reports per-fiber endpoint availability and can create a partial manifest while input runners are still active. Do not interpret that as five-fiber completion unless the manifest explicitly shows both exact 200nm and 600nm edges for all fibers. The prior v3 and its fixed-prefix manifest are preserved.
