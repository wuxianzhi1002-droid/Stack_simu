# Reproduction: v57 fiber1 assigned-order 32-direction refinement v1

- Script: `refine_v57_assigned_order_angle32_v1.py`
- Runtime: repository Python/NumPy plus frozen v57 geometric trace model.
- Inputs: v4 pilot trace function and v60 37-node fiber1 source table.
- Sampling: angle rule increases azimuth from 8 to 16 at radial order 2 (16→32 directions), same NA radius and same 37 area-weighted core nodes.
- Cases: m97 at 226.5, 226.9375, 226.94844649, 227.0 nm; m96 at 229.0, 229.25, 229.28638746, 229.3125 nm.
- Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_assigned_order_angle32_v1.py`
- Output directory: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_angle32_check_v1/`.
- Limits: discrete source/angle coverage only; not continuous NA proof, diffraction/LSF or FWHM acceptance.
