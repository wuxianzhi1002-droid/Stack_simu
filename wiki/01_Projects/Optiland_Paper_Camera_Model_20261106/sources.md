# Sources — Optiland paper camera stage

All paths below are repository-relative. The upstream files are frozen inputs; this camera task did not modify them.

| Source | Use |
|---|---|
| `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json` | Paper V3 echelle and system parameter set. SHA-256 is recorded in the camera `manifest.json`. |
| `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv` | Assigned order and wavelength intervals for 200–600 nm. |
| `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_caf2_2014.json` | CaF₂ dispersion data used in the upstream prism model. |
| `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py` | V3 design implementation and parameter definitions. |
| `work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/build_prism_model.py` | Frozen upstream Optiland prism builder; its hash is recorded in the camera manifest. |
| `work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/ray_traces_all_conditions.csv` | Frozen upstream prism trace output; its hash is recorded in the camera manifest. |
| `work/01_simulation_models/optiland_paper_camera_20261106_v1/optical_geometry.json` and `optiland_native_camera_model.json` | Camera, detector, and native sequential prescription used by this stage. |
| `work/01_simulation_models/optiland_paper_camera_20261106_v1/camera_local_sweep_final.json` | Authoritative local full-band order-support and pixel-square separation result. |
| `work/01_simulation_models/optiland_paper_camera_20261106_v1/line_profile_dense_convergence.json` | Highest-sampled finite-slit and pixel-integrated representative line profile. |
| `wiki/01_Projects/Optiland_Paper_Camera_20261106/INDEPENDENT_CAMERA_REVIEW_v1.md` | Independent reconstruction and review of saved native ray arrays. Owned by the source review task; referenced but not modified here. |
| `work/01_simulation_models/optiland_paper_camera_20261106_v1/manifest.json` | SHA-256 and byte-size inventory for six frozen inputs, source code, and generated outputs. |

## Interpretation boundary
The local swept order-support gap is geometric ray-support evidence with finite wavelength/pupil sampling. The line-profile width excludes a diffraction PSF. Neither file establishes L3 instrument performance or a continuous-band proof between all sampled wavelengths.
