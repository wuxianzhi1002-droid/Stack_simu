# Checkpoint-bound all-order prefix v2

This version corrects v1's post-copy flush-on-closed-file exception. v1's failed execution and copied prefix remain preserved; the existing prefix was independently verified against the source checkpoint and audited by `audit_existing_checkpoint_bound_prefix_v1.py`.

To build a future prefix from a preserved stable snapshot (output directory must not exist):

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_checkpoint_bound_allorder_prefix_v2.py --snapshot work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T154350/attempt_02 --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_future_44350
```

For the already-created exact-prefix file, complete the independent audit without copying it again:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_existing_checkpoint_bound_prefix_v1.py --snapshot work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T154350/attempt_02 --prefix-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T154350_44350
```

Existing Anaconda Python, standard library only; input count/hash are read from the captured checkpoint. The audit also verifies the full snapshot against its manifest and records complete 37–111-order geometry unions, source-area weights, exceptions, and limitations. Results are finite 37-core-node × 16-angle screening only, not optical acceptance or FWHM.
