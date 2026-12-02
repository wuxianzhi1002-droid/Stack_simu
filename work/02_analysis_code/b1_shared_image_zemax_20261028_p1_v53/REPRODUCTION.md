# B1 P1 v44–v53 local reproduction record

Task: `TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`, phase P1. This package contains only the approved local sequential geometric-optics work. It does not run cloud/GPU, PSF/POP, full spectrum, inverse fitting, fiber-internal propagation, or a fabricated mechanical assembly.

## Frozen environment and inputs

- Windows local host; Ansys Zemax OpticStudio 2024 R1.00, API version reported by the application as `231205`.
- Python: `D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe`, Python 3.11.15, NumPy 2.4.4, installed `pythonnet`.
- ZOS-API helper: `work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py`.
- Final source model: `work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx`, SHA256 `e39dbf1aff03fe3cc09974c367bf66bcf7bf0bce1dc16c57da2e3064c937d88`.
- The model is a nominal ideal OACF OAP pair, not a vendor part file. M1: `R=-406.4 mm`, conic `-1`, `Y0=-406.4 mm`; M2: `R=-812.8 mm`, conic `-1`, `Y0=-812.8 mm`; both surface materials read back as `MIRROR`. Object-to-M1 vertex distance is 406.4 mm. One fixed image plane is 813.0 mm after the M2 vertex. The signs and focus were selected by the saved in-memory native scans v42/v43, then frozen in v44.
- The object field definition is five ROI centres (C/Xm/Xp/Ym/Yp), sixteen boundary points per 200 μm ROI, and a 5×5 auxiliary grid; 110 field points total. Each field has chief plus eight pupil-edge rays at object NA 0.0125. Wavelengths are 200/400/600 nm.

## Exact commands used

Run only when no OpticStudio process is already open; each program refuses pre-existing OpticStudio processes and closes only its own API application.

```powershell
& 'D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe' 'work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v44/build_converging_m2_fixed_image_model.py'
& 'D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe' 'work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v45/trace_v44_three_wavelength_full_field.py'
& 'D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe' 'work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v46/export_v44_native_layout.py'
& 'D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe' 'work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/derive_aperture_na_metrics.py'
```

The native sign/focus diagnostics were run from v42 and v43 before v44 was saved. Existing versioned output directories are immutable and the scripts refuse non-empty outputs. To rerun, create a new numbered code/result/model version and update only that copy's paths/version constants; do not clear or overwrite prior evidence.

## Evidence and checks

- v44: model saved and opened again in a fresh owned API application; API license valid; model SHA unchanged; OAP radii, conics, OACF `Y0`, coordinate frames and fixed image frame read back.
- v45: three wavelengths ×110 fields ×9 pupils = 2,970 field/wavelength/ray cases, five native endpoint records per case (14,850 rows). All 990 rays per wavelength were valid at each of five endpoints. Reflection-vector closure was <1.2e-15; all three physical segments were forward with cross-track residuals <1.6e-12 mm. One fixed image plane was used for all wavelengths.
- v45's convenience field `roi_200um_projected_axis_lengths_um` had a factor-1000 unit conversion error. Do not use that field. v52/v53 recompute projected 200 μm ROI axes directly as the singular values of the native mapping multiplied by 200 μm; corrected result is about 400.088 ×400.087 μm.
- v46: native OpticStudio `Open3DViewerExport` generated YZ and isometric PNG layouts from v44 at 400 nm; optical signature and model SHA remained unchanged. The layout tool shows its configured 81 layout rays, not the 110-field audit set; the CSV/JSON are the complete field audit.
- v53: local post-processing only, reading saved native trace/build/layout evidence. It reports mirror footprints, sampled image-side NA, mapping, spot radii and all ten centre distances. It does not propagate or alter rays.

## Known incomplete items

The 440 μm bare-cladding calculation is nominal geometry only. Coating OD, ferrules, adhesive, holder, stripped length, cable fanout/bend route, vendor OAP clear-aperture/coating and tolerances have no verified source in this task. The model's mirror semi-diameters are nominal model apertures. No non-sequential mechanical assembly was invented in the absence of dimensions. P1 is delivered for Research review; P2 (PSF/POP, finite-core response, crosstalk) and all later work are not started or authorized here.
