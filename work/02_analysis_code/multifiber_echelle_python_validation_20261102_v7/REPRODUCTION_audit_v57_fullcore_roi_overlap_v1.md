# v57 full-core ROI overlap audit v1

Command from repository root: `python -B work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fullcore_roi_overlap_v1.py`.

Environment: existing Anaconda Python with NumPy; no package installation. Script SHA256 `F48EF8639306470492F2BE381FFFADBE67C333563F7567C081F4E49D73B8CE78`. Inputs are the immutable v6 p101 and p201 `checkpoint.json` files listed in the result JSON. It asserts matching pixel-center indices, dispersion vector, independent calibration wavelengths and holdout residual, subpixel order, pupil grid, and all 37 node IDs; then compares the exact centered 101×101 pixel subset against the 201×201 map per node.

Result: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_overlap_audit_v1/result.json`, SHA256 `0D6CCFE97ADC6B6CB2773C809CED92F128501271BDA6680A394762D1DF675B53`. The 101² and 201² common pixels are exactly identical. The 101² region contains mean 25.2032% of the 201² integrated map power (per-node range 25.1346%–25.2932%); expansion adds 74.7968% inside the 201² map. This confirms strong spatial extent and correct subset registration; it does not give power outside 201².

Taskbook §6 sets ≤1% change in total accepted power under numerical refinement. It does not prescribe a ≤1% outermost-pixel-edge fraction. The ≤1% ROI edge-power criterion used in the diagnostic is therefore an explicitly chosen conservative numerical truncation screen, not a taskbook requirement. Compare expanded-window total-power convergence separately; neither test substitutes for physical detector acceptance or a frozen taskbook extraction window.
