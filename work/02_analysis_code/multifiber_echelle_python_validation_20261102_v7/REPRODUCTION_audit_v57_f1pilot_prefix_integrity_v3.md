# Reproduction: v57 fiber1 1 nm pilot prefix integrity audit v3

- Script: `audit_v57_f1pilot_prefix_integrity_v3.py`
- Environment: project Python 3 / standard library only.
- Inputs: frozen v4 `task_manifest.json`; live pilot `checkpoint.json` and append-only `order_samples.jsonl`; v60 `source_node_table.json`.
- Example command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v3.py --max-tasks 750 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_000750_v3.json`
- Checks: task membership/roles, 37 nodes x 16 directions, accepted masks, source area weights, detector margins, finite values, stable JSONL prefix. `aperture_clip` is a valid modeled loss state and must carry a loss surface and finite negative clear-aperture margin; clipped rays are excluded from the detector accepted mask.
- Validation: v1 failed at runtime because its summary section was outside `main()`; v2 corrected indentation but surfaced the valid `aperture_clip` state as unexpected. Both prior versions and outputs are preserved. v3 adds this documented state and its margin invariant.
- Scope: finite fiber1 1 nm sampled geometry only; no continuous-band bound, complete five-fiber result, optical diffraction/LSF or FWHM qualification.
