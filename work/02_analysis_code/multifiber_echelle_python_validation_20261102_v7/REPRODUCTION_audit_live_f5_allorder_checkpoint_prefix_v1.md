# Live fiber-5 all-order checkpoint prefix audit

Run from repository root against the active all-order run:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py --run-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1 --source-node-table work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result.json
```

The script reads exactly the row count in the checkpoint bytes captured at start, hashes that exact JSONL prefix, verifies it against the captured checkpoint, confirms the 37-node source-table hash, and records whether the live checkpoint advanced during the audit. Since the source JSONL is append-only, a later checkpoint does not invalidate an earlier bound prefix if its exact prefix hash still matches. Output reports finite sampled geometry only.


## Captured run: result_incremental_05 (2026-11-03)

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py --run-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1 --source-node-table work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_05.json
```

The exact captured prefix contained 63,550 rows and SHA256 `E807082465ECB1DFC296CBEC5C6D0E0FD21A45B2EFEDDCF82CF81F3B19AEF978`; the scan checkpoint advanced while the audit ran. Result SHA256: `D129A33DB034246169ECF628ED2629589AFC00FC8CAF155607B95E411903EE2`.


## Captured run: result_incremental_06 (2026-11-03)

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py --run-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1 --source-node-table work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_06.json
```

Captured prefix: 64,275 rows, SHA256 `89A1D786E56065FA8CC2AFD1E315BF25EC07BD28443EEFA17A28A0EF982C8350`; result SHA256 `44541FF2C598F64E958D13958342BDF2C193D6D07A050E11B3CC04DA48EEA0BB`.


## Captured run: result_incremental_07 (2026-11-03)

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py --run-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1 --source-node-table work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_07.json
```

Captured prefix: 64,550 rows, SHA256 `9A323C8F871F2BD1DCDFE8C06FB612B58FD37A16DA66DB46AB8A0F4B9A269A06`; result SHA256 `556353BF0ABE75B7802DE6317AE3F6B04692B58837B90158B529679B394D6B28`.


## Captured run: result_incremental_08 (2026-11-03)

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py --run-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1 --source-node-table work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_08.json
```

Captured prefix: 64,900 rows, SHA256 `77E68112AA6907AE9AF5E9AABF013CC271B8B3B28AD4EB7FAD92648B98B8B2CB`; result SHA256 `D7920A89B44FE1503EE6BD10615C98344CF332E7380F7E01213C1F59B541F8C1`.
