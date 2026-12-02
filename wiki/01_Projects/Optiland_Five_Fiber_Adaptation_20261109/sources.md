# Sources

- Formal boundary: `wiki/01_Projects/Optiland_Five_Fiber_Adaptation_Review_20261109/prompts/STAGE1_FULL_CORE_GEOMETRY.md`; SHA256 verified as `d26a393fe2aaf42cea17617d0d667e22c470cf36e63c1a3e4cb9b92822d5b2cf`. The review directory was not modified.
- Frozen native camera/model: `work/01_simulation_models/optiland_paper_camera_20261106_v1/build_camera_model.py`, `optical_geometry.json`.
- Prism model: `work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/build_prism_model.py`, `ray_traces_all_conditions.csv`.
- Grating and coordinate frame: `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/project_grating_interaction.py`, `model_coordinate_mapping.json`.
- Paper parameters and Sellmeier/order data: `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json`, `order_intervals_v3.csv`, `material_caf2_2014.json`, `design_model_v3.py`.
- Prior task identifier checks only: `work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/generate_native_anchors.py`, `final_config.json`; the previous simulation was not resumed.
- All hashes and Python package versions: `work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/input_hashes_and_environment.json`.


- Review metadata correction: `work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/source_index_v3/` and `source_index_v3_manifest.json`; parent links bind 90 effective sidecars to original NPZ hashes, exact order intervals, and the original run manifest hash. V2 sidecars remain preserved as superseded audit history.


- Effective v3 metadata repair: `work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/source_index_v3/` and `source_index_v3_manifest.json`; exact central wavelengths derive from the frozen `paper_order_intervals_v3.csv`, and each sidecar is parent-hash-bound. V2 is retained as superseded audit history.
