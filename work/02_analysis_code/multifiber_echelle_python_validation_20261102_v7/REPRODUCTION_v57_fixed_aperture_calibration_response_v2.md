# v57 fixed-aperture calibration response v2: wider ROI

This independent version preserves v1. It uses the same f5/400nm/assigned candidate m56, 37 equal-area source nodes, 9um detector pixels, 3x3 pixel-area quadrature, pupil 64x128, and a fixed 201x201 sensor-pixel ROI centered on the same coarse calibration coordinate. The purpose is to test v1's ROI clipping and estimate a candidate 90% cross-dispersion energy aperture from the full-core 2D response. This is still a calibration pilot, not a frozen P3 extraction or pass/fail FWHM.

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2.py 64 128 201 3
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_w90_from_pixel_map_v1.py work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/result.json
```

Inputs and limitations are recorded in `result.json`. Every source node is checkpointed independently. Compare W90 and edge power against v1's 101x101 map; if the 201x201 edge fraction remains material, expand again before freezing W.
