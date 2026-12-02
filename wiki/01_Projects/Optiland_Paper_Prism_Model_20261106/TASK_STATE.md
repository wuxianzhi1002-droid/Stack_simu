# TASK_STATE: Optiland CaF2 cross-disperser

Task ID: `TASK_OPTILAND_PAPER_PRISM_20261106_01`

## Goal and phase

Add a native Optiland cross-dispersing prism to the accepted Step 1 collimated-beam/echelle model, then compare adjacent orders that share the same `q=m*lambda`. Model and numerical comparison are complete. The source conversation completed independent review v2 and passed the saved corrected artifacts at L2; see `wiki/01_Projects/Optiland_Paper_Prism_20261106/INDEPENDENT_NATIVE_REVIEW_v2.md`.

## Completed

- Preserved Step 1 inputs and its project-local reflective grating interaction; built new isolated model code and three conditions (no prism, constant-index prism, dispersive CaF2 prism).
- Traced 88 assigned work orders (44–131), three band samples per order, and five common-q samples for each of 87 adjacent pairs; 25 pupil points per bundle, 85,050 total rays across the three conditions.
- Verified CaF2 material, native face interactions, vector Snell reference, full circular-pupil aperture bounds and pupil refinement.
- Corrected a first-run coordinate export error: the design-coordinate grating intersections must be transformed with `H @ R` before reporting local coordinates. The pre-fix hashes and explanation are in the model directory's `coordinate_frame_fix_audit.json`; final results were regenerated.

## Result summary

- CaF2 n(200/400/600 nm) = 1.4953587741 / 1.4418524938 / 1.4335781895. Maximum difference at the material JSON's tabulated reference points: 1.71e-6.
- For all 435 sampled same-q adjacent-order cases, CaF2 gives a positive cross-angle difference from 0.0215409° to 0.0970118°. No-prism and constant-index maximum total angle differences are below 5.5e-14°.
- At the 100 mm free-space comparison plane, exact 2D full-pupil ellipses overlap in all 435 cases by the center-in-ellipse criterion. This does not negate angular separation. A 300 mm focal-length projection would map the angular centers to 0.1128–0.5080 mm, but is analytical only.
- The exact 25 mm circular pupil passes the grating and both prism clear apertures at every sampled band/q point. Minimum grating margin is 7.00554 mm; minimum CaF2 face margin is 1.35803 mm.
- 25 vs 73 pupil samples changed calculated bounds by at most 5.7e-14 mm; maximum affine-fit residual was 3.8e-14 mm.

## Key files

- Model and results: `work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/`
- Main source: `build_prism_model.py`; reproduction: `REPRODUCE.md`; full manifest: `manifest.json`.
- Validation summary: `step2_prism_validation_summary.json`; ray-level data: `ray_traces_all_conditions.csv`; pair results: `matched_adjacent_order_separation.csv`.
- Interactive HTML and static PNG: `step2_prism_interactive.html`, `step2_prism_model.png`.

## Validation status and boundary

L2 native geometric tracing with independent vector Snell/material checks. This is not a full instrument acceptance result: no camera, detector, slit/fiber, PSF/FWHM, throughput, blaze efficiency, polarization, or continuous-waveband convergence is included. The HTML's embedded Plotly, 3D traces and absence of external script URLs passed static checks; the browser tool refused local `file:` navigation, so no live browser interaction test was performed. Independent review v2 verified all 8 manifest inputs and 17 outputs, including the corrected grating-local coordinates.
