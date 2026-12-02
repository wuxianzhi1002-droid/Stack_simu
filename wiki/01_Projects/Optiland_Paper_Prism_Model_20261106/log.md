# Log

## 2026-11-06 — native CaF2 cross-disperser model

- Created isolated model directory `work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/`; Step 1 and source V3 files were not modified. Verified frozen parameter, material and design hashes against the handoff.
- Exploratory material probe initially treated Optiland's wavelength-in-micrometers input as nanometers, yielding an erroneous n(400 nm)=0.999974. Caught before the accepted run; corrected the project-local material method to use `lambda_um**2`. Production n(400 nm)=1.4418524938 and matches the independent four-term formula. The earlier exploratory output is retained in the task history; no incorrect result was accepted.
- Native Optiland test confirmed absolute prism surface positions/orientations and CaF2 interface material sequencing. Independent Snell comparisons are at ~1e-13 mm position and ~1e-15 direction residual.
- Completed no-prism, constant-index, and dispersive-CaF2 runs: 1,134 order/sample bundles per condition, 25 pupil points each, 85,050 native rays total. All 87 adjacent pairs have five common-q samples (435 per condition).
- The first full run exposed a post-processing frame error in reported grating local coordinates. The design-coordinate hit vector was multiplied by `R` alone instead of `H @ R`. Preserved the pre-fix script and hashes in `coordinate_frame_fix_audit.json` and `build_prism_model_pre_grating_local_fix.py`, corrected the transform, and regenerated the final raw traces, summaries, footprints, convergence results, figures and manifest. Final grating minimum full-pupil margin is 7.005543 mm, consistent with the independent Step 1 frame check.
- Final checks all pass: material model, grating vector law, independent vector Snell, matched-q controls, exact full-circle aperture bounds, affine map and 25-to-73 pupil refinement. CaF2's minimum/maximum cross-angle difference is 0.0215409°/0.0970118°. The full 2D beam areas still overlap on the chosen 100 mm free-space plane in 435/435 samples.
- Embedded Plotly HTML passes static checks (local JavaScript, 3D scene present, no external script URLs); static PNG was generated. The browser surface refused direct `file:` navigation, so browser runtime interaction was not claimed or bypassed.
- Validation level: L2 ideal geometric trace, not full-instrument L3. Source files are ready for independent review.

## Independent review v2 passed

- Read and verified source-thread review record `wiki/01_Projects/Optiland_Paper_Prism_20261106/INDEPENDENT_NATIVE_REVIEW_v2.md`. Its reproducible read-only Python check independently read all 85,050 final ray rows and 1,305 pair rows, checked the corrected grating local coordinate transform, native face geometry/Snell path, exact pupil ellipse bounds and manifest.
- Independent maxima: face output direction residual 1.3552e-15; grating local vs design coordinate residual 1.7764e-15 mm; full-disk affine-fit residual 1.04e-13 mm. CaF2 angular gap minimum 0.0215409195 deg and all 435 paired full 2D beam ellipses overlap at the free-space plane.
- Final work-directory manifest still verifies 8 inputs and 17 outputs; no model code or numeric results changed after that review. This wiki-only status update does not alter the model manifest.
