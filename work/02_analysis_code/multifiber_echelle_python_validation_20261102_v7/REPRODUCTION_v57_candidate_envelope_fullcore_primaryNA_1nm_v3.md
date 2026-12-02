# Reproduction: v57 1 nm risk-envelope runner v3

## Scope
This version is a corrected, independent copy of v2. It preserves v2 unchanged and uses a separate result directory. It builds a finite-grid 200–600 nm, 1 nm full-core geometry screen from the frozen schedule plus noncandidate hit orders and legacy exception orders found in the completed 2 nm all-order scan, with adjacent-order sensitivity. It is not a continuous-domain, physical-obscuration, diffraction-efficiency, or P4 A/B proof.

## Inputs and binding
- Frozen schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`.
- Completed all-order source: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/order_samples.jsonl`, `checkpoint.json`, and `summary.json`; the runner refuses to construct a manifest unless all 75,375 unique rows and all three SHA/count checks agree.
- Frozen v57 prescription/input binding/material audit and V60 37-node source table are hashed in the generated manifest.
- Propagation module: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py`.

## Environment
Existing local Python with NumPy and the project propagation module; no dependency installation. Sampling uses 37 source nodes per fiber and 16 direction-cosine samples from `angle_rule(2,8,0.00625)`.

## Commands
Run from the repository root after the all-order scan is complete and hash-consistent:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3.py --prepare-only
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3.py --run
```

`--prepare-only` writes only the v3 manifest; `--run` writes JSONL/checkpoint/coverage/summary under the distinct v3 result directory. Do not run until the all-order scan completion gate passes and resource scheduling is checked. This preparation turn did not run either command.

## Exception handling changes
Each propagation exception is retried once. A repeated `ValueError` containing `nonpropagating grating order` is recorded as `nonpropagating_order` / `grating_equation_nonpropagating`, not as detector clipping. Other repeated exceptions remain `exception` and count as unresolved. The summary reports retry, recovered retry, nonpropagating, unresolved exception, and exception-type totals separately. Tasks added only as adjacent-order sensitivity always receive both provenance arrays.

## Validation performed
- `py_compile` passed.
- Mocked classification check passed for repeated nonpropagating and repeated unclassified exceptions.
- Synthetic task-expansion check passed for risk/exception source-provenance keys.
- No real ray trace, manifest generation, or simulation run was performed in this preparation step.
- Scientific status: L1 code/static check only; no L2 numerical result.
