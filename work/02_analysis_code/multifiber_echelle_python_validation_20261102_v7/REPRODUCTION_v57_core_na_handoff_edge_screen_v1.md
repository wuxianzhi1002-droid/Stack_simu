# Reproduction — v57 core + NA handoff/edge geometry screen v1

## Scope and status

This is a finite-ray geometric coverage screen, not a final pass/fail result. It traces v60 fiber source nodes with the bound v57 Python ray model, checks modeled clear apertures and the fixed 8192² active detector boundary, and samples the candidate schedule orders around stored handoff brackets, band edges, and lowest-margin points. Mechanical bodies are not represented by the model (`BODIES={}`); diffraction, order efficiency, and the final extraction are not evaluated.

Primary NA is 0.00625 per the taskbook; 0.02, 0.10, and 0.22 are stress cases. Angular quadrature is `angle_rule(nr=2,nphi=8,NA)`, a 16-direction finite sample; this does not bound all possible NA directions. It uses all 37 source nodes for band edges and low-margin candidates, and five sentinels for handoffs.

## Inputs

- Candidate schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`
- Source table: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`
- All-order handoff geometry results: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_all_order_handoff_coverage_recheck_v1/all_order_coverage.json`
- Trace implementation: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py`

## Run

From repository root with the existing Python environment and NumPy installed:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_core_na_handoff_edge_screen_v1.py
```

The script is checkpointable and resumes only if the runner hash in the checkpoint matches. It writes progress to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_core_na_handoff_edge_screen_v1/checkpoint.json`, then final summaries after all groups complete. Do not run a duplicate instance against the same output directory.

## Verification level

Static import/compile and initialization passed. A live run is in progress at BelowNormal priority as PID 28500; progress is checkpointed by group. Until the run finishes and outputs are audited, only executable code is verified; the scientific coverage statement remains pending.
