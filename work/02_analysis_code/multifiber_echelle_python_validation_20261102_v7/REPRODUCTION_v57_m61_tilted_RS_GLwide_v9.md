# Reproduction: v57 m61 tilted-plane smooth RS wide GL line diagnostic

- Runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v9_GL_wide.py`
- Input/optical candidate: v57, fiber5/node21, 365.5 nm, order61; same source table, degree8 fitted ray map/OPD and Jacobian as the preceding local run.
- Quadrature: radial Gauss-Legendre on r∈[0,1] with polar `r dr dphi`; azimuth uniform midpoint Nphi=4096; NR=128/256/512. Detector coordinates are the actual tilted fixed-array plane; output scan is −1000…+1000 µm in 10 µm increments. This is broad peak/domain screening only.
- Embedded control: for each quadrature level, checks the mapped pupil-power identity `sum(|E_pupil|^2 dA)=sum(dΩdisk)` using `E_pupil=1/sqrt(J_surface)` and `dA=J_surface dU dV`; explicitly does not claim 1D profile area is total flux or full 2D Parseval.
- Run from repository root: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v9_GL_wide.py`
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v8_GL_wide/result.json`.
- No dependencies installed. Result remains point-source local model diagnostic, not full-core/fullband or fixed-pixel extraction qualification.
