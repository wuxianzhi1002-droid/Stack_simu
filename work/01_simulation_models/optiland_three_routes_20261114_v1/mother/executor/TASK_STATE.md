# TASK STATE — TASK_OPTILAND_THREE_ROUTES_20261114_01

Status: `COMMON_BASELINE_READY_FOR_FORK`

## Objective
Create a fair native Optiland common baseline using the new finite f75/D25/off25 entrance OAP and unchanged downstream system, complete bounded full-band tracing, and hand off immutable evidence to A/B/C routes.

## Completed
- Verified frozen input snapshots/hashes and active geometry; generated isolated runtime in `mother/executor/`.
- Ran 88×17×7,680 formal native ray-node population (11,489,280 histories) and 1,496 raw condition files/checkpoints.
- Ran four pilot conditions, six-condition four-level local sampling, all-order 264-condition zero-weight edge guard v1 (retained, exact-rim numeric issue), inner-edge v2 (retained, source core was inset), and corrected v3 edge guard with exact 0.1 mm core radius and pupil-only ε inset.
- Audited contiguous FSR intervals, full population hashes/IDs/weights/directions/CCD mapping, band-integrated full-source power, no-receipt cells, same-pixel cross-order and cross-fiber aliases, local sampling spread, corrected guard hit radius, and ε sensitivity.
- Saved active/rebuild configuration, native Optiland model JSONs, full-band CCD figure, interactive 3D layout, A1–A7 table, reproduction steps, environment snapshot and final manifest.

## Findings
- 88 intervals contiguous 200–600 nm; 493/7,480 fiber×wavelength conditions have zero fixed-CCD weight.
- Finite detector-pixel overlap witnesses fail A1/A2; zero-receipt conditions fail A3. A4–A7 remain unvalidated/failed as documented.
- L1 passed and finite L2 completed; no L3 claim.

## Key paths
- `mother/executor/COMMON_BASELINE_READY.md`
- `mother/executor/REPRODUCE.md`
- `mother/executor/manifest_common_baseline_v1.json`
- `mother/executor/raw/`, `checkpoints/`, `logs/`, `results/`, `figures/`, `models/`
- Parent-managed read-only audits under `review/`; frozen source under `dispatch/`.

## Stop condition
Stage 0 is complete and ready for independent review/route forks. No A/B/C route work, optical resizing, or structure optimization was started by this mother executor.
