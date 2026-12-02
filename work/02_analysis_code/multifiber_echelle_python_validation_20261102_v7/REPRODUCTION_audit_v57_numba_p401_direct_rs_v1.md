# Reproduction: Numba p401 vs direct-RS map audit

This is a same-input implementation cross-check only. It does not qualify full-core FWHM, calibration W90, or full-band performance.

## Inputs and binding

- Direct CPU p401 path: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/`
- Numba exact-kernel replay path: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/node01_p401/`
- Physical key: fiber 5, 400 nm, order 56, source node 1, pupil NR=64 × NPHI=128, 401×401 active pixel ROI, 3×3 Gauss-Legendre area integration.
- Numba runner reuses the v2 scalar direct-RS phase/kernel, curved pupil and detector coordinates. No FFT approximation or dependency installation is used.

## Command

From the repository root, after both runs have emitted complete node-01 maps and matching metadata:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_p401_direct_rs_v1.py
```

The auditor refuses to run until direct `node_01.npz`, both checkpoint/result metadata files, and the full Numba `pixel_map_numba.npz` exist. It verifies 401×401 shape, common contiguous pixel indices and p401 ROI, then writes a JSON summary and two profiles under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/p401_direct_audit_v1/`. FWHM uses the corrected descending-side crossing denominator.

## Environment and outputs

Use the existing project Python with NumPy; the Numba runner additionally uses the already-present Numba package. No packages are installed. Inputs and code are SHA-bound in the produced JSON. Preserve checkpoints and partial files.

## Validation status

Static syntax check passed. Numerical execution is gated until the independent direct and Numba node-01 p401 maps both complete. A matching map/profile would demonstrate implementation closure at this one node and ROI only; it would not show ROI/pupil convergence or qualify the instrument.
