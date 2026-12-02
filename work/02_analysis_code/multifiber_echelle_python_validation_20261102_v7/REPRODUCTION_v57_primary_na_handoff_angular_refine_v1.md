# v57 primary-NA handoff and boundary refinement v1

## Scope
Independent clear-aperture geometry refinement at taskbook primary NA=0.00625. Samples wavelengths at both sides of every saved 0.25 nm handoff bracket, six band-edge points per fiber, and all 50 saved minimum-centerline-margin points. Handoff-side source sampling uses node IDs 1, 19, 21, 22, 37; band edges and margin points use all 37 equal-area core nodes. Candidate schedule orders and adjacent m±1 orders are directly traced. Each source/order uses 64 interior direction-cosine samples (4 equal-area radial annuli ×16 azimuths) plus a separately reported 32-point rho=1 angular boundary ring. The boundary ring is not mixed into the area-weighted interior rate.

## Reproduction
- Run from repository root: `python.exe -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_angular_refine_v1.py`
- Existing environment only: NumPy and project ray model `wavefront_huygens_pilot.py`; no packages installed.
- Inputs and SHA-256 are recorded in output checkpoint metadata: `v57_fullband_lsf_candidate_schedule_20261103.json`, v60 `source_node_table.json`, `wavefront_huygens_pilot.py`, and this runner.
- Output directory: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_angular_refine_v1/`; append-only `groups.jsonl`, `checkpoint.json`, `summary.json`, stdout/stderr.
- The run is resumable by completed `(fiber,wavelength,source-mode)` keys. Do not launch a duplicate against the same output path.

## Status at 2026-11-03 checkpoint
Runner SHA-256 `A954A904DFBB3381F256E5BFDA55829D6C068537344816F6852F8C14DBADC16A`; PID 26332 BelowNormal; 30/1492 task groups logged at the last reported checkpoint. The first 30 groups had full candidate-order union on the sampled 64 interior and 32 boundary directions. This is an interim sample only.

## Limits and next levels
The finite direction grid is not a continuous-NA proof. Interior azimuth spacing is 22.5 degrees; rho=1 boundary azimuth spacing is 11.25 degrees. Saved wavelength handoff brackets are 0.25 nm wide; the runner tests both sides, not an inferred interval bound. After completion, add bracket midpoints and locally bisect any order-status or minimum-margin transitions; refine rho/phi around the worst candidate. `BODIES={}`: clear apertures only; no mechanical body, diffraction efficiency, grating efficiency, or final P4 A/B extraction is included. The output can identify risk or finite-sample gaps, not certify full-band reception.


## Margin-unit erratum (2026-11-03)

The initial runner's `edge_margin_px` was computed as `(margin_mm*1000)/0.009mm`, mixing µm and mm and inflating the value by 1000. Do not use raw `edge_margin_px` or `minimum_margin_px` fields from this runner. The saved `detector_xy_mm` and `state` fields are retained and state classification is correct. Recompute with `margin_mm=36.864-max(abs(x_mm),abs(y_mm))` and `margin_px=margin_mm/0.009mm`. Independent audit: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_margin_units_audit_v1/summary.json`; audit snapshot includes per-input byte count/SHA. No active runner or JSONL was edited.
