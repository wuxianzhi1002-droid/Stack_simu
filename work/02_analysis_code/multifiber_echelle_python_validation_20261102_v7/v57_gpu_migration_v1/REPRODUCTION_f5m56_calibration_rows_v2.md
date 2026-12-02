# f5/m56 branch calibration rows v2 (GPU)

This run completes the four remaining calibration responses for the f5/m56 branch. It reuses the already audited 400 nm calibration only after checking its response, profile, checkpoint, all 37 node IDs, and operator context hash. Each new response is computed as a sequential full 37-core, noncoherent, pixel-area-integrated GPU response at NR64 × Nphi128, 201 × 201 detector pixels, GL3 × 3. The batch freezes W_branch = max(W90_i) only after all five calibration rows pass node and hash checks. Holdouts are excluded from freezing W and are not part of this batch.

## Code and inputs

- Runner: `run_branch_stream_f5m56_calibration_v2.py`
- Producer: `branch_stream_fullcore_response_producer_v1.py`
- Fixed extraction consumer: `branch_stream_fixed_extraction_v1.py`
- Operator manifest SHA256: `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`
- Schedule SHA256: `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238`
- Context manifest SHA256: `6F3EBD33F22D8EC3100C709F129907DB138C881751DA070B83A1672F0B745A66`
- Contexts: 391.5 nm, 391.75 nm, 406.25 nm, 406.5 nm. Their hashes are recorded in the run manifest; the first three expected hashes are additionally embedded in the runner.
- Existing 400 nm row: response `890D245F09FCE277B86493C009C2C3166E0A1B9D1CC819103A0BD0FC1C2AE419`; checkpoint `C11F17C3B18C2009D163A9DF6673CE7DF7A631E4D88B2F86D4BA09E792888B5F`; profile `79C93B79E8672FE0F07B4B08BBB50AAC339057412A7A0CEFCD32AC178908FE8F`.

## Environment and command

Remote project root: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project`.
Python: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/venv/bin/python` (Python 3.10.12, NumPy 1.26.4, SciPy 1.13.1, CuPy 13.5.1).
GPU: RTX 4090. Outputs are isolated under `.../branch_stream_p201_semantic_closure_v1/calibration_rows/`; row outputs and logs are named by row and wavelength. The runner writes an atomic `calibration_manifest.json` after each verified row and refuses an unrelated preexisting output root.

Launch environment:
```sh
cd /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project
PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs
V57_CAL_OUT_ROOT=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/calibration_rows
V57_CAL_INPUT_ROOT=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/inputs
V57_SCHEDULE_SHA256=C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238
python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/run_branch_stream_f5m56_calibration_v2.py
```

Each response output must show status COMPLETE_COMPACT_RESPONSE, exactly 37 unique nodes, and response/profile hashes bound in its checkpoint. The branch W is an engineering freeze candidate for this branch only; it does not complete the full 375-branch task or establish full-band acceptance. No holdout response may alter W.

## Execution status

Pending at document creation. Append actual start time, PID, log path, completed rows, response/checkpoint hashes, frozen W, and disk/GPU status after execution. Preserve failed attempts and outputs; do not overwrite.

