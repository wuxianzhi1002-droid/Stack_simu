# Reproduction: v57 stable-prefix adaptive full-core geometry refinement v3

## Purpose and limits
This pilot targets the most adverse centerline-margin samples already identified for fibers 1–3, plus the closest nearby order handoff. The immutable all-order snapshot is only a finite geometry screen. The refinement uses full 37-node source cores and nested angular samples; it is still geometric coverage only. It does not establish physical optical reception, diffraction/efficiency, fixed extraction, FWHM, continuous wavelength/NA coverage, or housing/holder obstruction. Fibers 4–5 and the remaining 200–600 nm spectrum remain required.

## Frozen inputs
- Stable prefix: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T150402/attempt_02/` (JSONL, checkpoint, snapshot manifest, coverage audit). The audit reports 36,380 unique rows versus checkpoint 36,375, i.e. five stable appended rows; its row hash does not equal the checkpoint prefix hash. The selector uses only complete fiber–wavelength pairs and this exact immutable JSONL hash.
- Frozen wavelength/order schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json`. Centerline margin is recomputed from stored detector XY as `(36.864 - max(abs(x_mm),abs(y_mm))) / 0.009`; the legacy all-order `min_edge_margin_px` field is not used.
- Signal extraction definition: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/physics_and_signal_definition.md` (fixed per-fiber/order rectangular extraction, W derived from calibration-set 90% encircled-energy width; independent handoff-side calibration and midpoint/unused-boundary holdouts). This geometric pilot does not compute W or an LSF.
- Source table: V60 37 equal-area nodes; v57 model and V53 surface table. SHA values are recorded in `selection_manifest.json`.

## Sampling
For each fiber, the selector takes the three smallest schedule centerline margins whose wavelengths lie within the completed stable-prefix range. Its first shard concentrates on each fiber’s worst point and nearest transition. It samples critical wavelength ±0.125/0.0625 nm and subdivides the selected 0.25 nm handoff into 0.0625 nm steps, with the transition order(s) and adjacent orders. Each group traces all 37 source nodes with: (a) 23-radius × 64-azimuth nested interior grid that contains prior v1/v2 handoff points, (b) 128 exact-rho=1 boundary directions, and (c) independent 128 interior + 64 boundary holdout directions. It separately reports legacy 16-ray coarse directions. Array edge margin is recomputed from detector XY in mm; clear aperture losses, exceptions and nonpropagating orders remain separate states.

## Environment and commands
Existing project Python with NumPy and the local `wavefront_huygens_pilot.py`; no dependencies installed. Run from repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_v3.py --prepare-only
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_v3.py --run --max-groups 36
```

The first command builds/validates the independent selection manifest without ray tracing. The second processes the first round-robin shard in an independent output directory with per-group JSONL/checkpoint persistence; rerun it to continue missing selected keys. The actual run priority is set BelowNormal by the external process launcher. Do not read or modify the source all-order runner’s live outputs; use the copied stable snapshot.

## Validation state
`py_compile` and `--prepare-only` passed. Exact nested-parent mapping assertions passed (64 v1 interior, 256 v2 interior, 32/64 boundary directions). The selection manifest contains 78 groups (f1 21, f2 21, f3 36); first shard selects 12 per fiber. The numerical shard is a separate finite-grid refinement only and cannot substitute for five-fiber full-band or optical/FWHM validation.
