# Reproduction: adaptive v57 fiber1 assigned-order 0.25 nm coverage refinement v1

- Script: `refine_v57_f1_assigned_order_coverage_025nm_v1.py`
- Runtime: repository Python with NumPy and the frozen v57 ray model.
- Inputs: frozen `v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py` trace function, `wavefront_huygens_pilot.py`, candidate branch schedule, and v60 37-node source table.
- Scope: 219–231 nm at 0.25 nm spacing; at each wavelength trace every order whose saved branch segment contains that wavelength, including exact segment endpoints. Each order uses 37 area-weighted source nodes and 16 NA directions.
- Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_f1_assigned_order_coverage_025nm_v1.py`
- Outputs: task manifest, resumable order JSONL/checkpoint, and per-wavelength/per-order coverage summary in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_219_231nm_025nm_v1/`.
- Scope limits: fiber1 finite source/NA quadrature only; no continuous-domain bound, order efficiency, mechanical-body obstruction, diffraction, extraction, or FWHM acceptance.
