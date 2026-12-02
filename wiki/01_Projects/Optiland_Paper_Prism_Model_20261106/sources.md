# Sources

## Frozen scientific inputs

- `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json` — echelle, beam and CaF2 prism system parameters; SHA-256 `7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95`.
- `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv` — assigned 88 work-order bands; SHA-256 recorded in model `manifest.json`.
- `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_caf2_2014.json` — Corning CaF2 Code9575 2014 coefficients relative to N2 at 20 C; source URL and tabulated reference points are in the JSON; SHA-256 `82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6`.
- `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py` — source geometry and design-coordinate definitions; SHA-256 `2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555`.

## Reused Step 1 model components

- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/project_grating_interaction.py` — explicit project-local reflective grating direction interaction; no installed Optiland files changed.
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/model_coordinate_mapping.json` — accepted Optiland/design coordinate transform.
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/step1_validation_summary.json` — Step 1 geometric checks and boundary.
- `wiki/01_Projects/Optiland_Paper_Prism_20261106/HANDOFF.md` — task parameters, geometry and acceptance criteria supplied by the source thread.
- `wiki/01_Projects/Optiland_Paper_Parameters_Step1_20261105/ORDER_OVERLAP_DIAGNOSIS_20261106.md` — evidence that adjacent orders at matching `m*lambda` were coincident before adding cross-dispersion.

## New outputs

- `work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/manifest.json` — exact input/output hashes and validation checks.
- `step2_prism_validation_summary.json`, `ray_traces_all_conditions.csv`, `matched_adjacent_order_separation.csv`, `order_band_footprints.csv`, `pupil_convergence.csv` — native run and numerical comparisons.

## Independent source-thread review

- `wiki/01_Projects/Optiland_Paper_Prism_20261106/INDEPENDENT_NATIVE_REVIEW_v2.md` — standard-library-only independent reconstruction of all 85,050 native CSV rows, corrected grating-local coordinates, per-face Snell positions/directions, full-disk affine bounds, 2D ellipse overlap and manifest hashes. Reported max face direction residual 1.36e-15, grating local coordinate residual 1.78e-15 mm, and confirmed 435/435 CaF2 beam-area overlaps.
