# Reproduction: v57 fixed calibration 0.25 nm / 0.125 nm holdout

## Purpose and scope

Measure centerline order-track interpolation error with an independent direct-trace midpoint set. For every contiguous active-array fiber/order segment, use PCHIP separately on detector-local x(λ) and y(λ), calibrated from the existing 0.25 nm direct geometry nodes; evaluate the intervening 0.125 nm midpoint by a new v57 ray trace. This verifies the geometric wavelength mapping only. It does not compute finite-core LSF, order efficiency, physical extraction, full-band acceptance, or detector-package obstruction.

## Reproduction

From repository root, using the existing Anaconda Python 3.12.4 environment (NumPy 1.26.4, SciPy 1.13.1):

```powershell
python -X utf8 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_calibration_0p25nm_holdout_0p125.py
```

No package was installed. The run was performed at BelowNormal priority, PID 22088.

## Inputs and output

- Fixed model: v57 ZMX SHA-256 `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`.
- Surface table: v53 SHA-256 `66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5`.
- Source table: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json`, SHA-256 `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`.
- Direct geometry calibration nodes: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_geometry_refined_0p25nm.json`, SHA-256 `F4E5E49F08E811907CBB3BCB37392429A4E7D5AECDFC0BC4FF439D6AB4F45D8D`.
- Runner SHA-256: `3D8462D254BD89F7457CE53DE5F5131117BD2D892BD3467176CD23DC90AC577E`.
- Result: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_calibration_0p25nm_holdout_0p125.json`, SHA-256 `23A68E59C60187B2799D6F9B31FBB2B3ACF8F52A53DAFF31B1DA955E165C0D68`.

## Fixed mapping rule and observed residual

The geometric mapping rule is now fixed for the next finite-source extraction prototype: one PCHIP per fiber/order/contiguous active-array segment, fit to all direct 0.25 nm calibration nodes; never extrapolate beyond a segment; evaluate through a detector-local dispersion tangent. For the independent 0.125 nm holdout, 375 segments and 17,508 midpoint traces were evaluated. Maximum equivalent wavelength residual was `5.00073e-5 nm`, RMS `3.87948e-6 nm`, P99 `2.24074e-5 nm`. Two-dimensional sensor-position error was max `0.45009 px`, RMS `0.02332 px`, P99 `0.11350 px`; its maximum cross-dispersion component was `0.44846 px`, while maximum dispersion-axis error was `0.04693 px`. Adjacent direct chord direction reversals: 0 of 17,133; minimum local dispersion speed: 300.91 px/nm.

The pixel-position metric and wavelength-solution residual are distinct. Most 2D centroid residual is cross-dispersion; do not convert it to wavelength error. The equivalent wavelength residual is a centerline calibration diagnostic, not an FWHM uncertainty bound.

## Validation status

L1: Python compilation and execution passed; all 17,508 direct midpoint traces succeeded and were serialized. L2: centerline interpolation holdout at 0.25/0.125 nm passed the declared geometric mapping screen. L3: not established. This is not an optical resolution result and cannot establish a `≤0.020 nm` full-core LSF. Next work: actual per-source wavefront PSFs, incoherent full-core sum, a fixed global 9 µm pixel extraction window, 37/91/181 spatial quadrature comparison, then full-band worst-case and handoff refinement.
