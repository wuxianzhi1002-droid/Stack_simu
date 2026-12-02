# Reproduction: v57 fiber1 1 nm pilot prefix integrity audit v5

- Script: `audit_v57_f1pilot_prefix_integrity_v5.py`
- Environment: project Python 3 / standard library only.
- Inputs: frozen v4 `task_manifest.json`; live append-only pilot `checkpoint.json` and `order_samples.jsonl`; v60 `source_node_table.json`.
- Example command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v5.py --max-tasks 1200 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_001200_v5.json`
- Checks: frozen manifest membership/roles, node/direction dimensions, accepted masks, valid aperture-clipping state, array margins, finite values, source weights, and byte-stable captured prefix.
- Concurrency: a live writer may append. v5 records checkpoint counts before/after and accepts growth only when both confirm all audited rows complete and the exact captured prefix hash matches the source after audit. If checkpoint remains unchanged exactly at audited count, its whole-prefix hash is also compared.
- History: v1 runtime NameError; v2 missing valid `aperture_clip`; v3 fixed it but demanded checkpoint byte equality; v4 attempted growth support but failed to assign count variables. Earlier versions and failed outputs are preserved.
- Scope: finite fiber1 1 nm sampled geometry only; no continuous-band or five-fiber coverage proof, mechanical clearance, diffraction LSF, or FWHM qualification.
