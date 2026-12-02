# v57 fiber-center array audit and three-order extraction reproduction

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / report `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`; fixed candidate v57. This reproduces a local F5, 365.5 nm, orders 60–62 audit. It does not certify fullband coverage or ≤0.020 nm resolution.

## Environment and dependencies

- Windows PowerShell, repository root `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`.
- `D:\Users\wuxianzhi\anaconda3\python.exe`, Python 3.12.4, NumPy 1.26.4, SciPy 1.13.1. Use `-B`; no dependency installation.
- No OpticStudio process or ZOS-API was used or modified. Full-array and p64 extension jobs are local Python only; full-array jobs ran sequentially at BelowNormal priority.

## Inputs and binding

- Fixed prescription v57 model SHA-256 `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`.
- v53 surface table SHA-256 `66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5`.
- v60 source table `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`, SHA-256 `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`.
- Wavefront kernel `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py`, SHA-256 `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`.
- FFT kernel `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_pupil_fft_fullwindow.py`, SHA-256 `4659897200BFEA5661D02A5D89E455C7060A7B4795CECDD23EF5D1FD562CD423`.
- Physical fiber center is derived from the median v60 `(field_x_mm-offset_x_mm, field_y_mm-offset_y_mm)`; F5 center `[0.0,1.6] mm`, not node 21.

## Saved outputs and commands

Existing N37 local masked maps are under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/corepsf_masked_band_v1/`; whole-array integrations are under `.../fullfft_active_array_refine_v1/`. Local vs full-active audit output is `.../v7_three_order_array_audit_v1/summary.json` and `per_node.csv`; linked three-order extraction is `.../v57_f5_m60m61m62_fibercenter_fixed_2d_extraction_N37_v2.json`.

```powershell
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_m60_N37_local_vs_fullactive_pernode_audit_v3.py
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_f5_m60m61m62_center_map_fixed_extract_v2.py
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_f5_m60m61m62_fullactive_pernode_audit_v1.py
```

The whole-array order results were produced by:

```powershell
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_fullfft_active_array_refine_v1.py 5 365.5 61 32 64 4096 0
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_fullfft_active_array_refine_v1.py 5 365.5 62 32 64 4096 0
```

Each invocation writes a per-node `partial_checkpoint.json`; use an unused branch/order output identity. Existing m60/61/62 checkpoints and results are already saved—do not repeat them unless an independent convergence check is intended.

## Validation

- The audit checks common input hashes and source-node identity, confirms local active-window weighted absolute power ≤ full active-array weighted absolute power for all 111 order-node pairs, and separately reports absolute powers and Parseval fractions.
- The fixed extraction uses 0.25 nm direct fiber-center calibration, PCHIP x(λ),y(λ), 0.0625 nm-offset direct holdouts, a fixed 101×101 active-masked pixel window, ±450 µm cross-dispersion aperture, native pixel-equivalent wavelength bins per branch, and conservative overlap rebinning onto the coarsest branch grid. Equal 1/3 order weights are an idealized partition choice; no order diffraction efficiencies are in the model.
- N37 32×64 pupil outputs remain a local numerical prototype. Pixel-map checks do not cover physical sensor housing, detector QE, order efficiency, cross-order crosstalk, fullband sampling or LSF convergence.
- v1 extraction JSON was retained but is invalid for resolution: it assigned integrated pixel powers to an arbitrarily finer 0.00025 nm grid and produced spurious narrow widths. v2 uses native 9 µm-equivalent sampling and is the current prototype.

Script SHA-256 values:

- `v57_m60_N37_local_vs_fullactive_pernode_audit_v3.py`: `0CAAFEA3C3143CC2F25B0DAD3FED52B44367FCD98024F9F6E9639CFA1CBDC6A9`.
- `v57_f5_m60m61m62_center_map_fixed_extract_v1.py` (failed over-sampled-binning prototype): `034E8AA4DD1A84A11CA6B48BF605DB4CEFC0FB3B146C8FCCD2F372645D3B6C94`.
- `v57_f5_m60m61m62_center_map_fixed_extract_v2.py`: `7A010E0E98904576692AF13BCA9B6D53122BD311EFD369C6CB5947E548CA9EB1`.
- `v57_f5_m60m61m62_fullactive_pernode_audit_v1.py`: `1345D1EAD13EC89C022C6D8F8F8D6A1CC0A5A50D100D0F9E601747198E27A976`.

See `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_v57_center_array_and_three_order_extraction_20261103.md` for numerical results, hashes and remaining work.


## NR256×64 radial pupil diagnostic

The NR256 run was executed with the existing runner `v57_fullcore_active_masked_band_v1.py` using fiber 5, 365.5 nm, order 62, subpixel 0.5 µm, NR=256, NPHI=64; it produced 37/37 per-source NPZ, `result.json`, and `result.npz`. Command form: `python -B work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_active_masked_band_v1.py 5 365.5 62 0.5 256 64`. Runner SHA-256: `1A05136D13683C98A4AF401024B0F4BA383DE1A0E886AC904F529D05965B92F7`. Output and all four radial levels are summarized in the checkpoint. This level confirms continued non-convergence and must not be treated as scientific resolution evidence. No dependencies were installed and no OpticStudio process was accessed.


### Incomplete NPHI128 diagnostic

`corepsf_masked_band_v1/f5_365.5_m62_N37_p128x128_s0.5_w101/partial_interrupted_manifest.json` preserves the first eight per-node files from the 37-node `NR128×NPHI128` run. This run was intentionally stopped (PID22324) to prioritize an independent physical-center, actual tilted-detector 2D pixel-area RS prototype. It has no aggregate summary; the partial files are not convergence evidence.


## Actual tilted-detector fixed-pixel RS diagnostic

Version 3 runner: `v57_center_tilted_RS_fixed_pixels_v3.py`, SHA-256 `7C21711B77EB659A0301801E59DD5DBF00ACD630B2647F3032CA69C4DF9155C0`. It binds fiber 5's physical center from v60 field-minus-offset, fits degree-8 map and OPL+chief-distance from a 64×128 direction grid with 20% held out, derives the curved Camera_OAP surface Jacobian analytically, uses Gauss-Legendre radial × uniform azimuth quadrature at the requested propagation grid, evaluates blockwise scalar RS on actual tilted detector subpixels, sums 3×3 area samples per 9µm pixel, and masks global pixels outside the 8192² array without renormalizing. Commands run from repository root:

```powershell
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_center_tilted_RS_fixed_pixels_v3.py 365.5 61 64 128 3 3
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_center_tilted_RS_fixed_pixels_v3.py 365.5 61 64 128 21 3
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_center_tilted_RS_fixed_pixels_v3.py 365.5 61 64 128 51 3
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_center_tilted_RS_fixed_pixels_v3.py 365.5 61 64 128 101 3
```

Outputs reside under `tilted_RS_fixed_pixel_v3/`; exact JSON/NPZ hashes and peak/window results are in the checkpoint. The 51²/101² FWHM and peak drift do not converge; treat this only as method diagnosis, not a resolution verdict. Failed v1/v2 runs have separate error manifests and no science outputs. Version 4 decouples the fit input grid (128×64) from propagation quadrature and is a fresh run to isolate under-sampling.


## 2026-11-03 phase/pixel controls

From repository root, with Python 3.12.4, NumPy 1.26.4, SciPy 1.13.1 (no package installation):

```powershell
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_tilted_RS_phase_sampling_audit_v1.py
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\tilted_detector_airy_control_v6.py
python -B work\02_analysis_code\multifiber_echelle_python_validation_20261102_v7\v57_center_pixel_phase_convergence_v2.py
```

These are independent controls/diagnostics, not the final whole-band model. Exact scripts, source-table hash, run logs, and JSON outputs are saved in matching `work/04_results_and_datasets/.../v7/{phase_sampling_audit_v1,tilted_detector_airy_control_v6,v57_center_pixel_phase_convergence_v2}/` folders. The v57 single-pixel integral is explicitly unconverged; it provides no FWHM result.
