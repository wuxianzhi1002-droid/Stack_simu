# v57 primary-NA stratified critical selector v3

Run from STACK_simu root with existing Python 3.12.4 environment:

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v3.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v3.py --from-manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v1/candidate_selection_manifest.json
```

With `--from-manifest`, the selector reads exactly the `complete_prefix_bytes` saved in the prior manifest and verifies the SHA before parsing. Without this option, it captures each active JSONL size at startup, reads only that byte prefix, drops any incomplete trailing row, and records prefix hash and row count. Every scheduled node-direction enters the coverage denominator. If no candidate-order ray reaches the detector plane, that direction is rejected; missing margins are JSON `null` and separately counted, never emitted as nonstandard `-Infinity`. Margins use `(36.864-max(abs(x_mm),abs(y_mm)))/0.009`.

The output is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v3/candidate_selection_manifest.json`. This frozen-prefix rerun produced 21 candidates. The snapshot had full37 200/600nm edges for fibers1–3 only; fiber4 high edge and both fiber5 edges are missing, so complete five-fiber two-edge coverage is false. Handoff rows can be sentinel5 and require promotion to the 37 core-area nodes before full-core assessment. No ray trace was run by this selector.

The earlier v1/v2 selector manifests are preserved as diagnostics: v1 omitted no-detector directions from its denominator; v2 included them but could emit `-Infinity`. Use v3 only. Validation level: L1 syntax plus frozen-prefix SHA verification and strict-standard JSON parsing passed; output is candidate selection only, not scientific coverage proof.
