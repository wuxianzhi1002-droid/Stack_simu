# Reproduction: cross-dispersion EE90 pilot

## Purpose and limits

This independent Python utility computes a candidate symmetric cross-dispersion aperture width from full-core pixel-integrated maps. It accounts for fractional overlap of a 9 um square pixel with the aperture strip, assuming uniform power density within each already-integrated pixel. It is a method pilot for one f5/order61/365.5 nm response. The supplied maps lack the calibrated PCHIP centerline, so the recorded run uses the ROI center as an explicitly approximate center. The result is not a frozen branch width, full-band verification, nor a resolution acceptance result.

## Inputs

- CPU p101: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/result.json`
- CPU p201: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p201_s3/result.json`
- CPU p401: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3/result.json`
- GPU p401: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fullcore_p401_365p5nm_m61_nr32_np64_p401_s3_gpu/result.json`

The four result file hashes are embedded in the output JSON. Each map must contain all 37 core nodes and the matching f5/order61/365.5 nm metadata.

## Environment and command

Python 3 with NumPy. From the repository root in PowerShell:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_cross_dispersion_ee90_v1.py `
  --inputs work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/result.json work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p201_s3/result.json work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3/result.json work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fullcore_p401_365p5nm_m61_nr32_np64_p401_s3_gpu/result.json `
  --reference work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fullcore_p401_365p5nm_m61_nr32_np64_p401_s3_gpu/result.json `
  --centerline-mode pilot_roi_center `
  --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_p401_roi_v1/result.json
```

For later calibrated runs, pass `--centerline-mode calibrated_offset --center-xy-um X Y` using the independent calibration centerline at that response wavelength. Do not derive that centerline from the response being evaluated.

## Validation level

The run validates parsing and numerical integration for existing pixel maps (L1 tool execution). It does not establish ROI convergence, frozen W90, full-band coverage, holdout performance, or FWHM≤0.020 nm. GPU p601 output is not present locally; its status remains unverified after SSH access failure.

## Actual pilot output (2026-11-03)

The command above was executed on the existing CPU p101/p201/p401 maps and the independently synchronized GPU p401 map. Code SHA-256: `8032779723E6E4D53F5CBF8F27198C385502A2C5A758DD8E031D0A647F46D1E0`. Output SHA-256: `3E88E0072BDEB9E6F9AE769BC439ACFF1EE6767E851F89FDA0411C914779840E`.

| ROI | Candidate W90 (um) | EE90 | Edge-perimeter power fraction | Captured power / GPU p401 map |
|---|---:|---:|---:|---:|
| p101 CPU | 817.341 | 0.900000 | 0.038968 | 0.063331 |
| p201 CPU | 1627.135 | 0.900000 | 0.019675 | 0.251280 |
| p401 CPU | 3245.726 | 0.900000 | 0.009956 | 1.000000 |
| p401 GPU | 3245.726 | 0.900000 | 0.009956 | 1.000000 |

The p401 CPU/GPU candidate W90 difference is below 1e-9 um using identical pixel-area integration and the same approximate center. W90 nearly doubles when the ROI doubles from p101 to p201 to p401; this is evidence of strong ROI dependence, not convergence. The p401 map still has approximately 1% of its power on the perimeter, and its ratio to itself says nothing about energy outside p401. These values are a single f5/m61/365.5 nm method pilot using the ROI-center approximation; they do not freeze W, establish full-band coverage, or validate FWHM. p601 is not locally available and remains unverified.
