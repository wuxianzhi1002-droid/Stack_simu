# Reproduction — v57 fiber1 1 nm pilot prefix audit v1

While the pilot is running, use the checkpointed durable row count to audit a prefix without modifying solver outputs:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v1.py --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_000675.json
```

Optional `--max-tasks N` limits the audit to the first N rows already checkpointed. The auditor validates task-manifest membership and role labels, 37 nodes ×16 rays, V60 source weights, accepted-direction masks versus `in_array` statuses, detector margin mm/px conversions, and a reread hash of the fixed byte prefix. It records whether the checkpoint itself changed during the read. A failure leaves all raw solver outputs intact.

Python 3.11 standard library only; no ray tracing. PASS applies only to the audited prefix and does not establish geometry completeness or resolution acceptance.
