# v61 pixel-integration convergence audit

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

This independent post-processing version does not launch OpticStudio and does not write into v60. It verifies the 185 saved v60 Huygens NPZ hashes against the v60 frozen manifest, then repeats fixed-detector 9 μm pixel midpoint integration using the same bilinear interpolation of the same 0.5 μm Huygens intensity grids at 0.5 and 0.25 μm subpixel spacing. It compares raw integrated power and the same 400 nm projected LSF/FWHM extraction against the task's numerical gate. The audit also records the known v60 manifest/log hash timing mismatch without modifying v60.

## Environment and command

- Windows 11; Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`
- NumPy and SciPy from the existing `POP_V2` environment; no packages installed.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v61/audit_pixel_integration_convergence.py'
```

## Inputs and outputs

- Input: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/` Huygens intensity NPZs, JSON field geometry and manifest.
- Output: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v61/` per-fiber pixel arrays, comparison JSON, and SHA manifest.
- No model, input, v60 file, or system installation is changed.

## Scope

This checks midpoint pixel-area quadrature convergence only, using fixed 0.5 μm native Huygens image samples. It does not establish convergence of the native pupil sample, native image sample/window, 37-node core quadrature, spectral differential step, fullband response, crosstalk, or final instrument resolution qualification.
