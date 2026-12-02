# Reproduction: v57 surface and material binding audit (v1)

## Command
From repository root, run:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_surface_material_binding_v1.py
```

## Environment and scope
- Python 3.x; standard library only (`json`, `hashlib`, `pathlib`, `math`). No package installation and no OpticStudio process/API calls.
- Read-only inputs: the frozen v57 ZMX, v57 `input_binding.json`, the derived `prescription_table_v57.json`, V53 `surface_table.json`, and the native glass record embedded in V41 `native_biconic_replay.json`.
- The program checks file hashes and binding links, compares all 12 surface poses/radii/conics/material labels/apertures, and checks the glass catalog hash and wavelength interval against 200–600 nm.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_surface_material_binding_audit_v1/summary.json`.

## Current run
- Code SHA256: `ce8e9c740d1db2b7d6d745c66c9147b31bf5c008bfb7fd0878c85f8395002e8f`
- Summary SHA256: `f22f291025c9c1f7f8962ef20b23405d4482ec338c898dfba8b4532f42c7be25`
- Result: L1 binding audit passed. Maximum position delta = 4.907292350253556e-10 mm; maximum rotation-element delta = 4.992672941739329e-13. The SUPRASIL_1_2A catalog file SHA matches its embedded native record, and its declared 0.18495–2.3259 µm interval contains 0.200–0.600 µm.
- The result verifies only model/table/material identity and declared dispersion range. It does not validate end-to-end propagation, mechanical occlusion, diffraction efficiency, detector coverage, or extracted FWHM. Prism solid/mechanical geometry remains undefined.
