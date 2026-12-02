# v62 pixel-integration convergence audit

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

v61 is preserved as a preflight path error and did not read data or start science computation. v62 is a small corrected-path wrapper that loads the unchanged v61 deterministic post-processing functions, supplies the repository root explicitly, and writes only to the new v62 result directory. No OpticStudio launch occurs.

## Environment and command

- Windows 11, Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`
- Existing NumPy/SciPy environment; no dependency changes.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v62/audit_pixel_integration_convergence.py'
```

## Inputs and outputs

- Read-only inputs: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/` saved Huygens NPZs, JSON and manifest; the preserved v61 Python implementation.
- New output only: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v62/`.
- Tests 9 μm detector-pixel midpoint integration at 0.5 and 0.25 μm subpixel spacing using the same bilinear interpolation of fixed 0.5 μm native Huygens grids; no post-clipping renormalization.

## Qualification boundary

This checks only midpoint pixel-area quadrature convergence. It does not establish convergence of native pupil sampling, native image sampling/window, 37-node core sampling, spectral differential step, fullband response, crosstalk, or final instrument resolution qualification.
