# v43 Biconic native physics/dispersion repair

Exact task `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` and report `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`. Run from repository root with the existing `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe work/02_analysis_code/multifiber_echelle_zemax_20261101_v43/audit_native_biconic.py`.

## Frozen inputs and provenance

- v41 model: `work/01_simulation_models/multifiber_echelle_zemax_20261101_v41/native_clear_fixed_three_biconic_echelle.zmx`, SHA256 `5cddb38e16768939a880338e0e88a8808af56be41ca6e750e826f19f56221ac7`.
- v41 replay report: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/native_biconic_replay.json`, SHA256 `e7ba7e7eb3113a5590d02bfbd2da05e7920f69a9b99a554cab1674ea3ce90bdd`.
- v41 continuation SHA256 `4c670df2509ec88351977ce0254d470ed1e529fa1a307a67a5b9ce518d59977d`; source config is `work/02_analysis_code/multifiber_echelle_zemax_20261101_v41/config_p1.json`.
- Material is read from `native_biconic_replay.json` → `geometry.material` as the complete Sellmeier catalog dictionary. Recorded name `SUPRASIL_1_2A`, wavelength range `0.18495–2.3259 μm`; catalog file `D:\Users\wuxianzhi\Documents\Zemax\Glasscat\HERAEUS.AGF`, SHA256 `2a6e37450909e7ea9abf681ec9f9bf4b98e5c23950a5bbd674109fa206e002d6`. The script checks the current catalog SHA before launching OpticStudio and passes the recorded dictionary to `native_common.index`; it does not extrapolate beyond the catalog range.
- Imported frozen helpers: v41 `replay_native_biconic.py` SHA256 `6615189eb46ba8fef3272f6326ccffe2c00daf1e7f0f28eac5f3cb35a4b72796`; v38 `biconic_native_gate.py` SHA256 `3fc55e9b8f50feb5fd671678faf37d50d63818dcf6badfd1d94891c1f2537684`; v17 `diagnose_native_geometry.py` SHA256 `9fea9c35dd427815b012b27fa725da6093fbc685b2f394b9da90ddb1203b8431`; v8 `native_common.py` SHA256 `df443a8bc0067b242d7daf7459626d5bf6cdce13957a69ad3b580ad405070af5`.
- Existing dependencies only: OpticStudio 2024 R1, POP_V2 Python 3.11, NumPy, SciPy, pythonnet/ZOS-API. No package installation, remote host, or GPU.
- No random sampling; no random seed.

## Run scope and outputs

The script replays 37 full-core area nodes × 61 angular nodes × five fibres at 200/400/600 nm through each native surface. It independently audits Biconic sag-normal reflection, grating direction, Snell refraction, forward segments, and first obstruction by finite mirror/prism bodies. It also traces fixed-order chief rays at ±0.010/±0.005 nm for detector-plane local dispersion, keeping the same physical surfaces. Output is confined to `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/`; script refuses to overwrite an existing version directory and closes only its owned application.

The three-wavelength sampled audit is not a fullband scan, Huygens PSF, pixel-integrated LSF, FWHM qualification, or final 0.020 nm pass.

## Exact command

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v43/audit_native_biconic.py'
```

The failed v42 source and output are preserved. Do not rerun v42 or write into its output directory.
