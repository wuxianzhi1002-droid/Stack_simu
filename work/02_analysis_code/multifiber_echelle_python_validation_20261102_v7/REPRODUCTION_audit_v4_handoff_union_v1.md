# v4 adjacent-order same-ray union audit

Run from the repository root:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v4_handoff_union_v1.py --groups work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/groups.jsonl --checkpoint work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/checkpoint.json --output work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_union_f3_274p1875_v1/result.json
```

The script requires `checkpoint.json.groups_sha256` to match the exact bytes read from `groups.jsonl`, then checks each angular mask bit count and combines identical node/direction bits across adjacent orders. Output is a finite sampled geometric diagnostic only, not continuous coverage, throughput, or extracted-FWHM acceptance.
