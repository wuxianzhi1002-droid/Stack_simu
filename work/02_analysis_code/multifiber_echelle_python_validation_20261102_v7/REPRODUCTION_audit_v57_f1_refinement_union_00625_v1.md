# Reproduction: fiber1 0.0625 nm adaptive refinement coverage audit v1

- Script: `audit_v57_f1_refinement_union_00625_v1.py`
- Runtime and checks: same hash-bound checker as the 0.25 nm audit; validates complete task set, checkpoint and JSONL hash, source weights, 37 core nodes x 16 directions, per-order and union coverage.
- Input directory: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_226p4375_229p5625nm_00625_v2/`.
- Output: `coverage_audit.json` in that directory.
- Scope: fiber1 sampled geometry only; not continuous coverage or resolution qualification.
