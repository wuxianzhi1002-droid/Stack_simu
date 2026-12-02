# Reproduction: v57 m61 tilted-plane smooth RS radial refinement

- Script: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v7.py`
- Baseline: preceding v6 script; same v57 input table, ray-fit, polynomial basis, output coordinates, 1 µm local profile, and `nphi=4096`.
- Sole numerical change: `nr=512` → `nr=1024` (equal-area radial/angular source-direction quadrature); output is isolated under `.../v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v6/`.
- Run from repository root with the existing Python interpreter and NumPy: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v7.py`
- Input: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`; the script imports local `wavefront_huygens_pilot.py` and uses the existing environment. No packages were installed.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_smooth_jacobian_tilted_rs_m61_f5_365p5_v6/result.json`.
- Validation meaning: radial quadrature comparison against the v6 point-source local profile only. It does not validate the 400 µm core, pixel integration/extraction, or full spectral band.
