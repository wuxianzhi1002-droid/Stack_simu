# v57 f5 promoted-full37 critical batch v2

Python 3.12.4, run from repository root. This runner verifies the frozen v5 selector manifest prefixes, promotes all selected f5 rows to the complete 37 equal-area source nodes, checks area weights sum to one, and writes only to the isolated f5-v2 output directory. It is a finite-sample geometry refinement, not a continuous-NA, efficiency, diffraction, physical-obstruction, or full-band acceptance proof.

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_f5_v2.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_f5_v2.py --manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v5/candidate_selection_manifest.json --fibers 5 --min-wavelength 400 --limit 16
# After first invocation completes, resume missing f5 low-edge/handoff rows without overwriting logs
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_f5_v2.py --manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v5/candidate_selection_manifest.json --fibers 5 --min-wavelength 0 --limit 16
```

Input manifest SHA256: `1AF1097CF8DD87E98DD3DEAA128930843D1CD1EFC1C4B7DAFD3405CF863CB434`. It contains seven f5 selections: 200nm full37 edge, four sentinel5 handoffs (201.75, 398.75, 494.5, 598.5nm; the runner promotes these to full37), 510nm full37 minimum-margin, and 600nm full37 edge. The first trace checkpoint is expected after the first complete selected group; stdout/stderr and JSONL/checkpoint are isolated under `v57_primary_na_local_nested_v3_marginfix_f5_v2/`.
