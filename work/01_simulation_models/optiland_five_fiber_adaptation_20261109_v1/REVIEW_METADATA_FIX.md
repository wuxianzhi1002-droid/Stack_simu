# Review metadata repair supplement

## Scope

Metadata/archive correction only. No optical trace was run, no parent scientific NPZ was overwritten, and no acceptance threshold was changed. The original `run_manifest.json` remains unchanged.

## Effective source-index version

`source_index_v2/` is preserved as audit history. `source_index_v3/` is the effective version and contains 90 sidecars: 88 central order files and two direct critical-pair files. Every sidecar is bound to the SHA256 of its parent NPZ. The v3 manifest binds those parents to the preserved original run manifest and records the v2 manifest hash.

Ray ordering is wavelength-major, core-field-major, then pupil-minor:

`ray_id = wavelength_index * (core_count * pupil_count) + core_index * pupil_count + pupil_index`.

V3 stores `wavelengths_nm` as float64. For central files, these values are reconstructed from the frozen order FSR interval using the same nine-point float64 `linspace` as the executed `run_stage1.py`; the original float32 NPZ labels differ by at most 3.0233e-5 nm. The two direct files use their original float64 wavelength scalars. V3 stores the original float32 central labels separately for audit.

`core_xy_unique_duv_mm[core_index]` is the raw source coordinate before the original -15 degree coordinate transform. `pupil_xy_unique_mm[pupil_index]` is the pupil coordinate. `source_lmn` was verified row-by-row against the source direction-cosine initializer; maximum absolute component residual over 90 parents is 2.84e-8. No optical surfaces were traced for this check.

`fiber_id_local=1` identifies the isolated single-core trace. `array_fiber_id=3` maps that trace to the center fiber at du=0 in the five-fiber layout. This is distinct from five-preview Fiber 1 at du=-800 um. The original `core_xy_mm` fields remain untouched and are deprecated as row-aligned coordinates because their legacy row order does not match the source-ray order. The original `pupil_xy_mm` row values are consistent within float32 storage precision.

## Geometry convergence clarification

Keep three statements separate:

1. **Overlap is robustly present.** Direct shared CCD-pixel counts at the critical order-45/46 pair are 113 at 4x24, 123 at 8x64 combined, and 128 at 10x96 combined. This supports the negative geometric feasibility result.
2. **Support widths are stable.** From 8x64 combined to 10x96 combined, each reported width changes by less than 0.75%, below the 2% diagnostic.
3. **Signed SAT gap is not converged.** It changes from -0.11939603543279453 mm to -0.12110201431359968 mm. The absolute change is 0.00170597888080515 mm, or 0.1263688 pixel at 13.5 um pitch. This exceeds the unchanged 0.1-pixel threshold (0.00135 mm). Because the supports overlap, a zero pixel-support separation records collision; it does not establish convergence of the signed SAT gap. The original `additional_local_refinement.json` value `geometry_is_converged=false` remains unchanged.

Conclusion: overlap presence is robust and width variation meets its diagnostic; full signed-gap convergence is not established. Do not claim complete geometric convergence.

## Reproduction

On a clean copy of the preserved stage-1 archive, run v2 then v3 using `REPRODUCE_REVIEW_FIX.md`. Both scripts only construct/index source coordinates and compare direction cosines; neither traces optical surfaces.
