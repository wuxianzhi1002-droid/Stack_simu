# Reproduction: v57 selected-node direct-RS sampling/window diagnostic v1

- Script: `v57_direct_tilted_RS_single_node_convergence_v1.py`
- Runtime: repository Python with NumPy/SciPy and the same scalar direct-RS model as v6.
- Inputs: v57 wavefront ray model and v60 fiber5 37-node source table; the selected node IDs are subset from that table, not reweighted as full core.
- Command format: `python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1.py NR NPHI PATCH NSUB NODE_IDS`
- Intended diagnostics: compare node19 at `(32,64,401,3)` vs `(64,128,401,3)` for pupil convergence and `(32,64,401,3)` vs `(32,64,801,3)` for window sensitivity.
- Outputs: separate files under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1/`; each checkpoint labels itself as selected-node diagnostic, never full-core.
- Limits: one wavelength/order/fiber and selected source point only. This does not meet the full-core resolution objective.
