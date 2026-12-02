# Reproduction: fiber1 0.25 nm adaptive refinement union audit v2

- Script: `audit_v57_f1_refinement_union_v2.py`
- Runtime and inputs: same frozen completed adaptive refinement as v1.
- Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_refinement_union_v2.py`
- Method: computes per-order and union hit fractions normalized by the measured sum of source area weights times 16 directions. v1 divided by 16 alone; because the source weights sum to 1.0000000000000016, v1 showed a harmless 1.6e-15 overshoot. v2 corrects the denominator and writes a separate `coverage_audit_v2.json`, preserving v1.
- Scope: sampled fiber1 geometry only, not continuous-domain, order-efficiency, physical-obscuration, diffraction, extraction or resolution acceptance.
