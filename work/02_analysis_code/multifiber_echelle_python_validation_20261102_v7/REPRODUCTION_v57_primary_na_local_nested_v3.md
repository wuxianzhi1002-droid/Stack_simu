# v57 primary NA local nested angular refinement v3 — reproduction

## Purpose and status

This is a new, isolated local geometry sampler for selected critical v1/v2 wavelength groups. It is designed to retain the v1 and v2 parent directions, add radial and azimuthal child points, compare parent and child detector states/margins at identical directions, and reserve an independent directional holdout. It does not replace the running v1/v2 scans.

**Execution status: not run yet.** Only syntax and sampling-grid construction checks have been run. The parent scans were still active at checkpoint creation, so the v3 critical-point selection is provisional until the input snapshots contain the intended endpoints, handoffs and low-margin groups. No PASS/FAIL or continuous-NA claim follows from this script.

## Files and binding

- Runner: `v57_primary_na_local_nested_v3.py`
- Result directory: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3/`
- Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`
- Inputs: frozen candidate schedule `v57_fullband_lsf_candidate_schedule_20261103.json`, v60 `source_node_table.json`, and `wavefront_huygens_pilot.py` trace implementation. The runner records SHA-256 for each at execution.
- It reads the persisted v1 and v2 `groups.jsonl` files and selects rows representing band edges, minimum-margin points, handoffs, finite-grid state-sensitive cases, then the lowest sampled union margins.

## Angular/radial rule

Primary NA is 0.00625. Let `u=rho^2` be area-uniform radius coordinate. Parent sets are explicitly retained: v1 has 4 annular-center radii and 16 azimuths; v2 has 8 annular-center radii and 32 azimuths. The v3 estimator grid is their union in `u` plus the midpoint of every interval between the parent radii and the disk boundaries 0 and 1; azimuths contain the v2 grid and each angular bisector, giving 64 angles. The separate rho=1 boundary set contains v1/v2 boundary azimuths and adds bisectors to 128 angles. Direction-area weights use Voronoi widths in `u` and uniform azimuth; the boundary circle is never mixed into area weights.

The independent holdout uses radial midpoints between v3 radial nodes and azimuths offset halfway between v3 azimuths. It is reported separately from the v3 weighted sample. Parent/child records include state, detector edge margin, delta margin and state-change flag for all common direction coordinates.

## Environment and commands

- Python: the repository's existing Anaconda Python (`D:\Users\wuxianzhi\anaconda3\python.exe`).
- Dependencies: existing NumPy and project module `wavefront_huygens_pilot`; no package installation.
- Working directory: repository root.
- Static syntax check: `python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3.py`
- Run after v1/v2 critical groups have sufficiently populated their checkpoints: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3.py --limit 5`
- It appends JSONL rows and rewrites a small checkpoint after each selected group. Do not launch a second instance against the same output directory.

## Current validation level

- L1: passed for Python syntax; deterministic grid construction passed. v1 directions (64 interior, 32 boundary) and v2 directions (256 interior, 64 boundary) are contained exactly in the v3 child/boundary sets. The v1, v2, v3, and holdout interior area weights each sum to 1.
- L2: not yet run. Parent-child ray comparisons and holdout have not been computed.
- L3: not established. The model remains a finite clear-aperture geometric screen with `BODIES={}`, no physical efficiency/order weighting, diffraction, or continuous-angle bound.


## Margin-unit erratum (2026-11-03)

The initial runner's `edge_margin_px` was computed as `(margin_mm*1000)/0.009mm`, mixing µm and mm and inflating the value by 1000. Do not use raw `edge_margin_px` or `minimum_margin_px` fields from this runner. The saved `detector_xy_mm` and `state` fields are retained and state classification is correct. Recompute with `margin_mm=36.864-max(abs(x_mm),abs(y_mm))` and `margin_px=margin_mm/0.009mm`. Independent audit: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_margin_units_audit_v1/summary.json`; audit snapshot includes per-input byte count/SHA. No active runner or JSONL was edited.
