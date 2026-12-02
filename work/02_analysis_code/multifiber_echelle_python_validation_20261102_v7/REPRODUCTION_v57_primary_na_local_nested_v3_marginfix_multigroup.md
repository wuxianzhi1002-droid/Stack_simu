# Reproduction: corrected v3 multi-group nested angular/radial geometry screen

Run from the STACK_simu repository root with the project Python environment:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_multigroup.py --limit 8
```

The runner reads the currently persisted v1/v2 JSONL snapshots and writes only to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_multigroup/`. It preserves the corrected margin calculation `margin_px=margin_mm/0.009`, stores source-snapshot hashes, per-group results, and a checkpoint. The selected rows are provisional finite-NA geometry refinements, not a fullband coverage proof; no efficiency, diffraction, or physical-body obstruction is included. Existing runners and outputs are not modified.

Validation performed before launch: Python syntax compilation. Runtime/scientific status: pending until checkpoint completion and hash review.
