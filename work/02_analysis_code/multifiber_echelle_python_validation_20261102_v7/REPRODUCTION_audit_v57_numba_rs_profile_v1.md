# Reproduction: Numba/direct-RS full map and profile audit

- Code: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_rs_profile_v1.py`.
- Reads only the saved full Numba p201 node-01 map, the immutable direct-RS p201 node-01 NPZ, its checkpoint metadata and the Numba run result; fails closed if the map shape or complete-run status is missing.
- Reconstructs the same calibrated detector projection and 9 µm bins; compares every 201×201 pixel and every extracted profile bin. Uses corrected right half-height interpolation `x_R + (y_R-h)(x_{R+1}-x_R)/(y_R-y_{R+1})`.
- Command (after Numba full-map replay completes): `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_rs_profile_v1.py`.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/profile_audit_v1/`.
- Status: static code saved; no result until the full map is complete. This is a numerical equivalence audit of one existing p201 node only, not optical acceptance or full-band convergence.
