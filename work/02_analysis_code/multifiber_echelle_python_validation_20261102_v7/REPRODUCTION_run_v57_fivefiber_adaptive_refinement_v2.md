# Reproduction: five-fiber adaptive geometry refinement v2

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_fivefiber_adaptive_refinement_v2.py --run --selection-manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_selection_from_bound_prefix_v1_20261103T183120/selection_manifest.json --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_refinement_v2_20261103T183120
```

The runner checks the `PREPARED_FROM_COMPLETE_SCAN` status prefix, exact 75,375-row bound-prefix manifest/hash, selected task-key uniqueness and trace/source/ZMX/schedule hashes. It traces the selected 19,920 fiber/wavelength/order keys using all 37 source nodes ×16 primary-NA directions, writing JSONL and atomic checkpoints every 25 tasks. New runs require an unused output directory; resume requires exact task and input metadata. Python 3, NumPy, and the project trace module are required. Finite sampled geometry only; no physical obstruction, continuous-domain coverage, order efficiency, diffraction, W90 or FWHM qualification.
