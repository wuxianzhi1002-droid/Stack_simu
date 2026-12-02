# v57 full-core direct tilted-RS extraction v6

v6 preserves v5 model, calibration, sensor pixel origin, pupil grid and pixel subquadrature; it expands the square detector ROI from 51×51 to 101×101 pixels, holding all other parameters fixed. This is a window-sensitivity stage.

Reproduction from repository root:

    python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6.py
    python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6.py 32 64 101 3

This ROI spans 909 µm per detector axis (±454.5 µm). It retains the candidate fixed engineering extractor but is not taskbook-prescribed. Every node uses the identical 0.125 nm PCHIP calibration center, global 8192² sensor-pixel coordinates, actual tilted detector, 9 µm pixel GL area averaging, area multiplication by 81 µm², and 9 µm projection bins. No per-node recentering. The 365.5 nm calibration point is excluded and direct traced as a holdout.

Outputs and per-node checkpoint are stored in work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/.

Report fullcore ROI edge fraction and the full profile peak/half crossings. Do not infer a final FWHM if the edge fraction is material, crossing is censored, or the pupil integration remains unconverged. There is no adjacent order merge, physical order efficiency, continuous NA-boundary proof, or mechanical-body obstruction model in this run.
