# Reproduction: v57 fiber1 1 nm pilot prefix integrity audit v4

- Script: `audit_v57_f1pilot_prefix_integrity_v4.py`
- Environment: project Python 3 / standard library only.
- Inputs: frozen v4 `task_manifest.json`; live append-only pilot `checkpoint.json` and `order_samples.jsonl`; v60 `source_node_table.json`.
- Example command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v4.py --max-tasks 1200 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_001200_v4.json`
- Checks: frozen manifest membership/roles, node/direction dimensions, accepted masks, valid aperture-clipping state, array margins, finite values, source weights, and byte-stable captured prefix.
- Concurrency: the writer may append rows and advance the checkpoint during audit. v4 records checkpoint counts before/after and accepts growth only when both counts cover the audited prefix and that exact prefix hash matches the source after the audit. If checkpoint remains unchanged exactly at the audited row count, its whole-prefix checkpoint hash is also compared.
- Validation: v1-v3 preserved as audit evolution; v3 required byte-identical checkpoint and could conservatively fail during expected progress. v4 corrects this for fixed-prefix audits.
- Scope: finite fiber1 1 nm sampled geometry only; not continuous-band or five-fiber coverage proof, mechanical clearance, diffraction LSF, or FWHM qualification.
