# Five-fiber adaptive selector from complete all-order prefix v1

## Purpose

This selector is a post-scan preparation tool. It requires an immutable checkpoint-bound prefix containing all 75,375 rows (five fibers × 201 wavelengths × 75 orders), with 37 source-core nodes per row. It never reads the active append-only master JSONL and performs no ray tracing. It combines frozen branch assignments, all-order finite-grid active masks, schedule handoffs, centerline low-margin coordinates recomputed from detector x/y, and adjacent 2 nm mask changes into a deduplicated full37 task list.

## Environment and validation

Python 3 standard library only. Static checks performed: `python -m py_compile` and `--help`; the complete-prefix execution has not yet been run because the all-order scan is still incomplete.

## Command after the all-order scan completes

First freeze a stable snapshot with `audit_v57_allorder_stable_prefix_v2.py`, then create a checkpoint-bound copy. Example:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v2.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_checkpoint_bound_allorder_prefix_v2.py --snapshot work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_<timestamp>/attempt_<n> --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_<timestamp>_75375
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_v57_fivefiber_adaptive_selection_from_bound_prefix_v1.py --bound-prefix work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_<timestamp>_75375 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_selection_from_bound_prefix_v1_<timestamp>
```

Use a new timestamped output directory for each immutable input; the selector refuses to overwrite. It verifies checkpoint-bound JSONL SHA, exact unique key count, the full wavelength/order grid, and 37 nodes per row before emitting a manifest.

## Evidence boundary

The output is a finite-grid geometry task list, not an executed refinement and not a coverage or FWHM result. The 2 nm all-order screen has only 16 sampled NA directions and no continuous wavelength/NA error bound. Stored `min_edge_margin_px` is invalid and is never used; schedule margin is recomputed from `detector_xy_mm`. Exceptions are counted and remain unresolved until classified. Physical bodies, order efficiency, diffraction, fixed W90 extraction, and converged LSF remain outside this selector.
