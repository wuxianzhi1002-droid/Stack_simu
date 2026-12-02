# Reproduction: f5 / 200 nm / m110 / p2401 nested ROI (v2)

## Status and correction history

The first start used isolated runner v13 and failed its precondition before any pixel propagation: its expected p2001 runner SHA contained a typo. The failed log is retained at `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2401_f5_200_m110_nr64_np128_20261104_run01.log`; the output directory is empty and preserved. Runner v14 fixes only that parent SHA constant and changes to a new isolated output directory. No scientific equation, pupil, detector, ROI integration, or extraction logic changed.

The corrected v14 run is active: wrapper PID 177030, node runner PID 177031, node1 started 2026-11-03T20:17:12Z. Log: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2401_f5_200_m110_nr64_np128_20261104_run02.log`.

## Bound inputs and code

- Fiber 5, 200.0 nm, order 110; 37 equal-area source nodes, NR64×Nphi128 propagation, fit grid NR32×Nphi64, 9µm square pixels, GL3×3 pixel-area integration.
- Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`; source node table SHA256 `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`; v57 ZMX SHA256 `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`; wavefront model SHA256 `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`.
- Parent p2001 checkpoint SHA256 `01AF6FD49031BF675E09BBFF2B0F3A4C9519863FBD1971C3F33CD05BBA9331A6`. Before the v14 launch all 37 parent NPZ files were rehashed and matched the checkpoint records.
- Runner v14: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v14_nested_p2401.py`, SHA256 `7BD033D882CFCD650C93AA26571CA22F762F6F985323BF78BFC8F97AE188C2B7`. Guard wrapper v2: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p2401_guarded_v2.py`, SHA256 `03A6D8791654438EAA728E4A44C7096A69D88C72A78B10905E121BD42C6E9FE1`.
- Corrected output: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v11/f5_200nm_m110_nr64_np128_p2401_s3_gpu/`. Prior v13's empty output directory remains at closure_v10; it is not reused.

## Command and environment

Host `cvm-para-ubuntu-20261020195904`, key-only SSH with verified host key. Runtime `/usr/bin/python3` with `PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs`, CuPy cache on persistent disk. Corrected start command:

```bash
nohup /usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p2401_guarded_v2.py > /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2401_f5_200_m110_nr64_np128_20261104_run02.log 2>&1 < /dev/null & echo $!
```

Wrapper runs one GPU node at a time, checks parent checkpoint identity and all parent-node hashes, pins runner SHA, refuses existing output, validates every new node against checkpoint and maintains at least 2,000,000,000 bytes free.

## Resource estimate

From p2001's actual 1,178,686,634-byte directory and about 170–172s/node, area scaling `(2401/2001)^2=1.439760` gives roughly 1.70GB and 2.5–2.6 hours. At corrected launch: persistent disk free 29,739,307,008 bytes; RTX4090 at 0%/0MiB immediately before the run, 100%/1,334MiB on the first active poll. Estimates may change with observed runtime.

## Scientific boundary

p2401 remains a single edge-anchor ROI diagnostic. It must be audited against all previous levels with nested crop equality, ring power, edge flux, active-array clipping, W90 and the same pilot fixed profile. No outside-window tail bound, frozen branch W, or fullband PASS/FAIL is implied.
