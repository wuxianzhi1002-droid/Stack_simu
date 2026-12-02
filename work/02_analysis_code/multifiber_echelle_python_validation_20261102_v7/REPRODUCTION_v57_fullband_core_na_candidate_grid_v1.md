# Reproduction — v57 full-band core+NA candidate-order grid v1

## Scope

The runner samples 200–600 nm at 2 nm intervals for each of five fibers. It is only a branch-candidate geometric screen: it is neither P4 condition A (an ideal working-order spectrum using an independently calibrated/frozen order map) nor condition B (all accessible nonzero-weight orders as a contamination pressure map). At each wavelength it traces all orders in the saved branch-segment candidate schedule, all 37 v60 source-core nodes with table area weights, and 16 interior equal-solid-angle NA directions at primary NA=0.00625. It stores per-node acceptance bitmasks and detector-edge margins, then forms the geometric union over candidate orders for the same source node/direction. This union is best-case geometry only: it does not model actual order efficiencies/assignment, diffraction, extraction, or unknown housing solids. `BODIES={}` in the trace model; only modeled clear apertures and active detector boundary are checked. The 16 angular samples do not prove continuous NA acceptance; exact rho=1 boundary checks are a separate stage. Taskbook P2 stability is ≤0.0005 nm and ≤3%; that tighter condition overrides the generic 0.001 nm convergence check for any final FWHM claim.

## Frozen inputs and run

Inputs: saved `v57_fullband_lsf_candidate_schedule_20261103.json`, v60 `source_node_table.json`, and v57 `wavefront_huygens_pilot.py` in repository paths recorded in the checkpoint metadata. Run from repository root with the existing Python/NumPy environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullband_core_na_candidate_grid_v1.py
```

Progress rows append to `order_samples.jsonl`; a small checkpoint is atomically replaced every ten order samples. Outputs go to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_core_na_candidate_grid_v1/`. The runner resumes complete `(fiber, wavelength, order)` JSONL rows only when its hash matches the checkpoint. Never start a duplicate writer for the same directory.

## Verification state

Static syntax compilation passed. Input scheduling produces 2,239 order samples (1,325,488 ray traces) across 1,005 fiber-wavelength points. Numerical run has not started; estimate is based on prior trace throughput and must be updated once the first checkpoint is available.
