# Review metadata correction (2026-11-09)

The original scientific NPZs and original `run_manifest.json` remain unchanged. V2 source-index sidecars are preserved as an audit history; v3 is effective for all 90 corrected parent files. V3 is bound to parent NPZ hashes, the old run manifest, and the frozen order-interval table.

Central wavelengths are reconstructed as float64 nine-point linspaces from the original FSR intervals; the original float32 labels differ by at most 3.0233e-5 nm. Direct critical-ray files retain their original float64 scalar wavelengths. V3 identifies the isolated core as `fiber_id_local=1` and `array_fiber_id=3` (center, du=0). The row-major field/pupil mapping was checked against each parent's `source_lmn`; maximum absolute component residual is 2.84e-8. No optical surfaces were traced.

Geometry claims remain distinct: same-pixel overlap is present at 4x24/8x64/10x96 (113/123/128 pixels); widths change by less than 0.75% between the last combined levels; signed SAT gap changes by 0.1263688 pixel and therefore fails the unchanged 0.1-pixel diagnostic. Overlap is robustly confirmed, but full signed-gap convergence is not established. The previous `geometry_is_converged=false` status is retained.

Implementation, reproduction, and hashes are in the task directory's `create_source_index_v3.py`, `REPRODUCE_REVIEW_FIX.md`, and `source_index_v3_manifest.json`. No next stage was started.
