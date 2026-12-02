# Reproduction: adaptive v57 fiber1 assigned-order 0.0625 nm refinement v2

- Script: `refine_v57_f1_assigned_order_coverage_00625nm_v2.py`
- Runtime and optical model: same frozen v57 ray-trace function and inputs as the 0.25 nm refinement v1.
- Refinement interval: 226.4375–229.5625 nm at 0.0625 nm, covering order 97's [226.5, 234.5] segment start and order 96's [229.0, 237.0] segment start, plus transition neighborhoods identified in v1.
- At each λ, traces every saved branch candidate order with 37 area-weighted source nodes and 16 NA directions.
- Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/refine_v57_f1_assigned_order_coverage_00625nm_v2.py`
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_226p4375_229p5625nm_00625_v2/`.
- Limits: sampled fiber1 geometry, not a continuous-band proof or resolution qualification.
