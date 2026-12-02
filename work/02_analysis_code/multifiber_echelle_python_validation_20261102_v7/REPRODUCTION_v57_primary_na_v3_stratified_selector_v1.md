# v57 primary-NA stratified critical selector v1

Run from the STACK_simu repository root using Python 3.12.4 and the existing project environment:

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v1.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v1.py
```

The selector reads only the fixed byte count captured from each active JSONL at startup, truncates an incomplete trailing row, hashes that exact complete prefix, then computes the corrected margin directly from detector coordinates in mm: `(36.864 - max(abs(x_mm), abs(y_mm))) / 0.009`. It selects, per fiber, low/high full37 band-edge rows, the lowest-margin handoff in each available 100nm bin, and the lowest-margin full37 minimum-margin group; duplicate keys merge their reasons. It writes `candidate_selection_manifest.json` to an independent output directory. It does not run new ray traces.

Latest local execution: syntax compilation passed; Python 3.12.4. Captured v1 prefix: 330,498,530 bytes, 1,018 complete rows, SHA256 `840B1B9BAE2EC14DAC9E2AD0A6B6D660F12568CBD8B12AB8B05197885AE1EFA3`. Captured v2 prefix: 296,821,793 bytes, 334 complete rows, SHA256 `B951220A83CDE564C5197E9EF9B554C94D75EC67C660C6723580F74D0272373C`. Manifest SHA256 `199341B73333A3DAB1693D58F31BA2FE309F913573D8BFB4FE0E14E944145A63`; selector SHA256 `BADA515AEF53AD00467C3966A995D48751647C009757812BA0F3CDCE4A193527`. The captured prefix lacks fiber5 band edges and fiber4 600nm edge; manifest correctly marks coverage incomplete. Some handoff rows are sentinel5 and must be promoted/retraced using full37 source nodes before full-core assessment.

Validation level: L1 syntax and deterministic prefix/hash selection completed. This is only a finite-sample candidate selector, not coverage or resolution evidence. Rerun after source snapshots advance to produce a new prefix-bound manifest; do not overwrite the previous manifest if preserving historical selection is required.
