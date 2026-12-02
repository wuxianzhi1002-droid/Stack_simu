# v66 deduplicated v65 image-grid/window audit

Read-only validation of the v65 pilot audit. v65 emitted two identical rows per selected fiber/node because the report was produced from the two image settings. This version verifies the paired records are exactly equal, keeps one canonical row per unique fiber/node pair, and summarizes the five unique fields. It does not rerun optics and does not modify v65.

Task `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

## Environment and command

- Existing Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`, standard library only.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v66/deduplicate_image_grid_pilot_audit.py'
```

## Input/output and scope

- Read-only input `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v65/image_grid_window_audit.json`.
- New output `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v66/`.
- Five selected worst-edge fields only; not full-core image-grid/window or final FWHM qualification.
