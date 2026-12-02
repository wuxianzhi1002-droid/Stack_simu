# v57 fixed-aperture calibration response pilot v1

Python 3.12.4. The pilot clones the preserved direct-RS 2D pixel-area solver into an independent file and fixes the target to fiber 5, 400nm, assigned-order candidate m56. It runs all 37 equal-area source nodes and uses a fixed 101×101 sensor-pixel ROI, 9µm pixels, 3×3 Gauss subpixel integration and pupil propagation grid 64×128. The local wavelength-map points are a dense geometry diagnostic around the target, with target excluded from the PCHIP fit; this is not the final taskbook calibration set.

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1.py 64 128 101 3
```

The runner writes a per-node checkpoint and NPZ map under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/`. It preserves cropped energy and never recenters on the measured peak. The first output is a calibration-response pilot only: 101² local crop, fitted phase and pupil integration are not yet demonstrated converged, and it does not freeze W or establish FWHM. Use the independent calibration plan `v57_fixed_extraction_calibration_plan_v1/manifest.json` for the required nominal, handoff-side and holdout points.
