# Reproduction: f5 / 200 nm / m110 / p2001 nested ROI

## Scope and acceptance boundary

This is an isolated outer-ring diagnostic continuation. It reuses the already audited p1601 central pixel maps and computes only the newly exposed p2001 ring for each of the same 37 finite source-core nodes. It does not re-run prior propagation and cannot establish full-band acceptance. W90 remains a local-window quantity until full-space loss is bounded; the p401/p601 fixed width is a pilot comparison aperture, not a frozen branch width.

## Frozen inputs

- Fiber 5, 200.0 nm, order 110; source table: work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json, SHA256 D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B; 37 equal-area source nodes.
- v57 prescription: work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx, SHA256 DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB.
- Wavefront model SHA256 86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915; operator manifest SHA256 4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4.
- Verified parent p1601 directory: /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v8/f5_200nm_m110_nr64_np128_p1601_s3_gpu; checkpoint SHA A5CFDF5D8B8FB11E27B8E43D4653964A4730015CD1D79044CDE4DA75003AE14B; result SHA 428BD5F97C33533C48A4DE5871EEC17BA803DAA08ABEBCE39237DF5B14DFB6AB; 37/37 node records and NPZ hashes audited.
- Fixed numerical settings: propagation pupil 64x128, fit grid 32x64, 37 nodes, GL3x3 pixel-area integration, 9 µm square pixels, no per-node recentering, fixed 9 µm dispersion bins. p2001 adds 1,440,800 virtual ROI pixels per node beyond p1601.

## Versioned code and outputs

- Runner: v57_fullcore_gpu_roi_closure_v12_nested_p2001.py, SHA256 00A38AF861E6D07FE6BD2E2A4C8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB. It validates parent p1601 checkpoint, runner/model/operator identity and every node NPZ hash before reuse.
- Guarded sequential wrapper: v57_run_p2001_guarded_v1.py, SHA256 18C0856EAD44A5318C4BA7C590D5D3FB4E9C137D556F725D1C5D48B0E5180A3F. It checks the unique output path, verifies every completed node hash, and stops before/after a node if free space falls below 2,000,000,000 bytes.
- Expected remote output: /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/f5_200nm_m110_nr64_np128_p2001_s3_gpu/.
- Remote log: currently open at /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2 (launch shell redirection created this exact path; preserve it). After completion, copy this log to /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2001_f5_200_m110_nr64_np128_20261104_run01.log if the destination remains absent.

## Run command

From remote project root /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project, after key-only SSH host verification and confirming p2001 output is absent, no competing job exists, GPU is available, and free space remains above 2 GB:

    nohup /usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p2001_guarded_v1.py > /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2001_f5_200_m110_nr64_np128_20261104_run01.log 2>&1 < /dev/null & echo $!

The wrapper sets PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs and CUPY_CACHE_DIR=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/cupy_cache, then runs one node at a time using /usr/bin/python3, GPU backend, p2001, seed 3, NR64xNphi128, GL3, f5/200nm/m110. Remote execution was started 2026-11-04 02:14 Asia/Shanghai after the audit and capacity preflight.

## Resource estimate

The p1601 directory occupied 755,280,572 bytes. Area scaling (2001/1601)^2 gives an approximate p2001 directory size of 1.18 GB; budget up to 1.5 GB. Existing free space at preflight was 30,919,909,376 bytes. The newest p1601 ring layer measured about 128.97 s per node; pixel-count scaling estimates about 166 s/node or 1.7 h total, with an operational allowance of 2.5 h. These are estimates, not guaranteed bounds. The wrapper retains a hard 2 GB free-space floor.

## Required post-run checks

1. Verify checkpoint nodes 1–37, all 37 node NPZ SHA256 values, aggregate map SHA, result SHA, runner/input/operator hashes, and p1601 parent checkpoint binding.
2. Compare p1601 common crop against p2001 common crop at every pixel; report virtual and active maps, outer-ring power fraction, perimeter flux, active-detector clipping, local W90, and the same pilot fixed-width profile/FWHM.
3. Keep status diagnostic only unless the ROI tail, frozen per-branch W, full-band map, pixel quadrature, and extraction rules are separately converged.

## Execution record

- Started 2026-11-03T18:14:21Z (2026-11-04 02:14:21 Asia/Shanghai); wrapper PID 128359 and current node runner PID 128360. Actual remote stdout/stderr file is the persistent-disk project-root file named space-2, shown as path /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2. Node 1 completed at 2026-11-03T18:17:13Z: elapsed 161.0 s, NPZ SHA256 C5B8902B016DC595F46A835B3B39FFF60581217D234F0CD48394BDCB06D499C9 (30,152,429 bytes), checkpoint 1/37 SHA256 ED66A0268FE585F44382AECF07DE6D77A3083AE5DCCA17F0DE2C2A953EE1AFC3, result SHA256 5515712A0801B998A03997DF4779F3C9A6E36E04759349D9806F245C8E1476FC. At 18:17:19Z node 2 PID 129564 was active and the wrapper PID remained 128359. Disk free was 30,825,820,160 bytes and RTX4090 showed 0%/0MiB during the short node transition. The output is continuing; node 1 is not an acceptance result.
