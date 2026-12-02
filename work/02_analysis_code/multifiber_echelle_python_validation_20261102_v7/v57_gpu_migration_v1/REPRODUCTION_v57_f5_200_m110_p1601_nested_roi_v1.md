# Reproduction: f5 / 200 nm / m110 / p1601 nested ROI

## Purpose and limits

Single-anchor ROI growth diagnostic only. This stage reuses only the p1201 central 1201×1201 pixel maps after verifying the complete checkpoint and all 37 NPZ hashes, then propagates the newly exposed ring under the unchanged direct-RS model. It does not freeze the full branch W90 or establish the full-band FWHM. Fixed width remains the p401/p601 pilot width of 4,898.9933326462615 µm; output must separately report aperture/ROI boundary contact and active-detector clipping.

## Bound input and model

- Fiber 5, wavelength 200.0 nm, order 110, 37 weighted finite source-core nodes; NR64×Nphi128, fit grid NR32×Nphi64, degree-8 pupil/OPD fit, 20% ray holdout, 9 µm square pixels, GL3×3 area integration.
- Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Previous p1201 checkpoint SHA256 `80FAEA46C37F12470BC3A8158883924F60652CB18C677246F7B4B32AE305121B`; result SHA256 `229829F07798C5718298D386F4C88CCB3A77C4D86183A8A6159CC8D45693FA19`; runner SHA256 `DE074697795BA43ECD3C1760B317D62D62C3B04B515F242DA8D92FF020ABF523`; 37/37 nodes and hashes verified.

## New code

- Nested runner: `v57_fullcore_gpu_roi_closure_v11_nested.py`, SHA256 `F8F52FDF84D6E3C50834E7AD16AB06436BE40E93B7EFA80F824DF2C28B350442`. It validates p1201 identity/complete checkpoint, each node hash, input/model/operator/centerline agreement and then reuses the nested central 1201² maps.
- Guard wrapper: `v57_run_p1601_guarded_v1.py`, SHA256 `1DB90252F49AB759A9EF26009DF38A5C6FB9EF7300125DC7E39059CFE802EFAC`. Sequentially checks each node/checkpoint hash and enforces at least 2 GB free space.
- Target output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v8/f5_200nm_m110_nr64_np128_p1601_s3_gpu/`.

## Command

From remote project root `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project`, launch the guarded wrapper with `/usr/bin/python3` under `nohup`; it runs each node as `v57_fullcore_gpu_roi_closure_v11_nested.py 64 128 1601 3 gpu <node> 200.0 110 5`. Preserve the dedicated remote log, checkpoint, node files and result.

## Acceptance boundary

The p1201 audit v4 found W90 values 3.269, 4.899, 6.529, 8.159, 9.789 mm for p401 through p1201; p1001→p1201 added ring held 30.53% of the larger ROI virtual power. The fixed pilot aperture intersects the ROI edge, and only 67.26% of the p1201 active-map power lies in that aperture. These are substantial truncation indicators. p1601 is only a further ROI diagnostic. Compare p1201→p1601 nested crop, outer-ring power, W90, actual fixed-window edge/capture metrics and FWHM; if it remains ROI-sensitive, continue to p2001. No ROI tail bound or full-band numerical acceptance is implied.

## Execution status (running)

- Remote host `cvm-para-ubuntu-20261020195904`, verified key-only SSH and known host. At 2026-11-03 16:47:34 UTC (2026-11-04 00:47:34 Asia/Shanghai): wrapper PID 91089 active; node2 runner PID 92383 active. Node1 completed in 125.7 s, 19,307,487-byte NPZ hash `CDC307BAF88ACCD342D04306EF789D9A8EDD95C2B37660D76EDF5EC6A51BF728`; checkpoint 1/37. Node2 is still computing; no node2 checkpoint yet.
- Remote log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1601_f5_200_m110_nr64_np128_20261104_run01.log`.
- Start command: `nohup /usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p1601_guarded_v1.py > /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1601_f5_200_m110_nr64_np128_20261104_run01.log 2>&1 < /dev/null &` from project root.
- At last check the data filesystem was 52,655,996,928 bytes with 31,615,049,728 bytes free; RTX 4090 showed 1,158 MiB used and 100% utilization. The wrapper reserves at least 2,000,000,000 bytes free.
- Status: running, not an acceptance result. Recheck the same wrapper/checkpoint after any wait; do not submit a duplicate.
