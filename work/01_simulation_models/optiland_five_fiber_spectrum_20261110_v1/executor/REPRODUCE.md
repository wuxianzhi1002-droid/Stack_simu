# Reproduction: TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04

## Scope and frozen inputs

Run from the repository root with the existing local Anaconda Python. This reproduces the 200-600 nm, five-fiber geometrical CCD rendering and the current blind extraction. It does not claim diffraction-limited resolution or experimental validity.

- Frozen baseline: `work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_baseline_v1.json` (SHA256 `d71fee54e2aa359fdb78395d789a83b3fb2369c72f5932bb105f7b428682fb1e`).
- Input lock: `dispatch/frozen_inputs_v1.json`; it locks the actual camera/CCD/prism geometry, builders, prompt, and reference inputs.
- Task prompt: `wiki/01_Projects/Optiland_Five_Fiber_Spectrum_Review_20261110/prompts/STAGE4_FIVE_FIBER_SPECTRUM.md` (SHA256 `12bd89f28421eb3356ec4bbd2daab63bc8bce1e2f0e1129b2f680c681d49d0b5`).
- Kernel source was already complete: 88 orders, 17 anchors/order, 11,489,280 ray histories. Re-running `run_native_kernel_v2.py` without `--overwrite` reuses valid per-order checkpoints.

## Environment

- Python 3.12.4 (Anaconda, Windows x64)
- NumPy 1.26.4, SciPy 1.13.1, Matplotlib 3.8.4
- Local single-process CPU execution; no remote host/GPU, no new package installation.
- Geometry kernels: 5 fibers x 32 equal-area core samples x 48 equal-area pupil samples per anchor. The ray weight already includes `1/1536`; render power is `S0 * entrance_acceptance * delta_lambda * ray_weight`. Entrance acceptance is applied once.

## Commands actually used

From repository root; use the exact configured interpreter if shell resolution differs: `D:/Users/wuxianzhi/anaconda3/python.exe`.

```powershell
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/run_native_kernel_v2.py
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/validate_fsr0371_v1.py
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/refinement_check_v2.py
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/render_science_ccd_v2.py --step 0.005 --tag coarse005_v2
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/render_science_ccd_v2.py --step 0.0025 --tag science0025_v2
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/render_science_ccd_v2.py --step 0.005 --tag independent_flat005_v2 --source-psd 1e-12
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/build_dense_track_calibration_v1.py
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/build_amplitude_mixture_v1.py --input work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_coarse005_v2_five_fiber_contributions.npz --output work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_amplitude_tagged_mixture_coarse005_v1.npz --tag amplitude_tagged005
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/build_amplitude_mixture_v1.py --input work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_science0025_v2_five_fiber_contributions.npz --output work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_amplitude_tagged_mixture_0025_v1.npz --tag amplitude_tagged0025
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/extract_simultaneous_ccd_v6.py --science work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_science0025_v2_simultaneous_frame.npz --flat work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_independent_flat005_v2_five_fiber_contributions.npz --tag science0025_v6
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/extract_simultaneous_ccd_v6.py --science work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_coarse005_v2_simultaneous_frame.npz --flat work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_independent_flat005_v2_five_fiber_contributions.npz --tag coarse005_v6
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/extract_simultaneous_ccd_v6.py --science work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_amplitude_tagged_mixture_coarse005_v1.npz --flat work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_independent_flat005_v2_five_fiber_contributions.npz --tag amplitude_tagged005_v6
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/extract_simultaneous_ccd_v6.py --science work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_amplitude_tagged_mixture_0025_v1.npz --flat work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw/ccd_independent_flat005_v2_five_fiber_contributions.npz --tag amplitude_tagged0025_v6
python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/evaluate_extractions_posthoc_v2.py
```

## Outputs and evidence

- Forward frames: `executor/raw/ccd_{coarse005_v2,science0025_v2,independent_flat005_v2}_...npz`.
- CCD figures: `executor/figures/ccd_*_five_fiber_log.png` and `ccd_*_individual_fibers_log.png`.
- Blind extraction outputs: `executor/calibration/extracted_fiber{1..5}_{science0025_v6,coarse005_v6,amplitude_tagged005_v6,amplitude_tagged0025_v6}.csv`, with 40,000 0.01 nm bins and validity/stability flags.
- Flat-derived response matrices: `executor/calibration/response_matrix_*_v1.npz`.
- Post-hoc truth and sampling comparison (truth is not read by the blind extractor): `executor/checkpoints/posthoc_extraction_evaluation_v2.json` and figures under `executor/figures/`.
- Captured renderer progress and review pointers: `executor/logs/pipeline_execution_v1.jsonl`.
- Full artifact hashes: `executor/checkpoints/final_manifest_v1.json`.

## Actual validation state

- L1: scripts compile and execute; coarse, fine, and independent flat frames plus five spectra and diagnostics are saved.
- Forward energy: independent audit gives coarse geometric total `8.60535030876e-13 W` and fine `8.60535496239e-13 W`; coarse/fine detector relative L1 difference is `1.62097%` geometrical and `1.51426%` expected electrons. The coarse scalar audit closes to `8.5e-7` relative or better.
- Renderer interpolation: independent 0.371 FSR holdout for the actual linear interpolator gives max coordinate error `0.0138301 pixel`, P95 worst-order `0.0137141 pixel`, and zero alive-state disagreements. This is a geometric interpolation screen, not full spectral convergence.
- Extraction: `EXTRACTION_ACCURACY_FAIL`. The main matrix condition gate is `1e6`; `1e3` is separately reported as a stability diagnostic. Fine-grid all-solved RMS relative spectral errors are approximately 274%-459% across fibers, with negative bins and severe local amplification; the 95th-percentile absolute error is about 18.9%-29.3%. Coarse/fine extracted results disagree strongly. Do not treat full-band recovery as passed.
- L2/L3 boundary: no wave PSF, Huygens, physical order efficiencies, random detector noise, or measured calibration are included. No resolution qualification is made.


## Final audit supplements

- `build_amplitude_mixture_v1.py` is the saved script that creates the tagged CCD frames by linearly mixing already rendered per-fiber forward maps; it performs no ray tracing.
- `checkpoints/power_metadata_layout_audit_v1.json` documents the correct single normalization, source and accepted-power scales, alive-branch interpolation rule, detector layout, and an NPZ metadata defect found in the independent flat. The raw flat NPZ is preserved unchanged: its `source_psd_W_per_nm` field says baseline S0, while its contemporaneous render checkpoint and actual `--source-psd 1e-12` invocation establish the flat run scale. Trust the checkpoint for that run.
- `figures/ccd_science0025_v2_track_crop.png` is a crop of the actual saved fine science CCD frame around the calibrated track bounds; world orientation/axes and detector dimensions are in the frozen baseline.
- Final artifact hashes: `checkpoints/final_manifest_v2.json` (manifest omits its own hash).


## Archive-only correction (2026-11-10)

- `power_metadata_layout_audit_v1.json` is retained and marked deprecated: its former `sampled_track_bounds_uv_mm` values were not CCD centroid coordinates and conflict with the detector half-width. Use `power_metadata_layout_audit_v2.json`, derived from all `centroid_uv_mm` values in `calibration/dense_track_calibration_v1.npz` (440 curves x 17 nodes); these are centroid extrema, not full-beam edges.
- `figures/ccd_science0025_v2_track_crop_v2.png` is post-processing only: it crops the unchanged fine science frame to the raw nonzero-pixel bounding box plus 24 pixels per side. No CCD pixels were modified, and no rendering, flat, extraction, or optical computation was run for this correction.
- The independent-flat NPZ `source_psd_W_per_nm` metadata defect remains documented in audit v2; its original NPZ is preserved, and the run checkpoint remains the authority for the actual 1e-12 W/nm/fiber setting.


## Interactive CCD viewer
- Run `python work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/make_interactive_ccd_html_v1.py` from the repository root. It embeds saved CCD pixels and provides offline zoom/pan, total/fiber selection, and pixel-power hover; no optical rerender is performed.
