# TASK_STATE — TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04

Status: execution stage complete; parent review required. Five-fiber forward CCDs and blind-extraction outputs are saved. The extraction accuracy gate failed; do not report a five-spectrum recovery pass.

## Completed
- Reused the frozen 88-order native kernel (11,489,280 ray histories), .371 FSR holdout, 96x96 representative sampling check, and the existing 9-train/8-holdout calibration.
- Independently audited the renderer's linear interpolation: max error 0.0138301 pixel, worst P95 0.0137141 pixel, zero alive-state disagreement.
- Rendered 0.005 nm coarse five-fiber contributions/total, 0.0025 nm fine contributions/total, and a separate 0.005 nm flat at `1e-12 W/nm/fiber`.
- Fixed the first renderer's duplicate `/1536` normalization error. Final renderer uses the ray weight as stored and requires both interpolation endpoints alive and unobstructed; no power compensation was used.
- Built a separate dense 17-anchor geometric track calibration. Blind extraction reads the simultaneous total frame, this calibration, and independent flat contribution responses; it does not read the science input PSD, science ray tags, or individual science contributions.
- Generated 0.01 nm five-fiber CSVs for coarse, fine, tagged coarse and tagged fine mixtures, plus error/CCD plots and post-hoc evaluation.

## Numerical status
- Accepted input per fiber: `1.72140164805e-13 W`; combined CCD geometrical total: `8.60535496239e-13 W` (fine). Detector expected electrons: `34651.410159`; electronics frame is expected/noiseless, with bias/dark added in ADU conversion and read-noise parameter-only.
- Coarse/fine CCD image L1 differences: 1.62097% geometrical and 1.51426% expected electrons.
- Main matrix gate: condition number `<1e6`; all 40,000 bins solve. Separate stability flag `<1e3` marks 39,649 bins (99.1225%). Fine result has negative solutions in 112–276 bins depending fiber, severe localized amplification, and 274%–459% all-bin RMS relative error; the 95th percentile absolute error ranges about 18.9%–29.3%. Full-band extraction fails.
- Amplitude-tagged coarse mixtures recover the known factors because calibration and mixture share the same .005 nm discretization; this only checks linear consistency. Fine tagged mixtures show 12.6%–29.3% stable-bin RMS errors against amplitude truth. Do not use coarse tag pass to imply spectral recovery.
- No PSF/resolution or measured-efficiency claim. The aborted .0025 nm extra flat produced no output and is not part of the official result.

## Key files
- Frozen baseline: `dispatch/frozen_baseline_v1.json`
- Renderer: `executor/render_science_ccd_v2.py`
- Calibration: `executor/build_dense_track_calibration_v1.py`
- Blind extractor: `executor/extract_simultaneous_ccd_v6.py`
- Post-hoc evaluator: `executor/evaluate_extractions_posthoc_v2.py`
- Reproduction: `executor/REPRODUCE.md`
- Full manifest: `executor/checkpoints/final_manifest_v1.json`
- Evaluation: `executor/checkpoints/posthoc_extraction_evaluation_v2.json`


## Final audit supplement
- Added `checkpoints/power_metadata_layout_audit_v1.json` and the local-coordinate CCD crop. The independent flat NPZ contains stale S0 metadata despite the run checkpoint documenting 1e-12 W/nm/fiber; raw output is preserved and this mismatch is flagged.
- Tagged-frame source is `build_amplitude_mixture_v1.py`. Hashes for executor deliverables and locked task inputs are in `checkpoints/final_manifest_v2.json`.


## Archive-only correction
- Corrected the audit coordinate source using the saved 440 x 17 `centroid_uv_mm` array. Its min/max are recorded in `power_metadata_layout_audit_v2.json` and refer to centroid curves, not beam edges. Audit v1 remains intact in content and is marked deprecated due to the incorrect prior bounds.
- Regenerated only the CCD crop from the unchanged fine frame nonzero-pixel bbox plus 24 px margin. No optical, render, flat, or extraction computation ran; all spectrum CSVs remain unchanged. The independent-flat NPZ source-PSD metadata defect remains explicitly documented.


## Interactive CCD viewer
- Added an offline zoom/pan HTML backed by the saved five-fiber CCD pixel contribution arrays. It switches between their total and individual fibers; scientific outputs are unchanged.
