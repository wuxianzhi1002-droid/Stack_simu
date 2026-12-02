# Five-fiber adaptive full-core manifest preparation v1

## Purpose and scope

This is a preparation artifact only. It promotes the existing 35-key v5 selector (seven per fiber) to a full 37-node source requirement and expands each assigned order to its immediate order neighbors. It performs no ray tracing and does not establish full-band coverage, resolution, or a frozen extraction. The source selector contained 15 full37 keys and 20 sentinel5 keys; all sentinel keys are explicitly marked promoted, not treated as previously computed.

## Reproduction

From the repository root, using the project Python environment with Python 3 and the standard library:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/prepare_v57_fivefiber_promoted_adaptive_manifest_v1.py
```

Input: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v5/candidate_selection_manifest.json` and `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`. Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_promoted_adaptive_manifest_prep_v1/selection_manifest_prep.json`. The script refuses to overwrite an existing output.

## Verification performed

The script executed successfully and verified 35 source keys, exactly seven per fiber, both 200 nm and 600 nm endpoints in all five fibers, and 20 sentinel5 keys requiring promotion. It emitted 105 unique fiber/wavelength/order tasks after adding assigned-order neighbors. The output binds source-selector and schedule SHA-256 values.

## Required next stage

Wait for the all-order scan to finish. Build a new checkpoint-bound immutable snapshot for all 75,375 rows; validate each fiber has 201 wavelengths × 75 orders and classify nonpropagating orders separately from unclassified exceptions. Then regenerate the final adaptive selector by joining the complete all-order accepted-order masks to the frozen branch assignment and adding all-order hits plus neighbors at selected handoff, edge, minimum-margin, and independent holdout wavelengths. Recompute active-array margins from detector coordinates; never use legacy `min_edge_margin_px`. Promote all selected groups to full37 and execute in a separate resumable run.

This finite geometry workflow still lacks continuous wavelength/NA error bounds, physical body obstruction, diffraction/order efficiencies, fixed extraction W90, and converged LSF/FWHM.
