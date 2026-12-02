# v60 face-sequence optical model figure

## Bound inputs
- Original Zemax prescription: `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx`
- ZMX SHA-256: `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb` (matches task binding). The source model was read only.
- Saved geometry/ray export: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json`
- Export SHA-256: `e10eb17996b08976e9ca1555f46508a630fb35dfb16187960c762da7443b11d4`; identity is bound to the same model and `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.
- At preflight and final audit, no OpticStudio/Zemax process was present. No simulation or ray trace was launched.

## Generation
From the repository root in PowerShell:

```powershell
python work/02_analysis_code/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/render_v57_face_sequence_model_figure.py
```

Environment: Python 3.12.4, NumPy, Matplotlib 3.8.4, Pillow 10.3.0; no random seed. The script verifies bound input hashes and each case's 12 intercept status records. OAP surface meshes use ZMX CURV/CONI and CLAP aperture; plane faces use SQAP/OBDC. Saved ZOS-API global frame transforms position and orient all faces. Ray paths use the saved S0 source point and saved surface intercepts; arrowheads follow propagation.

The figure labels sequential faces `S3, S6, S9, S12, S15, S18, S21, S24, S27, S30, S33, S36`. The adjacent table lists ZMX surface type, comment/role/material, prescription curvature or aperture dimensions, and Euclidean distance between successive saved global frame origins. This is a geometric frame-origin gap, not an optical path length. The audit JSON stores each face's global origin/axes, all 36 ray-hit coordinates and statuses, and surface equation residuals. Prism entry/exit faces are rendered separately; dotted connectors do not assert sidewalls or a complete solid.

## Outputs and verification
- PNG: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/v57_zemax_face_sequence_geometry_v60.png` (4545 x 2445 px).
- Editable vector SVG: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/v57_zemax_face_sequence_geometry_v60.svg` (no embedded raster image).
- Audit: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/geometry_ray_figure_audit.json` (12 face records, 36 ray-hit records).
- All ray hits: success=1, error=0, vignette=0. Maximum recomputed hit-to-surface equation residual: `9.120e-14 mm`.

This is a prescription geometry and three discrete central-ray visualization, not continuous full-band, PSF, throughput, LSF, resolution, or field-wide qualification. Prism sidewalls/solids, mounts, baffles, grating groove microprofile, and detector pixel grid are not defined by the plotted sequential surface prescription and were not added. Wavelength/order labels are saved plot cases (200/400/600 nm; m=111/56/37); they do not claim the native saved ZMX is a full-band model.

## SHA-256
- `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx` — `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json` — `e10eb17996b08976e9ca1555f46508a630fb35dfb16187960c762da7443b11d4`
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/render_v57_face_sequence_model_figure.py` — `1abd34267119664367aa45cff0d927dec2bc33429f925ef0680dccbe380758e7`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/v57_zemax_face_sequence_geometry_v60.png` — `78c89a6f7ab81fb6e62546c605990bc04a8039abb23e52344a4f5aab878c08e4`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/v57_zemax_face_sequence_geometry_v60.svg` — `548b93725b4e6b5e9b06821940ea6f8cbd35c510f67bdd871a08ade3deda305d`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60_face_sequence_geometry_figure/geometry_ray_figure_audit.json` — `5dbeeb9a07c9533a83c77e2d54fb1e5156f0c86271be4b743fad3f562fc415a3`
