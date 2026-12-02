# Reproduction: f5 / 200 nm / m110 / p1001 nested ROI

## Purpose and status

This is an ROI growth diagnostic for one edge anchor. It extends p801 to p1001 by reusing only the p801 central pixel map after checkpoint and node-hash validation, then calculating the newly exposed ring with the same direct-RS GPU model. It is not the full-band acceptance calculation. Fixed aperture width remains a pilot rule, and the outer-plane energy is not bounded by any finite patch.

## Frozen inputs

- Fiber/order/wavelength: f5 / m110 / 200.0 nm.
- Source: v60 37-node table, node weights preserved.
- Propagation pupil sampling: NR64 × Nphi128; fit sampling NR32 × Nphi64; degree-8 fit; pixel area quadrature GL3; 9 µm square pixels.
- Frozen operator manifest SHA256: `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Previous p801 result has 37/37 nodes and runner SHA `9EFCB36088599FDB0F8378F140ED5BA074B860A2A92E4B2AC25AC1F594A66AA4`; its checkpoint SHA256 is `6B26529496432204E6C948E5BC8B4B3AC2A5378A22356C2B703841895C8AB81F`.
- p801-to-p1001 overlap uses the same 801×801 virtual pixel indices. The existing p401/p601/p801 audit found zero pixel mismatches in nested active-map crops; p801 complete node files were checkpoint-hash audited.

## Code and command

- Runner: `v57_fullcore_gpu_roi_closure_v9_nested.py`, SHA256 `97604CBBD92DC446468181AE1BB8D323EAB2110A1373801C1B431249E82F2FA9`.
- Guarded orchestrator: `v57_run_p1001_guarded_v1.py`, SHA256 `322A017E2C3DF10E9A22CBE8CDF7255FCE021A6B1FA42E9AE7DBE5954991A4D4`.
- The wrapper sets isolated `PYTHONPATH` and CuPy cache paths, rejects an existing output folder, checks p801 hashes through the runner, writes nodes sequentially, verifies each checkpoint/NPZ hash, and stops below 2 GB free disk.
- Remote project root: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project`.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v6/f5_200nm_m110_nr64_np128_p1001_s3_gpu/`.
- Launch (from remote host): `cd /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project && nohup /usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p1001_guarded_v1.py > /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1001_f5_200_m110_nr64_np128_20261103_run01.log 2>&1 < /dev/null & echo $!`.

## Validation interpretation

Record 37/37 completion, all node NPZ-to-checkpoint hashes, result/checkpoint SHA256, free-space checks, and p801-to-p1001 center-crop equality. Analyze local virtual W90 only as an ROI diagnostic. Compute fixed-profile signal from active detector pixels only, with no renormalization and pilot width clearly labeled. A shift in W90/FWHM or significant outer-ring energy means this anchor remains ROI-sensitive and requires another ROI level or a separately justified tail bound. This run alone cannot establish branch calibration, all-band coverage, a worst-case FWHM, or PASS.

## Actual execution

Executed 2026-11-03 UTC. Remote wrapper PID60649 completed 37/37; per-node NPZs were checked against checkpoint after each response. Final p1001 result SHA256 `6C7978DEF9AA374645CBF52FAB8692E0DA98ACE13E09A0F59B3AF9B7D4F36A21`; checkpoint SHA256 `1746378F7BD29BC9992F893812AC7051DC3A5169CE80CF200927CAEDD03E1F8F`; final free space 32,102,068,224B. Remote log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1001_f5_200_m110_nr64_np128_20261103_run01.log`.

Four-level audit (p401/p601/p801/p1001) code `audit_fixed_aperture_nested_roi_v3.py` SHA256 `5DC8FFD5CB38D9BF85C1C543F43BA2D7DC790348B8DEB810B694EE42610CC115`, output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fixed_operator_roi_audit_f5_200nm_m110_v3/audit.json` SHA256 `FC5EED083840582E2851BA8D46DD25BF6D0EF931A669B472368E0FA17188DDAD`. W90 grows 3.269→4.899→6.529→8.159mm; fixed pilot aperture FWHM grows 0.126504→0.185682→0.247423→0.309227nm. p1001 is still ROI-sensitive, and this is not acceptance.
