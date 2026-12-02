# Reproduction — v57 fiber1 1 nm risk-envelope pilot v3

V3 corrects the provenance labeling bug in v2: an order gets `allorder_2nm_noncandidate_hit` only when the parent coarse-grid row actually has an accepted direction for a non-scheduled order; exception-only orders get `allorder_exception_retrace`, and orders can have both only when both source conditions hold. V2 task manifest is preserved but must not be run.

## Commands

Use the immutable complete fiber1 2 nm prefix snapshot:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v3.py --snapshot-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_<timestamp>/attempt_<nn> --prepare-only
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v3.py --snapshot-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_<timestamp>/attempt_<nn> --run
```

The output is isolated under the v3 result directory. The runner requires all 15,075 fiber1 parent keys, hashes the frozen inputs, and samples 37 core nodes ×16 primary-NA direction cells at 1 nm. This pilot does not replace the final five-fiber full scan or continuous-domain convergence.
