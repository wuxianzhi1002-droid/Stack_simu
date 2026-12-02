# Reproduction: v16 body to v57 geometry binding audit

Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v16_bodies_vs_v57_binding_v1.py`

Existing environment: Python + NumPy only. Read-only inputs: v16 `surface_table.json`, `finite_bodies.json`; v57-bound `prescription_table_v57.json`, `input_binding.json`. No OpticStudio, network or dependency install. It compares named optical surface poses directly and fits one least-squares rigid transformation across shared named surfaces. Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v16_body_binding_audit_v1/summary.json`. This checks whether the v16 prism hull can be transferred; it does not establish any actual v57 housing geometry.
