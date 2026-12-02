# Reproduction — v57 fiber1 1 nm risk-envelope pilot v4

V4 fixes two provenance/task-generation defects found before any pilot ray tracing: risk and exception roles are assigned independently from their true parent evidence, and the frozen assigned orders are recomputed at every wavelength before adding adjacent orders. Versions v2/v3 and their manifests are preserved but must not be run.

## Commands

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py --snapshot-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_<timestamp>/attempt_<nn> --prepare-only
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py --snapshot-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_<timestamp>/attempt_<nn> --run
```

The runner requires all 15,075 fiber1 parent keys and writes only to the v4 result directory. It performs fiber1 37-core ×16-direction screening at 1 nm and includes assigned schedule orders, true noncandidate hits, true exception orders, and their adjacent orders. It is an intermediate discrete geometry stage, not five-fiber or continuous-domain acceptance.
