# v72: resume v71's 181-node full-core Huygens batch

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

This independent recovery version preserves all v71 files. It imports the verified v71 prefix of 552/905 completed Huygens cases read-only, verifies per-file SHA256 and NPZ array shape/finiteness, then computes only cases 553–905 with the same v57 prescription and settings: 400 nm/order 56, five 400 µm cores, 181 equal-area nodes per core, 256² pupil and image, 0.5 µm image spacing, non-normalized intensity, fixed 9 µm pixels. The extra v71 CFG for the interrupted next case is not treated as completed and is not reused.

The earlier v71 processes disappeared after case 552. No exit code or cause was recorded; the cause remains unknown and is carried into the v72 recovery record and manifest. The v72 code writes only to its own versioned model/results directories.

## Environment and command

- Ansys Zemax OpticStudio 2024 R1, existing local ZOS-API license.
- Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe` with NumPy, SciPy, pythonnet.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v72/run_181node_core_huygens_resume.py' 2>&1 | Tee-Object 'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v72_console.log'
```

Inputs include the original v57 fixed model and gates, v63 comparison report, plus the v71 `continuation.json` and 552 completed sets of CFG/TXT/NPZ. Each imported file is SHA256-recorded in `recovery_preflight.json` and the final manifest. New fields and final analysis are stored only under v72.

## Qualification boundary

This is still a 400 nm/order 56 source-node density anchor only. It is not full-band, strict source-quadrature convergence, image/window convergence, wavelength-step convergence, crosstalk, or final 0.020 nm qualification. The prior v71 exit cause is unknown.
