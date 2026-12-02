# Reproduction: v1/v3 wavelength-key and common-node audit

Runs a post-processing comparison over any v3 groups currently flushed to JSONL. It joins v1 full37 rows to v3 rows by the exact fiber and wavelength values while explicitly recording that source_mode differs; only node IDs 1,19,21,22,37 are compared. This is not an exact full task-key match and not a full37-vs-full37 acceptance result.

## Inputs
- v1 full37 JSONL: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_angular_refine_v1/groups.jsonl`.
- v3 nested current JSONL: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3/groups.jsonl`.
- Script: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_v1_v3_common_nodes_audit_v1.py`.

## Execute
From repository root: `python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_v1_v3_common_nodes_audit_v1.py`. Python 3.12 standard library only. The script reads saved results; it launches no ray tracing and writes one summary under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_nested_v1_wavelength_mode_match_audit_v1/summary.json`. If rerunning after v3 grows, preserve this prior summary and first copy its content into a new uniquely named result file; do not overwrite historical prefixes.

## Interpretation
Margins are recomputed from detector_xy_mm as `(36.864 - max(abs(x_mm),abs(y_mm))) / 0.009`. Parent v1 acceptance is recomputed for each ray over shared assigned orders; child v3 acceptance and min margins come from its saved area-weighted nested summary. This is a grid-level comparison, not a per-ray child state comparison: the v3 runner does not persist each child ray. No continuous NA/wavelength bound, solid-body obstruction, or order-efficiency claim is supported.
