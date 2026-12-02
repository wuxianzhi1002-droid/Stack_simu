# TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01

## Status

Stage 1 is complete. Waiting for the source thread to review the actual files. Stop here; do not start center-pitch optimization, extraction, PSF, resolution, COMSOL, or remote runs.

## Scope and result

Checked the complete central 200 um core over orders 44-131 at nine wavelength nodes/order, then created the required p=400 um five-fiber sparse geometric preview. Central 45/46 orders occupy the same CCD pixels at the critical wavelength pair. As required, no pitch scan was run because changing other fiber centers cannot fix the central single-fiber overlap. Classification: current structure has no feasible candidate within the tested scope.

The five-fiber preview also shows sampled fiber/order pixel-support overlap. Results are discrete geometric samples; they do not certify continuous-band coverage, PSF, resolution or measured crosstalk.

## Completed

- 7,299,072 central single-fiber rays; 36,495,360 p=400 um five-fiber rays.
- Local refinements at core/pupil 4x24, 6x48, 8x64, 10x96; critical 17 wavelength nodes/order; boundary azimuths 96/128.
- Saved raw hit arrays, full direct per-surface rays for the decisive central pair, loss/coverage tables, figures, reproduction steps and hashes.
- Analytic entrance NA budget: NA_accept about 0.04163 and accepted fraction about 3.58% for uniform radiance within NA=0.22; physical fiber/collimator coupling is not traced.

## Key files

Simulation directory: `work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/`

Summary/config: `stage1_final_summary.json`, `active_config.json`, `input_hashes_and_environment.json`, `critical_sampling_convergence.csv`.

Figures: `figures/central_single_fiber_fullband.png`, `figures/central_worst_overlap_zoom.png`, `figures/five_fiber_p400_preview.png`, `figures/five_fiber_worst_overlap_zoom.png`.

The source review prompt directory was not modified.


## Review metadata repair - effective v3

V2 source-index sidecars remain preserved as audit history. V3 is effective and supplies exact float64 central wavelengths from frozen order intervals, direct-file float64 wavelength scalars, and the identity mapping `fiber_id_local=1` to `array_fiber_id=3`. The 90 v3 sidecars bind to their original NPZ hashes. The original NPZs and original manifest are unchanged.

Overlap remains robust; support widths meet the 2% diagnostic; signed SAT gap changes by 0.1263688 pixel, above the unchanged 0.1-pixel threshold. Full signed-gap convergence is not established. See `REVIEW_METADATA_FIX.md` and `source_index_v3_manifest.json`.
