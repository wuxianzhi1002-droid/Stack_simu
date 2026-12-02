# Nested ROI direct-RS pixel-map consistency audit

Run from repository root after checkpoint files are stable:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_nested_roi_pixel_maps_v1.py --p101-checkpoint work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/checkpoint.json --p101-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3 --p201-checkpoint work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/checkpoint.json --p201-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_nested_roi_pixelmap_audit_v1/result.json
```

The audit gates on identical non-ROI optical/calibration metadata, identical pixel-center grids in the nested common crop, NPZ equality with each checkpoint's embedded node result, and unchanged checkpoint hashes during the run. It reports only common committed nodes and is a crop-consistency diagnostic, not an extraction/FWHM acceptance.
