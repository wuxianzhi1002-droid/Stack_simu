# TASK STATE

Task: `TASK_OPTILAND_FIVE_FIBER_M1_FIXED_OPTICS_20261112_01`
Status: `COMPLETED_FOR_PARENT_REVIEW`

## Objective and frozen inputs

Run M=1 Optiland native geometric verification for five complete 200 um circular cores and physical fiber centers, with all subsequent optics fixed. Only new-task `executor/` was written. Frozen baseline SHA-256: `bda2e3350cc04b2c894f291d2e4a93a54baebcd730f6cb46fc937b2aed9ed06e`. All eight bound frozen input hashes passed.

## Completed

1. M=1 formal 88-order ×17-node native sweep, 11,489,280 ray-node histories.
2. Matched virtual no-finite-aperture size diagnostic, same population and count.
3. All-order zero-weight core-edge and pupil-edge marginal guards, plus five selected 96×96 interior and 96×96 joint-edge cases in formal/virtual modes.
4. Exact same-wavelength 32×48 formal/virtual comparison added at m65/400 and m44/599.9. Other requested local conditions reused exactly matched 17-node anchors.
5. Reused same-ID M0.1 88-order raw and compared source/geometry footprints.
6. Per-surface conditional weight and full-NA budget accounting; fixed CCD early-intersection and OAP return-prism checks.
7. Generated final tables, sparse detector figure, model JSON, rebuild config, report, reproduction notes, and manifest.

## Key result

No real optics were enlarged. Combined sampled support (all five fibers; coarse full band + marginal boundaries + selected local joint boundaries) estimates: Echelle 36.514×25.493 mm; prism entrance 30.383×37.838 mm; prism exit 32.329×40.934 mm; OAP fixed-off50 diameter 76.341 mm; fixed CCD 26.418×43.298 mm. Current fixed clear apertures are 50×40, 50×40, 50×40, 68 diameter, and 24.192×48.384 mm. These are finite sampled bounds, not continuous extrema or machining dimensions.

Band-integrated conditional CCD fractions by fiber are 99.5093%, 99.9642%, 99.9909%, 100%, 99.5982%. Early CCD obstruction and OAP return-prism intersection counts are zero. Ideal entrance acceptance estimate is 3.58079%, applied once outside the native conditional weights.

## Evidence and limitations

- Main output: `FINAL_REPORT.md`; code/environment/commands: `REPRODUCE.md`.
- All raw: `raw/`; logs: `logs/`; checkpoints: `checkpoints/`; model example/rebuild config: `models/`; figure: `figures/M1_virtual_size_vs_formal_CCD_v4.png`.
- Checksums: `manifest_M1_v1.json` and `.sha256`.
- L1 execution completed; finite-sample geometric accounting only. No continuous whole-field aperture convergence, PSF/wavefront, scientific CCD reconstruction, blind extraction, or resolution threshold proof. Parent thread to perform final independent review; stop here and do not resize or optimize.

## Output counts

Formal 11,489,280; virtual 11,489,280; all-order marginal guard 1,436,160 plus 253,440 repeated label traces; local 96×96 batches 921,600; exact coarse support 30,720; m44 pilot initial and separately preserved rerun 30,720 total. Total actual ray histories: 25,651,200.


## Final archive verification update

A later read-only audit found 1 stale hash in manifest_M1_v3: the v3 generation log was hashed before the command finished writing it. v3 is retained. `DELIVERY_AUDIT_ADDENDUM_v2.md` records the cause; `verify_manifest_v4.py` builds the final complete manifest after the documentation is settled and self-checks listed file hashes, sidecar, and all 88 formal/virtual order files. The optical raw and results are unchanged.
