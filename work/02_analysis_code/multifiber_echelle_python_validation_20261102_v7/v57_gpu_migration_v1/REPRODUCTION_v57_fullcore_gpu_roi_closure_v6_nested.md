# v57 GPU nested ROI closure v6 — f5 / 200 nm / m110

## Goal and status

This is an edge/ROI diagnostic within the larger independent 200–600 nm validation. It is not full-band acceptance. The previous f5/200 nm/m110 p401 map is preserved. The p601 run reuses the validated central 401x401 map from each p401 source-core node and calculates only the newly added outer ring. It preserves the 37 incoherent area-weighted source nodes, the scalar direct-RS equations, NR64xNphi128 propagation, GL3 subpixel pixel-area integration, global 9 um square pixels, detector active mask, and off-detector power without renormalization.

## Code / inputs

- Runner: `v57_fullcore_gpu_roi_closure_v6_nested.py`, SHA256 `052C0EA2212D9316A56D4DFB4F708F45ABB8487D64A647EB6A320F2893EAAA4C`.
- Previous p401 runner SHA256 `061D67937D7BB9161192500AF0D2157534B2BABBAA22137C60EDCCA7D8E3D57B`; p401 checkpoint SHA256 `505AC40D22759FBFC822450A032A1C4146B0399BFE68490834F6C933C93AC2FE`. All 37 p401 NPZ hashes are checked before reuse. An independent p401 node19 re-propagation had bitwise-equal pixel output (max abs/relative difference 0), identical pixel indices/mask and matching PCHIP centerline, tangent, pupil sampling, GL3 and pixel-area fields.
- Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`; source node table `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`; wavefront model `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`; ZMX `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`.
- p601 preflight v6: all 13 identity/model/center/sampling checks passed. Prior v5 startup failure is retained separately: only operator-manifest constant was mistyped (missing `A1`); no simulation nodes ran, and the failed log/output path is preserved.

## Remote environment / command

Host `cvm-para-ubuntu-20261020195904`, RTX4090, driver 525.105.17; Python 3.10, NumPy/SciPy and CuPy 13.5.1 from the isolated persistent-disk package path. Use key-auth SSH and strict host-key checking.

```text
/usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v6_nested.py 64 128 601 3 gpu none 200.0 110 5
```

Remote output: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v4/f5_200nm_m110_nr64_np128_p601_s3_gpu/`. Log: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/v57_roi_closure_f5_200nm_m110_p601_nested_v6_20261103_run01/runner.log`. At launch PID 37140; at 2026-11-03 22:37:20 +08 it was 10/37 nodes, all checkpointed node NPZ hashes matched, about 24 seconds per node. Nested geometry computes 200,400 new ring pixels and reuses 160,801 prior map pixels per node. Ext4 available space was 2,282,639,360 bytes (20 GiB filesystem); the block device is 50 GiB but ext4 not expanded. Preserve at least 2,000,000,000 bytes; no filesystem changes.

## Verification / limits

The status remains running/incomplete until node01..37, NPZ/checkpoint/result hashes, aggregate active/off-detector power, virtual/active edge fraction, calibrated slope and FWHM cross-ROI comparison are checked. These square local patches do not equal the fixed cross-dispersion W90 extraction specified in the operator plan. Do not report the changing full-window projection width as accepted FWHM. At 37/37, compare p401 and p601 using the same fixed profile operator and calibrated wavelength mapping, include changes in power and crossing coordinates, and continue to p801 if the ROI or fixed-aperture metric is not numerically closed. Full-band adaptive coverage and global worst-FWHM convergence remain required.
