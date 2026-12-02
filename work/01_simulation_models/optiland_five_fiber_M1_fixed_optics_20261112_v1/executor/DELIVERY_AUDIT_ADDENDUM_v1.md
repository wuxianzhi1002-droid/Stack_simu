# Delivery audit addendum v1

A read-only archive audit was run after the native M1 task outputs were already present. It did not re-run or modify any optical calculation or raw ray output. The first audit script (verify_m1_delivery_v1.py) assumed the baseline SHA was in the frozen input list and stopped at `StopIteration`; its script and log are retained. The corrected v2 audit reads `new_baseline.sha256`, verifies all eight frozen input records, all files listed in manifest_M1_v2, the manifest sidecar, and formal/virtual order file sets.

Results: baseline SHA matched; 8/8 frozen inputs matched size and SHA; 358/358 files in manifest_M1_v2 matched; manifest sidecar matched; formal and virtual raw both contain all 88 orders 44–131; an inspected m65 formal raw has shape 17 wavelengths × 7,680 rays × 6 surfaces, with fiber/core/pupil IDs, source rays, per-surface positions/directions/weights, and CCD coordinates/pixels.

New audit artifacts: `verify_m1_delivery_v1.py` (failed initial audit), `logs/delivery_audit_v1.log`, `verify_m1_delivery_v2.py`, `logs/delivery_audit_v2.json`, `logs/delivery_audit_v2.log`. Manifest M1 v3 covers this addendum and these files while preserving v1/v2 manifests.

This is archive integrity evidence (L1), not a new numerical or scientific validation. The finite-sample M1 conclusions and limitations in FINAL_REPORT.md remain unchanged.
