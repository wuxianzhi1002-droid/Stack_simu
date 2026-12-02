# Reproduction: fiber1 0.25 nm adaptive refinement union audit v1

- Script: `audit_v57_f1_refinement_union_v1.py`
- Runtime: repository Python 3 standard library.
- Inputs: completed adaptive refinement `task_manifest.json`, `checkpoint.json`, `order_samples.jsonl`, and v60 source node table.
- Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_refinement_union_v1.py`
- Checks: checkpoint complete and row hash bound; exact task set; 37 core nodes and 16 direction samples; source area weights; per-order coverage plus union across all saved assigned orders at each refined wavelength.
- Output: `coverage_audit.json` next to the adaptive refinement artifacts.
- Scope: sampled fiber1 geometry only, not continuous-domain, physical-efficiency, diffraction, extraction or resolution acceptance.
