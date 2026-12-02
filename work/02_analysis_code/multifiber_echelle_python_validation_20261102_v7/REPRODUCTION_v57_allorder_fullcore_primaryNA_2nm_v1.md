# Reproduction: v57 all-order full-core 2 nm geometry screen

## Purpose and scope
Runs all 75 orders (m=37..111) at each 2 nm wavelength from 200 through 600 nm for all five fibers. It reuses unchanged rows from the completed full-core candidate-union scan where exact `(fiber, wavelength, order)` keys overlap, and traces all remaining rows with the same v57 sequential model. Each row uses all 37 source-core area nodes and the existing 16-direction primary-NA rule (`NA=0.00625`). This is a finite-grid geometry screen only. It does not establish continuous wavelength/NA coverage, physical diffraction-order efficiency, condition A/B, LSF, or mechanical-solid obstruction; the trace package has `BODIES={}`.

## Inputs
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_geometry_coarse_2nm.json`
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`
- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_core_na_candidate_grid_v1/order_samples.jsonl` (seed rows, exact keys only)
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py`

## Environment
Windows PowerShell; Python from the existing Anaconda environment; NumPy already installed. No dependency installation. No OpticStudio, GPU, SSH, or network use. Randomness: none.

## Command
`python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1.py --fibers 1,2,3,4,5 --lambda-min 200 --lambda-max 600 --run-id full`

## Outputs
Writes only to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/`: append-only `order_samples.jsonl`, `coverage_by_fiber_wavelength.jsonl`, atomic `checkpoint.json`, and final summaries. Restart reads exact completed keys and resumes. Do not edit the runner while active; use a new version/output for changes.

## Validation level
Static validation: py_compile passed. A separate 3-sample smoke run completed (1,776 ray traces; intentionally truncated order set, therefore its reported gap is not a system result). Production run is active as PID 5452 at BelowNormal priority. First checkpoint: 2,275 / 75,375 order samples, including 2,239 exact-key rows reused from the prior complete-core candidate scan; 1,346,800 ray traces. This is L1 execution evidence and a finite-grid geometry screen, not a scientific PASS/FAIL. No adaptive continuous-domain bound yet.
