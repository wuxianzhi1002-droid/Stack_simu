# Reproduction: v57 m61 tilted-plane smooth RS Gauss-Legendre radial sequence

- Runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v8_GL.py`
- Purpose: independent quadrature convergence at fixed v57 f5/m61/node21/365.5 nm, exact tilted detector plane, fitted degree-8 map/OPD/J, and fixed nphi=4096.
- Integral: polar area integral over normalized source-direction disk; Gauss-Legendre nodes/weights on r∈[0,1] with Jacobian r, uniform midpoint azimuth. Compare NR=128,256,512. No dependencies installed.
- Command from repository root: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v8_GL.py`
- Result: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v7_GL/result.json`.
- Same input table and physical fit as v6/v7. This remains a single point-source line-profile numerical diagnostic; not full-core or fullband qualification.
