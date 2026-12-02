# v59 actual Zemax surface and ray figure

## Inputs and method
- Bound model: `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx`
- Bound model SHA-256: `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb` (required binding value).
- Previously exported ZOS-API geometry/ray data: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json`
- Geometry/ray JSON SHA-256: `e10eb17996b08976e9ca1555f46508a630fb35dfb16187960c762da7443b11d4`. It is bound to the same model SHA and task `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.
- The rendering source parses the bound UTF-16 ZMX prescription (surface type, CURV, CONI, CLAP, SQAP, OBDC) and applies saved global frame origins/axes. OAP clear apertures are tessellated from the conic sag equation. Flat sequential surfaces are rendered at their prescribed clear apertures. Ray lines use the saved central-field source point and saved surface intercepts; no ray is interpolated or re-traced.
- The three ray cases are the saved 200 nm/order 111, 400 nm/order 56, and 600 nm/order 37 cases. The original on-disk ZMX remains bound at 400 nm; other wavelengths/orders were in-memory plotting cases in the saved export. These three samples do not establish continuous-band behavior.

## Reproduction
Run from the repository root in PowerShell:

```powershell
python work/02_analysis_code/multifiber_echelle_zemax_20261101_v59_optical_model_render/render_v57_actual_surface_ray_model.py
```

Environment used: Python 3.12.4, NumPy, Matplotlib 3.8.4, Pillow 10.3.0. No random seed is used. The script does not start OpticStudio and refuses unexpected model/trace hashes or incomplete/failed ray cases.

## Outputs
- High-resolution PNG: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render/v57_zemax_actual_surface_ray_model_v59.png` (2838 x 2292 px).
- Editable vector SVG: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render/v57_zemax_actual_surface_ray_model_v59.svg`.
- Machine-readable geometry, ray, scope, and residual audit: `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render/geometry_ray_figure_audit.json`.

## Verification and limits
The script renders 12 prescription surfaces and 3 saved ray cases with 12 surface intercepts each, all success=1/error=0/vignette=0. It recomputes the ray-hit residual against the corresponding prescription surface equation; see the audit JSON for the maximum. The plot is a geometry/path figure, not a PSF, throughput, full-field, full-band, LSF, or resolution qualification. Prism edge connectors are dotted visual guides between modeled entry/exit faces; sidewalls, mounts, detector pixels, groove microstructure, and unmodeled mechanical details are not invented. The detector aperture is shown as the specified SQAP.

## Artifact hashes

- `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx` — SHA-256 `ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json` — SHA-256 `e10eb17996b08976e9ca1555f46508a630fb35dfb16187960c762da7443b11d4`
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v59_optical_model_render/render_v57_actual_surface_ray_model.py` — SHA-256 `aebf82fa9586c51c846eddb288a9d602e5a21911eecc7794bb5c0be7532c82f5`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render/v57_zemax_actual_surface_ray_model_v59.png` — SHA-256 `9650094568bae8ef9932fc87c3de3e45ed242d52bb6a18bff48be42b202e65aa`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render/v57_zemax_actual_surface_ray_model_v59.svg` — SHA-256 `5f239f3e5378e361a3d7734a0614bf96cd4b157b8f4f5de68e4647ed26527491`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render/geometry_ray_figure_audit.json` — SHA-256 `ce0e45539c9440a58d32e1ee3a9ba9c9709137f236e6fee79b726ca1b504414d`
