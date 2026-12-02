# Phase 3 Jacobian identifiability diagnostics

- Scope: diagnostic only; Phase 3 numerical implementation remains frozen.
- Phase 3 cases: 20
- Near-zero angle sweep points: 19
- Conclusion classification: **Case A, Case B, Case C**

## (a) GPU numerical consistency

- Angle maximum relative L2 error: `1.689e-06`
- Angle minimum cosine similarity: `1.000000000000`
- Angle maximum absolute difference: `3.436e-06`
- Undefined zero-reference Angle cases: `1`
- These quantities compare the current formal CPU center difference with the unchanged B=13 GPU path.

## (b) Angle local sensitivity

- Existing-case ||J_Angle|| range: `0.000e+00` to `2.678e+02`
- Sweep ||J_Angle|| at 0 deg: `0.000e+00`
- Sweep log-log slope of ||J_Angle|| versus |theta|: `0.999995` (R2 `1.000000`)
- Approximate-cosine threshold: `0.99999`
- Case A supported: **True**.

## (c) Air-Angle column correlation

- Existing-case maximum |rho_Air_Angle|: `0.999999974061`
- Strong-correlation threshold: `0.99`
- Case B supported: **True**.

## (d) Overall Jacobian conditioning

- Existing-case cond(J) range: `1.025e+05` to `7.379e+07`
- Existing-case smallest singular value range: `0.000e+00` to `2.415e-02`
- Existing-case numerical-rank range: `5` to `6`
- Case C supported: **True**.
- cond(J) is primary. cond(J^T J) is retained only as a squared, less stable reference.
- The reported conditioning uses the unchanged physical parameter units, so it is coordinate-scale dependent.

## Angle sweep

| angle (deg) | ||J_Angle||2 | rho_Air_Angle | cond(J) | smallest singular value | relative L2 | cosine | zero reference |
|---:|---:|---:|---:|---:|---:|---:|:---:|
| 0.0e+00 | 0.000e+00 | undefined | undefined | 0.000e+00 | undefined | undefined | True |
| -1.0e-05 | 2.907e-02 | 0.999999 | 7.466e+07 | 3.759e-05 | 1.948e-03 | 0.999998101891 | False |
| 1.0e-05 | 2.907e-02 | -0.999999 | 7.466e+07 | 3.759e-05 | 6.256e-06 | 0.999999999982 | False |
| -3.0e-05 | 8.712e-02 | 1.000000 | 1.913e+08 | 1.467e-05 | 1.907e-04 | 0.999999981843 | False |
| 3.0e-05 | 8.712e-02 | -1.000000 | 1.913e+08 | 1.467e-05 | 2.184e-06 | 0.999999999998 | False |
| -1.0e-04 | 2.906e-01 | 1.000000 | 1.302e+08 | 2.156e-05 | 2.727e-04 | 0.999999998889 | False |
| 1.0e-04 | 2.906e-01 | -1.000000 | 1.302e+08 | 2.156e-05 | 6.287e-07 | 1.000000000000 | False |
| -3.0e-04 | 8.716e-01 | 1.000000 | 5.620e+07 | 4.993e-05 | 2.162e-07 | 1.000000000000 | False |
| 3.0e-04 | 8.716e-01 | -1.000000 | 5.620e+07 | 4.993e-05 | 2.126e-07 | 1.000000000000 | False |
| -1.0e-03 | 2.905e+00 | 1.000000 | 1.796e+07 | 1.563e-04 | 7.740e-08 | 1.000000000000 | False |
| 1.0e-03 | 2.905e+00 | -1.000000 | 1.796e+07 | 1.563e-04 | 6.059e-08 | 1.000000000000 | False |
| -3.0e-03 | 8.716e+00 | 1.000000 | 6.017e+06 | 4.664e-04 | 2.103e-08 | 1.000000000000 | False |
| 3.0e-03 | 8.716e+00 | -1.000000 | 6.017e+06 | 4.664e-04 | 1.959e-08 | 1.000000000000 | False |
| -1.0e-02 | 2.905e+01 | 1.000000 | 1.806e+06 | 1.554e-03 | 6.208e-09 | 1.000000000000 | False |
| 1.0e-02 | 2.905e+01 | -1.000000 | 1.806e+06 | 1.554e-03 | 5.907e-09 | 1.000000000000 | False |
| -3.0e-02 | 8.716e+01 | 1.000000 | 6.176e+05 | 4.546e-03 | 2.333e-09 | 1.000000000000 | False |
| 3.0e-02 | 8.716e+01 | -1.000000 | 6.176e+05 | 4.546e-03 | 2.228e-09 | 1.000000000000 | False |
| -1.0e-01 | 2.906e+02 | 1.000000 | 5.993e+05 | 4.709e-03 | 1.354e-09 | 1.000000000000 | False |
| 1.0e-01 | 2.906e+02 | -1.000000 | 5.993e+05 | 4.709e-03 | 1.236e-09 | 1.000000000000 | False |

## Figures

- `phase3_identifiability_figures/figure1_angle_norm_vs_abs_angle.png`
- `phase3_identifiability_figures/figure2_angle_relative_error_vs_abs_angle.png`
- `phase3_identifiability_figures/figure3_air_angle_correlation_vs_abs_angle.png`
- `phase3_identifiability_figures/figure4_condition_number_vs_abs_angle.png`
- `phase3_identifiability_figures/figure5_column_norm_comparison.png`

## Frozen scope

No parameterization, angle definition, finite-difference step, bounds, residual scaling, strict response, ILS, optimizer, scipy least_squares, JAX, autodiff, or Phase 4 changes were made.

## Scaled Jacobian diagnostics

The formal V10 local optimizer explicitly uses `x_scale=1.0`, but least_squares acts on `[0,1]^6` solver coordinates rather than physical units. Therefore the effective diagnostic scales are `x_scale * d(physical)/d(solver)`: bounds spans for Air/films and the exact local derivative of the formal Angle square-root map.

- Scaled diagnostics defined: `19/20`
- Finite raw/scaled condition comparisons: `18/20`
- Raw finite cond(J) range: `1.025e+05` to `7.379e+07`
- Scaled finite cond(J_scaled) range: `2.301e+06` to `3.643e+09`
- Median cond(J_scaled)/cond(J): `4.186e+01`
- Maximum cond(J_scaled): `3.643e+09`
- Minimum scaled numerical rank: `5`
- Minimum scaled smallest singular value: `0.000e+00`
- The exact Angle lower bound has an infinite derivative under the unchanged square-root solver map, so its scaled SVD is reported as undefined rather than clipped.
- Scaling does not reduce the condition number; for the valid cases it generally increases it. The raw physical-unit mismatch therefore does not explain the observed ill-conditioning.
- `rho_Air_Angle` is unchanged by positive single-column scaling and remains as high as `0.999999974061`. Air-Angle structural non-identifiability remains present.
- Conclusion: parameter units contribute to the numerical value of cond(J), but the persistent near-collinearity and poor scaled singular spectrum show that the dominant degeneracy is structural, not a units-only artifact.

No parameterization, bounds, residual, finite-difference step, strict response, ILS, or optimizer setting was changed.
