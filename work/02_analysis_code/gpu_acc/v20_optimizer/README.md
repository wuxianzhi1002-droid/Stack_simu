# V20 independent residual-pool marginalization

- Generates 32 calibration-residual curves locally with the unchanged V18 high-order mechanism and disjoint seeds.
- Freezes the pool before a post-generation oracle-exclusion audit.
- Fits only the original five structural parameters.
- Uses the unchanged strict wavelength-coordinate TMM/source/QE/ILS response for every pool component.
- Marginal objective: `-log(sum_m w_m exp(-C_soft_l1(p,r_m)))`, computed with stable log-sum-exp.
- Global DE is vectorized/deferred; nuisance pairs are GPU chunked at 256.
- Local scalar marginal NLL uses L-BFGS-B with a GPU B=11 center-difference gradient.
- The GPU runner never reads `spectrometer_axis_high_order_error_nm`. Truth structure is loaded only after fitting and ranking.
