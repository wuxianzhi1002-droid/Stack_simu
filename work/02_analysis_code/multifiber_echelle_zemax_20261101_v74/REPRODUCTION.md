# v74: independent audit and postprocessing recovery (corrected provenance paths)

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

This version does not rerun Huygens. It verifies the complete 905-field v72 continuation, all referenced CFG/TXT/NPZ files, imported v71 hashes, v72 frozen input hashes, finite 256×256 PSF arrays, and five existing non-normalized 9 µm pixel-response files. It then opens the saved v72 native model for chief-ray traces only at 400 nm/order 56, using ±0.005 nm and ±0.0025 nm steps. No PSF analysis is run. The resulting dispersion vectors are used to reconstruct five local pixel-integrated LSF profiles and compare 181-node outputs to the existing 91-node v68 anchor.

The v72 process ended after completing all 905 PSFs and five pixel NPZ files, but before final report/manifest persistence. The captured console error was a missing-source-filename reference in the final SHA collection; v72 outputs remain unchanged. The earlier v71 process exit cause remains unknown.

## Environment and command

- Ansys Zemax OpticStudio 2024 R1, existing local ZOS-API license (dispersion-only trace).
- Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`, NumPy, SciPy, pythonnet.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v74/audit_and_rebuild.py' 2>&1 | Tee-Object 'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v74_console.log'
```

Outputs are new v74 JSON/continuation/manifest files under `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v74/`; no v71/v72 files are changed. The manifest records SHA256/size for all 905 PSF triplets and five pixel-response arrays.

## Qualification boundary

This is a 400 nm/order56 anchor only. A ≤0.020 nm local projected FWHM, if observed, is not full-band resolution qualification. The 37/91/181 node sets are nonnested; sensitivity comparisons do not prove source-area convergence. The wavelength-step comparison checks local geometric dispersion, not complete PSF wavelength interpolation or final extracted spectra.
