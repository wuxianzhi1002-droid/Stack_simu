# v57 local nested angular refinement v3 — corrected margin reproduction

This isolated runner preserves v1/v2 angular/radial parents, inserts radial/angular child samples, and evaluates an independent holdout. Unlike v3 pilot, it derives edge margin from detector coordinates using consistent mm units.

- Runner: `v57_primary_na_local_nested_v3_marginfix.py`
- Input: frozen candidate schedule, v60 source-node table, v1/v2 `groups.jsonl`, `wavefront_huygens_pilot.py`. Runtime metadata records hashes.
- Correct conversion: `margin_mm=36.864-max(abs(x_mm),abs(y_mm))`; `margin_px=margin_mm/0.009` because 9µm=0.009mm. `lam_nm/1000` is a separate valid nm→µm conversion for `trace_path`.
- Syntax check: `python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix.py`
- Run: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix.py --limit 1`
- Output is isolated at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix/`.
- Current status: runner syntax passed; corrected pilot was started at low process priority. This is finite clear-aperture geometry, not fullband certification.
- Script SHA-256: 1DC31A388F0EEDCFFDBC4D7E052AAFD70F0655AC8F97F366CBEDA809CA4D5FB0.


## Pilot checkpoint

- Completed one group: fiber1, 200.0nm band edge, full37 source nodes, assigned order111.
- `groups.jsonl` SHA-256 `7D570B049E8B3CB9D9D9EB89E10CCFBB7804084F757660CA7C6948648397D120`; `sampling_points.json` SHA-256 `F11EE869BB475961B472F563AD03F98694031D12368865DFDEA80C84FAF74986`; `checkpoint.json` SHA-256 `3E020A44A52D1E0827B7080F09C0B3DA54AB43AA03E387A0E52D59721F5BB8E5`.
- Finite candidate-order acceptance was 100% on the v1 parent, v2 parent, nested child, independent holdout, and separate rho=1 parent/child sets. Corrected minimum margins (px): v1 98.603, v2 80.423, child 71.311, holdout 66.318; rho=1 v1 62.684, v2 62.477, child 61.911.
- Parent ray coordinates were repeated exactly in child grids: 0 state changes and 0 margin difference at shared directions. This verifies indexing/recomputation consistency only; it does not provide a continuous-angle error bound. Exit code/stderr was not captured by the hidden launcher; the runner process is absent and the complete 1/1 checkpoint plus output row are present.
