# Reproduction: five-fiber adaptive geometry refinement v1

From repository root, run the frozen manifest with a new output folder:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_fivefiber_adaptive_refinement_v1.py --run --selection-manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_selection_from_bound_prefix_v1_20261103T183120/selection_manifest.json --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_refinement_v1_20261103T183120
```

The runner requires the complete 75,375-row selection manifest, hashes the manifest/schedule/trace/source/ZMX inputs, executes selected fiber/wavelength/order keys on all 37 source nodes ×16 primary-NA directions, and writes JSONL/checkpoint/summary. Resume is allowed only when manifest and task keys exactly match saved output. Python 3, NumPy, and the project trace pilot are required. Checkpoint interval defaults to 25 tasks. It is finite sampled geometric refinement only, not continuous coverage or optical/FWHM acceptance; stored margins are not read.
