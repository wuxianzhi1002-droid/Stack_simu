# Camera stage reproduction

## Scope
Native Optiland geometric model: collimated input, reflective echelle, two CaF2 prism faces, decentered conic paraboloid, one fixed CCD. The accepted prism stage and paper V3 parameters are read-only inputs; this stage does not modify them.

## Environment
Use `work/06_environment/open_optics_validation_20261001/Scripts/python.exe` from the repository root. Recorded versions: Optiland distribution 0.6.2 / module 0.6.1; NumPy/SciPy, Matplotlib and Plotly. No random numbers are used.

## Reproduction commands
```powershell
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/01_simulation_models/optiland_paper_camera_20261106_v1/build_camera_model.py *> work/01_simulation_models/optiland_paper_camera_20261106_v1/build_stdout.log
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/01_simulation_models/optiland_paper_camera_20261106_v1/camera_convergence_validation.py *> work/01_simulation_models/optiland_paper_camera_20261106_v1/convergence_stdout.log
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/01_simulation_models/optiland_paper_camera_20261106_v1/camera_final_analysis.py *> work/01_simulation_models/optiland_paper_camera_20261106_v1/final_analysis_stdout.log
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/01_simulation_models/optiland_paper_camera_20261106_v1/line_profile_convergence.py *> work/01_simulation_models/optiland_paper_camera_20261106_v1/line_profile_dense_stdout.log
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/01_simulation_models/optiland_paper_camera_20261106_v1/make_camera_figures.py *> work/01_simulation_models/optiland_paper_camera_20261106_v1/figures_stdout.log
& work/06_environment/open_optics_validation_20261001/Scripts/python.exe work/01_simulation_models/optiland_paper_camera_20261106_v1/finalize_camera_manifest.py
```

Every native run checks the hash of the frozen prism code/output and the V3 paper parameters, order intervals, CaF2 material and design source.

## Parameters
- 88 assigned echelle orders, m=44–131; 200–600 nm allocation from the frozen V3 order table.
- 54.49 grooves/mm, 46° blaze, 7.5° gamma; accepted CaF2 prism model.
- Off-axis parent paraboloid R=−597.9513383087916 mm, k=−1, 35 mm decenter, Ø68 mm clear aperture. Patch center is 350 mm from the nominal prism exit along the band-centered camera axis.
- Fixed CCD: 2048², 13.5 µm pixels, one plane. Primary slit field 20×30 µm, rotated −15° once, ideal f_col=300 mm angular boundary; old 30×50 µm baseline is compared.
- Full band uses 9 and 17 wavelength nodes per order; worst pair pupil sampling 25→73→145. Local adjacent-wavelength convex hull segments are swept by CCD column, then expanded by a 13.5 µm square for a pixel-phase-independent support check.

## Result authority
Use `camera_local_sweep_final.json` and `full_band_local_swept_gaps_final.csv` for final geometry/pixel separation. The 17-node local segment method preserves the curved order traces. Whole-order convex hulls fill space between wavelengths and are retained only as an intentionally over-conservative diagnostic. `camera_scan_summary.json` and `camera_convergence_summary.json` are intermediate/coarse records; they do not supersede the final local sweep.

Use `line_profile_dense_convergence.json` for the highest-sampled primary line profile; the 9×9/6×32 data remain in `line_profile_summary.csv`. Both are geometric finite-slit plus pixel-integrated widths without a diffraction PSF, and neither is the instrument FWHM. No 0.04 nm system-resolution pass is claimed.

## Main outputs
Native prescription `optiland_native_camera_model.json`; per-face trace arrays and indices `raw_native_face_traces_v2.npz` / `raw_trace_case_index.csv`; full-band spectrum pages `camera_stage_interactive_final.html`, `camera_worst_pair_zoom_interactive.html`; static figures `full_band_detector_map.png` and `worst_pair_44_45_zoom.png`; manifest `manifest.json`.
