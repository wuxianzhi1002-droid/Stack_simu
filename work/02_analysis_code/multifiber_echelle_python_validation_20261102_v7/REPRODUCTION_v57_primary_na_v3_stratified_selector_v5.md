# v57 primary-NA critical selector v5

Python 3.12.4; run from repository root after v1 has completed or while v2 is appending (the script captures the exact current file size, retains only complete JSONL rows, hashes the fixed byte prefix, and emits an independent manifest):

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v5.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v5.py
```

Captured v1: 1,492 complete rows / 469,439,023 bytes, SHA256 `675BA4299DFF5927FBCD2ED136CB5D108628A25A305C9C448CD94FDFA629CB16`. Captured v2: 512 complete rows / 452,481,295 bytes, SHA256 `1F647EECE5CDFD7BF4A462CFF90F709B9DE270088620EAEDC3996CDE1ACFD38B`. Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v5/candidate_selection_manifest.json`, SHA256 `1AF1097CF8DD87E98DD3DEAA128930843D1CD1EFC1C4B7DAFD3405CF863CB434`. It contains 35 groups with finite-sample candidate geometry including both 200nm and 600nm endpoints for all five fibers. It is not proof of continuous-NA acceptance, order efficiency, diffraction, physical obstruction, or full spectral acceptance.
