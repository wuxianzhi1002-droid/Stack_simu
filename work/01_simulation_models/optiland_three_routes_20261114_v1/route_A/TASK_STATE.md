# TASK_STATE - Route A

Task ID: TASK_OPTILAND_THREE_ROUTES_20261114_01_A  
Updated: 2026-11-16 Asia/Shanghai  
Status: EXECUTOR HANDOFF COMPLETE; awaiting parent/coordinator independent review. No active Route A computation.

## Scope and write boundary

Only `work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/` and matching `wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/` were written. Shared dispatch, mother executor, review, public reference notes and sibling routes remained read-only. No remote execution, dependency installation or new formal trace.

## Completed deliverables

- Reused and SHA-verified d25 q=0,+1,+2 and d50 q=+1 formal scans: 1,496 conditions per branch, 5,984 raw/checkpoint pairs and 45,957,120 ray-condition histories.
- Created native geometry power ledger, sampled same-order point spacing, order-alias checks, sparse CCD figure and interactive 3D native ray paths.
- Wrote A1-A7 assessment and reproduction instructions in the matching Route A wiki and executor.
- Added versioned `executor/supplement_v1/`: existing-raw angular dispersion comparison, geometric 90% line-width/R proxy, full-band sorter feasibility/efficiency boundary, CCD area/package risk, code, reproduction instructions and independent manifest. The 1,496 q=+1 raw hashes were rechecked; no Optiland trace was rerun.

## Main findings

- d25 q=+1 A1 fails: order44/F2 591.181300 nm and order45/F1 575.313344 nm have a positive-weight same-pixel witness (pixel [4911,2519], 1.905 um point separation); cross-q aliases also exist.
- d50 q=+1 is sensitivity only and also has an adjacent-order same-pixel witness (8.532 um). The earlier CLI combination `--pilot --full-density 50` unintentionally invoked that formal branch; d50 q0/q2 are not full-scanned.
- d25 q=+1 same-order sampled inter-fiber point distance minimum is 2.779 mm, but continuous envelope clearance remains unverified.
- Discrete q+1 samples show five-fiber CCD receipt, but continuous all-order coverage is not proved; d25 incoming sample rays admit q integers -6 through +394, only q0,+1,+2 were formally traced.
- Supplement v1 gives geometric equivalent 90% width median 0.32894 nm and worst 0.68824 nm, with geometric R90 proxy median 927.7/minimum 846.6. These are conditional-on-CCD geometric proxies, not FWHM or instrument resolution; A4 remains FAIL/unverified.
- The 10368-square 13.5 um candidate active CCD is 139.968 mm square, 19591.041 mm2, 16.737x baseline active area. Only 5.016 mm/side remains if centered in a 150 mm physical package; actual package/blank size is unknown.
- A1 fails; A2/A3/A4/A5/A6/A7 are not fully qualified. No route PASS is claimed.

## Key paths

- Main report: `wiki/01_Projects/Optiland_Three_Routes_Review_20261114/route_A/route_A_candidate_review_v1.md`
- Supplement: `executor/supplement_v1/route_A_supplement_v1.md`
- Supplement numeric output/CSV/manifest: `executor/supplement_v1/results/` (manifest: `results/route_A_supplement_manifest_v1.json`)
- Main reproduction/state: `executor/REPRODUCE.md`, `executor/TASK_STATE.md`
- Main manifest: `executor/results/routeA_manifest_v1.json` (preserved unchanged)

## Validation

L1: analysis/figure outputs generated and hashed; formal raw/checkpoint audit passes. Bounded L2: selected alias witnesses, sampled same-order distance, d75/d100 pilots and supplement calculations from existing q+1 population. L3 is not established. Task is complete for executor handoff and awaits parent review; no new simulation is authorized or scheduled by this state update.
