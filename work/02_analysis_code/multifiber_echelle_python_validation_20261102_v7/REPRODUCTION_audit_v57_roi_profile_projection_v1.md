# v57 p101/p201 ROI projection audit v1

## Purpose
Read-only comparison of saved p101 and p201 full-core pixel maps at 365.5 nm, order 61. It verifies common sensor coordinates and separates the effect of enlarging cross-dispersion rows from enlarging dispersion-axis columns. No new optical propagation was run.

## Reproduction
- Working directory: repository root.
- Command: `python.exe -B work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v1.py`
- Dependencies: existing Python environment and NumPy; no install performed.
- Inputs: saved `p101_s3/result.json` and `p201_s3/result.json` under `.../v57_fullcore_direct_tilted_RS_extract_v6/`.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v1/result.json`.

## Recorded outcome and limit
Both maps use the same center pixel `(3883,2385)`, the same dispersion direction and calibration; their common central 101x101 map is bitwise identical. With the same 101 dispersion-axis columns and a fixed global projection grid, increasing centered cross-dispersion rows 31/51/101/151/201 changes the extracted nearest-crossing width only about 904.01/904.72/904.74/904.30/904.20 µm. The row aperture still has nonzero edge-row power and no plateau in integrated power. The original square-ROI profiles yield ~901.10 µm for p101 and ~1802.07 µm for p201, with half-height crossings close to each dispersion-window edge. These are window-censored diagnostics, not valid instrument FWHM. The taskbook requires a fixed extraction window from independent calibration but gives no numerical cross-dispersion aperture; no aperture is inferred as approved here. Output SHA-256: `5EDF411AC45AD405E14BA73F1947199385BFC5478AB47534BA201B82E8FCDC64`.
