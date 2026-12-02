# v65 image-grid/window pilot audit

This read-only post-process compares the five v64 worst-edge source-node Huygens PSFs to their matching v63 256×256, 0.5 μm PSFs. It checks that the v63 intensity grid is a central subset of the v64 512×512, 0.5 μm expanded-window image, and compares the v63 image with v64 512×512, 0.25 μm data sampled at matching coordinates for the same-window, finer-grid test. Integrated values are raw Huygens intensity times image-grid area; no normalization is applied.

Task `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

## Environment and command

- Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`, existing NumPy only.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v65/audit_image_grid_window_pilot.py'
```

## Inputs and outputs

- Read-only inputs: v63/v64 field reports, delivery manifests, and selected raw Huygens NPZs.
- New output only: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v65/`.

## Limits

Only five worst-edge fields are compared. This is a diagnostic screen, not a full-core/window convergence result or final line-width qualification.
