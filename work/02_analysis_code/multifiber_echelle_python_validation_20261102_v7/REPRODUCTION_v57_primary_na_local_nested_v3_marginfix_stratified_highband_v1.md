# v57 nested high-band / handoff refinement runner v1

After producing a fixed-prefix selector manifest, run from the repository root with Python 3.12.4:

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1.py --manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v4/candidate_selection_manifest.json --fibers 1,2,3,4 --min-wavelength 400 --limit 16
```

The runner verifies each selected source row against the manifest's frozen byte-prefix SHA, filters already completed keys from the first v3 batch, and promotes selected handoff/sentinel groups to all 37 equal-area source nodes from the bound v60 source table (area weights must sum to one). It ranks 600nm edges and 400–600nm handoffs before minima/low-edge items and writes only to `v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1/`. Output rows record source mode, promotion, selection reason, and prefix SHA. A real run was started on 2026-11-03 using the v4 manifest and the command above (fibers 1–4, minimum wavelength 400nm, limit 16). PID 10156 is BelowNormal; initial monitoring showed CPU time increasing, RSS about 89–104MB, and stderr empty. At the latest check the first group had not yet emitted its checkpoint. The earlier no-trace loader test against the partial manifest produced nine available f1–f3 high-band candidates, each promoted to 37 nodes with total area weight 1.0.

This remains finite-angle candidate-order geometric refinement: no efficiency, diffraction, or physical-body obstruction is included.
