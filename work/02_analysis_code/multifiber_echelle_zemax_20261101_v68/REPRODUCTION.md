# v68 91-node full-core Huygens run

Task `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

Runs five fibers × 91 equal-area nodes covering each 400 μm circular core at 400 nm/order 56, with native OpticStudio Huygens PSFs at 256×256 pupil, 256×256 image, 0.5 μm spacing, `Normalize=False`, `UseCentroid=False`. Uses the same golden-angle equal-area disk sampler as v43/v60 but with n=91; node sets are not nested. Saves every raw array/CFG/TXT, checkpoint, model, weighted 9 μm pixel response and preliminary local LSF. Does not reuse v43 geometric ray bundles. Reproduction preserves failed/incomplete outputs and refuses to overwrite existing results.

## Environment and command

- Ansys Zemax OpticStudio 2024 R1, existing local ZOS-API license.
- Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`, existing NumPy/SciPy/pythonnet only; no installs.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v68/run_91node_core_huygens_400nm.py' 2>&1 | Tee-Object 'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v68_console.log'
```

The console log is outside the result directory so it cannot race the manifest hash.

## Frozen inputs and output

Same fixed v57 Zemax prescription and validated geometry/field/grid gates as v60/v63. v60 37-node Huygens is read only for task/identity completeness; no v60 optical response is reused to form v68 PSFs. New model: `work/01_simulation_models/multifiber_echelle_zemax_20261101_v68/fixed_v57_91node_full_core_400nm_order56.zmx`; new data: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v68/`.

## Qualification boundary

This is a same-wavelength/order source-node count comparison only. Because the deterministic equal-area node sets are not nested, the 37-to-91 difference includes sample relocation as well as increased node count. It does not qualify the full 200–600 nm band, image-window convergence, wavelength-step convergence, crosstalk, or final extracted FWHM.
