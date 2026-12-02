# Detector margin unit audit v1

## Purpose
Independently derive active-array edge margin from saved detector-local coordinates in active v1/v2 and completed v3 pilot outputs. The original JSONL/checkpoints are preserved; this audit reads a fixed byte-prefix snapshot of each input and emits compact corrected per-group summaries.

## Correct formula and evidence
Detector local coordinates and detector half-width are both mm. Pixel pitch is 9 µm = 0.009 mm. Therefore `margin_mm = 36.864 - max(abs(x_mm), abs(y_mm))` and `margin_px = margin_mm / 0.009`. Previous runner field `edge_margin_px = margin_mm * 1000 / 0.009` was 1000x too large. The sign and accepted/outside state are unchanged.

Observed exact scale factor in snapshot outputs: v1: 150,816 comparisons, no scale exceptions; v2: 128,640 comparisons, no scale exceptions. State-vs-coordinate mismatch count was zero. The correct `lam_nm/1000` conversions are nm→µm because `trace_path` accepts `lam_um`; detector geometry is reported in mm; 9 µm pixel conversions elsewhere use µm coordinates consistently. The `body_collision(...,1000.0)` call is inactive for this task because `BODIES={}`. In the examined v1/v2/v3 geometry path, no other erroneous x1000 coordinate conversion was found.

## Reproduction
From repository root: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_margin_units_v1.py`
No dependencies installed. Existing Python/NumPy project trace modules only. Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_margin_units_audit_v1/summary.json` plus corrected compact group JSONL summaries. Because the v1/v2 writers remain active, the script records byte length and SHA-256 of the exact prefix it audited; a later checkpoint requires rerunning the audit to cover appended groups.

## Snapshot result
- v1: 607 groups; candidate-order finite-grid union min 1.0; corrected min best-order detector margin 69.15885 px; zero state/coordinate mismatches.
- v2: 178 groups; candidate-order finite-grid union min 1.0; corrected min best-order detector margin 124.27683 px; zero state/coordinate mismatches.
- v3 pilot: f1/200.0 nm/full37; candidate schedule order111; all v1/v2/nested/holdout/boundary finite samples accepted; rho=1 min margin changed 62.47658→61.91126 px from v2 parent to v3 child; holdout min 66.31811 px. This one wavelength is a local screen, not continuous-NA or fullband evidence.
- Summary SHA-256: 3EF407D3D815774EC433D11050EE7147D923D1FC907850D735D77BFBCBEA2037. Audit script SHA-256: A34D34BBABE923CB3141790955ADC70F9B42A011A28252421F61D5A6B7A99873.
