# Reproduction: f5 / 200 nm / m110 / p2401 nested ROI

## Purpose and limits

One-anchor outer-ring diagnostic only. This continuation reuses the hash-verified p2001 central 2001×2001 maps and propagates the newly exposed p2401 ring under the unchanged direct-RS, full-core, pixel-area-integrated model. It cannot establish a full-band result, frozen branch width, or an ROI-tail bound.

## Bound inputs

- Fiber 5, 200.0 nm, order 110; 37 equal-area source nodes, NR64×Nphi128 propagation, fit grid NR32×Nphi64, 9µm square pixels, GL3×3 pixel-area integration.
- Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`; source node table SHA256 `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`; v57 ZMX SHA256 `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`; wavefront model SHA256 `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`.
- Parent p2001 output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/f5_200nm_m110_nr64_np128_p2001_s3_gpu/`; checkpoint SHA256 `01AF6FD49031BF675E09BBFF2B0F3A4C9519863FBD1971C3F33CD05BBA9331A6`; all 37 NPZ hashes passed audit v6.
- Runner v13 SHA256 `0A922FD974C2C34E132FA5F76F32104DBC1607ACC77B6BEAC13414C11FA23F90`. Wrapper SHA256 `41C3CC582A2D2837D3ECAC91823DF30607F7E0B2E0E4BF851EFDB4AFF070319A`. New output is `.../same_anchor_fullcore_roi_closure_v10/f5_200nm_m110_nr64_np128_p2401_s3_gpu/`; no prior output may be overwritten.

## Execution

On verified host `cvm-para-ubuntu-20261020195904`, run from `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project` with `/usr/bin/python3`; wrapper exports `PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs` and `CUPY_CACHE_DIR=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/cupy_cache`, then executes nodes sequentially with GPU backend. Exact launch command after preflight:

```bash
nohup /usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p2401_guarded_v1.py > /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2401_f5_200_m110_nr64_np128_20261104_run01.log 2>&1 < /dev/null & echo $!
```

Wrapper minimum free space: 2,000,000,000 bytes, with a per-node preflight reserve of 25,000,000 bytes. It refuses any existing output directory, pins runner SHA, and verifies each node NPZ against the checkpoint before proceeding.

## Resource estimate

The p2001 output directory occupied 1,178,686,634 bytes. Square-area ratio `(2401/2001)^2 = 1.439760` predicts about 1.70GB total p2401 output. The measured p2001 per-node runtime was roughly 170–172s; area-scaled estimate is about 248s/node or 2.55h, before startup/rehash overhead. At preflight, free disk must be read live; p2001 audit found about 29.74GB free and GPU idle. These are estimates, not guarantees.

## Required post-run checks

Verify p2001 parent checkpoint hash and all 37 parent-node hashes again, 37 p2401 outputs/checkpoint/result, node SHA values, runner/input/operator hashes and free-space floor. Then run the versioned eight-level audit p401→p2401, comparing nested common pixels, ring power, virtual ROI edge flux, active-array clipping, local W90 and the same pilot fixed-window profile/FWHM. Continue ROI growth if unresolved. No full-band PASS/FAIL follows from this anchor.
