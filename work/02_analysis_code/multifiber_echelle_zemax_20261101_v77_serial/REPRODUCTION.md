# OpticStudio throughput microbenchmark

- Task/report: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.
- Purpose: compare five one-field-per-fiber Huygens calls in one OpticStudio instance against two isolated instances, each with five calls. This measures process throughput only.
- Model: byte-identical read-only source `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx`; 400 nm, order 56, 256x256 pupil/image, 0.5 um image delta. Each worker saves its `SaveAs` copy under its own `work/01_simulation_models/<version>/`.
- Source: one on-axis field at each of the five fiber centers. This is not finite-core integration, full-band coverage, or a scientific qualification result.
- Inputs also include the task's existing v55/v57/v59/v43/v53/v63 gates read by the cloned runner; exact hashes are in the per-run JSON.
- Environment: Windows, Python from `D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe`, `pythonnet`/ZOS-API and SciPy/NumPy as installed. OpticStudio 2024 R1 API.
- Outputs: isolated `work/04_results_and_datasets/<version>/`; logs and continuation retained. No existing result directory is reused.
- Execution: `python -B work/02_analysis_code/<version>/run_181node_core_huygens_400nm.py`. The original runner was copied and narrowly changed to one central field per fiber, 5-field completion gate, and benchmark-only status.
- Verification: per-field NPZ/CFG/TXT persisted; JSON continuation/error list; manifest SHA/size; independently verify report/array dimensions, finite/nonzero values, all 5 fibers and owned application closure.
- Qualification: throughput evidence only (L1 artifact integrity). It does not establish L2 convergence or L3 scientific validity.

- Prior failed attempts are retained in `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v76_serial/`; one stopped at an output guard before API startup and one recorded `ModuleNotFoundError: pythonnet` using the wrong base Anaconda interpreter. No OpticStudio process started in either attempt.
