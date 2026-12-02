# v57 node_01 direct-RS chunk consistency audit v1

## Purpose
Read-only, isolated numerical consistency and throughput check for the v6 direct-RS kernel. It recomputes 26 fixed pixels from the already saved v6 node_01 map using the same source point, wavelength/order, fitted pupil, detector transform, and 3x3 Gauss-Legendre pixel-area average, while changing only the number of image query points per RS vectorized block (16, 32, 64). It does not modify or replace the running v6 process.

## Reproduction
- Working directory: repository root.
- Command: `python.exe -B work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fullcore_chunk_consistency_v1.py`
- Dependencies: existing Python environment, NumPy, SciPy, project module `wavefront_huygens_pilot.py`; no install performed.
- Inputs: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3/node_01.npz`; source table `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`; v6 runner and wavefront model.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_chunk_consistency_audit_v1/result.json`.

## Recorded outcome
The 26-pixel subset was recomputed for chunk sizes 16/32/64. Runtime was about 0.0444/0.0448/0.0428 s and maximum relative difference from stored node_01 pixels was 2.05e-16 in each case. This confirms numerical consistency for this subset and shows no useful speed gain among these three block sizes at this tiny scale. It is not a full-map performance benchmark, full-core result, or scientific convergence proof. Output SHA-256: `511ABEA007D030BCE916D541DCD30F102C1AA07FC294B09A731837449A154663`.
