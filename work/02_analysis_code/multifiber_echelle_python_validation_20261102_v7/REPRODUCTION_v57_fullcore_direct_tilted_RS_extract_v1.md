# v57 direct tilted-RS pixel extraction v1 failure record

Command attempted from repository root:

    python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v1.py 8 32 11 3

The run failed at node 1 in right half-height interpolation because the right-crossing x step referenced the left crossing index. No valid source-node pixel map was persisted. The stderr log, empty/pre-run checkpoint and failure_manifest.json are retained in the parameter output folder under work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v1/. This code/result is invalid and retained only to document the implementation failure; use v2 or later for follow-up.
