# v64 native Huygens image-grid/window pilot

Task `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

For each fiber, select the 400 nm/order-56 core node with the largest saved v63 Huygens border-sample fraction. Run two new native OpticStudio Huygens analyses at 256×256 pupil sampling: 512×512 image at 0.25 μm spacing (same nominal image window as v63) and 512×512 image at 0.5 μm spacing (twice the linear image window). Preserve native absolute field/chief coordinates, raw unnormalized intensity, CFG/TXT/NPZ and model; no clipping renormalization.

This is a ten-case diagnostic pilot only. It is not a full-core convergence comparison and does not establish line-width qualification.

## Environment and command

- Existing local Ansys Zemax OpticStudio 2024 R1, ZOS-API license, Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`.
- No dependencies installed.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v64/pilot_huygens_image_grid_window.py' 2>&1 | Tee-Object 'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v64_console.log'
```

## Inputs and outputs

- Read-only v63 model and 185-field report: corresponding v63 model/results folders.
- New v64 model and ten native PSF cases: same-version model/results directories.
- Console log is stored outside the result directory to avoid changing the frozen output manifest after creation.
