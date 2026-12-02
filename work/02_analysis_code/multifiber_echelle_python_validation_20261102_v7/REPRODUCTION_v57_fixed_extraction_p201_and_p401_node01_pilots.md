# v57 fixed extraction pilots: p201 W90 and p401 node comparison

## Purpose and status

This is a reproducible engineering-candidate demonstration of (1) cross-dispersion W90 from one complete full-core calibration response, and (2) fixed-W pixel-area profile extraction from one p401 source node with direct-RS/Numba map closure. It does not freeze the taskbook extraction operator and is not an acceptance result. The taskbook requires independent calibration and holdout but does not specify a numeric strip width, pixel phase, background rule, or order-handoff blend. The p201 image is finite (201×201) and retains about 1.997% of its in-ROI power on the perimeter; the nested comparison found 74.6751% of p201 power outside the p101 central subwindow. Thus its W90 is a truncated-ROI candidate.

## Inputs

- Full-core f5/400nm/m56 p201 response: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/result.json`; SHA256 `CD19DDE08BD17CD6324AF5D493CE1567ACF68D06C58861E250520638FBF2FCE1`; 37/37 area-weighted source nodes, 201×201 9µm pixels, pupil 64×128, GL3 pixel area.
- W90 implementation: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_cross_dispersion_ee90_v1.py`; SHA256 `8032779723E6E4D53F5CBF8F27198C385502A2C5A758DD8E031D0A647F46D1E0`.
- Frozen schedule operator candidate: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json`; SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`; 1,519 calibration rows and 794 holdouts across 375 branches, engineering rule still pending numeric freeze.
- p401 direct node map: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/node_01.npz`; SHA256 `ABC81DAFB120FF8DEFBE4F5027768ABD520B1983A9F4C82417B0DCB670081EA5` at the comparison.
- p401 Numba node map: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/node01_p401/pixel_map_numba.npz`; SHA256 `B432821CC7BAAD09F297562D87CD753169A39D73D763FC1F7181313CBFD9D1E9`.
- p401 metadata/checkpoint is the direct runner checkpoint in the same p401 directory. Its target is the same f5/400nm/m56/node01, calibrated detector center, 9µm pitch and dispersion vector.

## Environment

Windows PowerShell, Python `D:/Users/wuxianzhi/anaconda3/python.exe`, NumPy/SciPy already present. No dependency was installed. Use repository root as the working directory.

## Reproduction commands

```powershell
$py = 'D:/Users/wuxianzhi/anaconda3/python.exe'
$base = 'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
& $py 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_cross_dispersion_ee90_v1.py' `
  --inputs "$base/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/result.json" `
  --output "$base/v57_fixed_extraction_w90_pilot_v1/f5_400nm_m56_p201_calibrated_center/result.json" `
  --centerline-mode calibrated_offset --center-xy-um -4.441174531091718 0.7349618479608466
& $py 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/extract_v57_calibration_pixel_area_profile_v2.py' `
  --response "$base/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/result.json" `
  --w90-result "$base/v57_fixed_extraction_w90_pilot_v1/f5_400nm_m56_p201_calibrated_center/result.json" `
  --output "$base/v57_fixed_extraction_w90_pilot_v2/f5_400nm_m56_p201_calibrated_center/fixed_strip_profile.json"
& $py 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_extracted_multipeak_profile_v1.py' `
  --profile-npz "$base/v57_fixed_extraction_w90_pilot_v2/f5_400nm_m56_p201_calibrated_center/fixed_strip_profile.npz" `
  --input-record "$base/v57_fixed_extraction_w90_pilot_v2/f5_400nm_m56_p201_calibrated_center/fixed_strip_profile.json" `
  --output "$base/v57_fixed_extraction_w90_pilot_v2/f5_400nm_m56_p201_calibrated_center/multipeak_audit.json"
```

Pixel area clipping synthetic controls:

```powershell
& $py 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_pixel_area_clipping_controls_v1.py'
```

p401 single-node comparison outputs were produced using:

```powershell
& $py 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/extract_v57_node_fixed_strip_profile_v1.py' `
  --map-npz "$base/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/node_01.npz" `
  --metadata-checkpoint "$base/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/checkpoint.json" `
  --w90-result "$base/v57_fixed_extraction_w90_pilot_v1/f5_400nm_m56_p201_calibrated_center/result.json" `
  --output "$base/v57_fixed_extraction_w90_pilot_v2/f5_400nm_m56_p401_node01/direct_node01_profile.json" --runner-label direct_rs_v2
& $py 'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/extract_v57_node_fixed_strip_profile_v1.py' `
  --map-npz "$base/v57_numba_exact_rs_speed_check_v1/node01_p401/pixel_map_numba.npz" `
  --metadata-checkpoint "$base/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/checkpoint.json" `
  --w90-result "$base/v57_fixed_extraction_w90_pilot_v1/f5_400nm_m56_p201_calibrated_center/result.json" `
  --output "$base/v57_fixed_extraction_w90_pilot_v2/f5_400nm_m56_p401_node01/numba_node01_profile.json" --runner-label numba_direct_rs_v2
```

## Results

- Calibrated-center offset relative to p201 ROI center is `(-4.4411745,+0.7349618) µm`. W90 is `1629.987959 µm`; measured EE at that width is `0.899999999999968`; p201 perimeter-pixel fraction is `0.0199692`. W90 result SHA256 `E501C161BCFDBE702204964AE4ADBE34AD2DB5DCD040BB7AEF24B552775DB833`.
- The p201 fixed-strip pixel-area profile contains 7 connected intervals above global half maximum and 21 local peaks at/above half maximum. Global-peak-connected width is `60.226393 µm`; conservative outer envelope of all above-half intervals is `1792.710506 µm`. These figures are diagnostics from the same response used to choose W90; they are not independent holdout results and the large envelope indicates the profile cannot be represented by one narrow connected line without an explicit task-level multi-peak rule.
- p201 profile JSON SHA256 `4D7D9CF9797ADB9C13487019D9320AFBD677CD591D0912718FA02E39FDB5B4F3`; profile NPZ SHA256 `A7FE3C0C4408621A47CC0E404A2914DEBEC52ACDDFF42019469AD58D89C7F166`; multipeak audit SHA256 `569A1DC751269253A108B4AEB57526A0DEA6393004A31210852A0F5E898569BB`.
- Pixel intersection controls exactly reproduced 81 µm² for a complete 9×9 pixel, 40.5 µm² for a 4.5µm half-width strip, and 81 µm² after a rotated two-bin partition. Control result SHA256 `99E67CF42AD6103267E48FEBD44D4E1010384AEA5624839539D4D2EC70879D85`.
- The p401 single-node candidate extraction using the same 1.629988mm W gives direct and Numba profiles with 407 identical bins, profile peak-normalized maximum difference `8.23e−16`, power ratio `1.0`, and identical connected-global-peak FWHM `25.0506593 µm = 0.00547549 nm`. Direct profile JSON SHA256 `73869E2F8D6BD6A307FB3CFC40FDF76F15A0D8A55CFA7BA5E9885725BFC2A1DE`; Numba profile JSON SHA256 `20A2D6AE08241DDAD2B959E2357A49319A0E8D0213962D4159F47EFF68F906FA`. This is a one-source-node implementation closure under a candidate W; the 45.16% strip fraction is not a full-core capture fraction.
- The full37 Numba p401 run's node01 map is bitwise equal to the prior Numba p401 replay map; relative to direct node01 map its max absolute pixel difference is `2.27e−11` with total-power ratio `1.0`. This does not imply full37 completion or ROI/pupil convergence.

## Validation and known failures

- Static compilation passed for all new scripts. Synthetic polygon-area controls passed exactly.
- `extract_v57_calibration_pixel_area_profile_v1.py` is retained as an invalid first version: its strip half-plane inequalities were reversed, producing zero strip power and null FWHM. Do not use its output. The corrected v2 runner is a separately versioned script/output.
- No W90 is frozen: the calibration set and independent 794 holdouts have not run through this operator, the p201 ROI has measurable edge power, and the taskbook does not prescribe a numeric aperture.
- The p201 line profile is strongly multimodal. The outermost-above-half envelope is recorded as a conservative candidate metric, while conventional connected FWHM is kept as a diagnostic. Neither is a taskbook-specified acceptance rule.
- Physical bodies/obscurations, wavelength-dependent order efficiency, polarization/coating effects, pupil/source convergence and full instrument worst-band LSF remain unresolved. Exact direct-RS/Numba map agreement is implementation closure only.