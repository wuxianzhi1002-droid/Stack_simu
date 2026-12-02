# TASK_STATE - Route A

Task ID: TASK_OPTILAND_THREE_ROUTES_20261114_01_A  
Updated: 2026-11-16 Asia/Shanghai  
Status: executor handoff complete; waiting for parent independent review. No active route_A computation expected.

## Scope and write boundary

Wrote only `work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/` and matching `wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/`. Shared dispatch, mother executor, review and sibling route directories were read-only. No remote execution, installs or design optimization.

## Completed

- Verified 1,496 raw/checkpoint pairs each for d25 q=0,+1,+2 and d50 q=+1; all hash checks passed (5,984 conditions; 45,957,120 ray-condition histories).
- Reused existing full scans; no unchanged formal scan was rerun.
- Postprocessed full-NA-denominator per-fiber stage weights, CCD condition receipt, same-order sample spacing and incident cross-order bounds; outputs under `executor/results/`.
- Added exact selected d25/d50 adjacent-order comparisons and d75/d100 pilots retained as sensitivity probes; pilots do not certify full-band behavior.
- Created sparse full-band CCD geometry PNG and interactive 3D native intersection ray HTML from existing raw files.
- Wrote A1-A7 report and reproduction notes; created SHA manifest.

## Main results

- d25 q=+1 has positive-weight same-pixel overlap: order44 F2, 591.181300 nm vs order45 F1, 575.313344 nm; point separation 1.905 um. Cross branches q0/q1 and q2/q1 have additional same-pixel witnesses. A1 fails for this candidate.
- d50 q=+1 has an adjacent-order same-pixel witness with 8.532 um separation; remains sensitivity only, not a complete d50 design.
- d25 q=+1 minimum sampled same-order inter-fiber positive-ray distance is 2.779 mm, with zero sampled same-pixel condition pairs. This does not bound continuous full envelopes; A2 is unverified.
- Every sampled order/wavelength condition in formal branches has positive receipt from some fiber; each fiber is positive at all sampled conditions. Discrete nodes do not prove continuous A3. d25 incident rays allow q integers -6 through +394; only q=0,+1,+2 formally swept.
- Full-NA entrance acceptance is 53.43-53.76% per fiber. Native geometry-only CCD band-average fractions for d25 q=+1 are F1 39.46%, F2 40.93%, F3 43.49%, F4 46.43%, F5 48.43% of full-NA source. These are not absolute optical efficiencies.
- A4 lacks diffraction/PSF/pixel-area line-spread validation. A5 physical blank/housing sizes are unknown despite nominal clear dimensions <=150 mm. A6 real efficiency inputs missing. A7 supplier/tolerance validation missing.

## Key paths

- Report: `wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/route_A_candidate_review_v1.md`
- Reproduction: `executor/REPRODUCE.md`
- Raw audit: `executor/results/routeA_native_postprocess_v2.json`
- Power and spacing CSV: `executor/results/routeA_band_power_ledger_v2.csv`, `executor/results/routeA_same_order_fiber_spacing_v2.csv`
- Figure code/output: `executor/routeA_create_figures_v1.py`, `executor/figures/`
- Manifest: `executor/results/routeA_manifest_v1.json`

## Validation

L1: postprocessing and figure script executed; 5,984 raw/checkpoint SHA checks pass; new file manifest self-check recorded. Bounded L2: selected alias pair, full sampled same-order distance scan, and pilot density comparisons. L3 is not established. No PASS is claimed for the full route.

## Parent review required

Review branch accounting and evidence, then decide whether a revised candidate should be dispatched. Do not automatically continue optimization or launch further formal scans from this completed route handoff.
