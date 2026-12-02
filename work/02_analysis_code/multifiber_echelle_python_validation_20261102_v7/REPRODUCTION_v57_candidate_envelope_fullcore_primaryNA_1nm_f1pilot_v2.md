# Reproduction — v57 fiber1 1 nm risk-envelope pilot v2

Version v2 fixes the frozen-prefix provenance keys needed by the inherited v4 task-manifest builder. Version v1 is preserved but must not be run.

This independent pilot performs the next discrete geometry-refinement level for fiber 1 only, across 200–600 nm at 1 nm spacing. It consumes an immutable stable-prefix snapshot that must contain every fiber1 2 nm key (201 wavelengths × m37–m111) and uses the frozen fullband order schedule, allorder noncandidate hits, exception orders, and adjacent-order sensitivity. It does not replace the final five-fiber v4 run after the complete/hash-bound parent scan.

## Commands

First create a stable source snapshot with `audit_v57_allorder_stable_prefix_v1.py`. Once the snapshot includes all 15,075 fiber1 parent keys, run: 

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v2.py --snapshot-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_<timestamp>/attempt_<nn> --prepare-only
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v2.py --snapshot-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_<timestamp>/attempt_<nn> --run
```

The output is isolated in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v2/`. The runner verifies snapshot hashes and exact fiber1 2 nm key completeness, then records all source/model/script hashes. It preserves separate roles for assigned orders, parent-grid noncandidate hits, exception retraces, and adjacent-order sensitivity.

## Environment and limits

Python 3.11 with NumPy, CPU only; 37 V60 core nodes ×16 primary-NA direction cells; no random seed. This pilot covers only fiber1 and finite 1 nm/NA samples. It cannot bound the continuous wavelength/NA domain, physical-solid obstruction, order efficiency, diffraction/LSF, or five-fiber acceptance.
