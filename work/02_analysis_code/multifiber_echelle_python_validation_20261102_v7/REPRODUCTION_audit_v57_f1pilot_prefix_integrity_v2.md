# Reproduction: v57 fiber1 1 nm pilot prefix integrity audit v2

- Script: `audit_v57_f1pilot_prefix_integrity_v2.py`
- Environment: project Python 3 / standard library only.
- Inputs: frozen v4 `task_manifest.json`; live pilot `checkpoint.json` and append-only `order_samples.jsonl`; v60 `source_node_table.json`.
- Example command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v2.py --max-tasks 750 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_000750_v2.json`
- Checks: each audited row is manifest-bound and role-matched; 37 ordered source nodes and 16 directions; stored accepted-ray masks; finite detector coordinates and array-edge margins; source area weights; immutable prefix hash during the audit.
- Output: timestamped JSON specified on command line.
- Validation: v1 raised `NameError` because its summary section was outside `main()`; v1 is preserved. v2 corrects indentation, then must be executed and its persisted summary and hash reviewed.
- Scope: finite fiber1 1 nm sampled geometry only; not continuous-band coverage, physical obstruction/order efficiency, or diffraction/LSF/FWHM qualification.
