# v57 GPU ROI closure v4: edge accounting

## Purpose

Refine the highest detector-edge/ROI-cropping risk from the completed 13-row p201 nominal screen: fiber 5, 200 nm, order 110. The p201 result SHA is `014DE3FA1EDC96DE45D239A33CDE760A75291F8E05D339DA23816EF4C605A1D6`. Its requested 201×201 ROI was clipped to 201×119 active pixels because the calibrated center is near the 8192×8192 detector edge (pixel-center index x=8173, 18 pixels from the high-x edge); 2.65258% of included power was on the active ROI perimeter. It is an edge diagnostic and candidate only. A separate 600 nm/order 37 candidate had 1806.42 µm projection width, nearly the full 1809 µm p201 window, and remains censored.

v4 preserves the same scalar RS propagation, fit model, 37 area-weighted source nodes, 9 µm square pixel model, GL3×3 pixel-area quadrature, and NR64×Nphi128. It evaluates a **virtual square pixel grid** around the chief-ray center, including coordinates outside the active 8192×8192 detector, then records an active-pixel mask. This allows the per-node NPZ and weighted virtual-map NPZ to account for power that would fall beyond the detector. The extracted detector map/profile zero those off-detector pixels and do not renormalize. The virtual map is a diagnostic continuation of the detector plane beyond its active boundary, not added detector area.

The PCHIP centerline point, tangent/normal, all valid calibration center coordinates, invalid-sample statuses, and holdout residual are stored in output metadata so fixed-aperture EE90 and FWHM postprocessing can be bound to actual calibration data. The checkpoint keeps compact node metadata and NPZ hashes; each per-node NPZ preserves the full virtual pixel map, active mask, profile, and pixel indices.

## Code and model bindings

- Runner: `v57_fullcore_gpu_roi_closure_v4.py`
- Runner SHA-256 (local=remote): `061D67937D7BB9161192500AF0D2157534B2BABBAA22137C60EDCCA7D8E3D57B`.
- Operator manifest SHA-256: `4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4`
- Source node table SHA-256: `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`
- Wavefront model SHA-256: `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`
- v57 ZMX SHA-256: `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`
- GPU direct-RS backend SHA-256: `D96C92804DECB87CADD71570ECD8E2495AA86A7184B9FD4107E55268BC716B2C`

## Selected command

Run from the project root; explicit patch size is mandatory:

```text
/usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v4.py 64 128 401 3 gpu none 200.0 110 5
```

Run p601 and p801 only after checking the preceding ROI result/hash, active/off-detector energy accounting, fixed-aperture EE90 and FWHM, runtime, and available bytes. At each stage preserve at least 2,000,000,000 bytes free on `/mnt/stack_simu_data`; stop before a stage if a conservative output estimate would cross that floor. Results are isolated under `same_anchor_fullcore_roi_closure_v2/` and do not overwrite p201 screening data.

## Verification

Require all 37 core nodes, 37 matching NPZ files, checkpoint-to-NPZ SHA agreement, result/checkpoint hashes, and unchanged model input hashes. Report virtual ROI shape, active ROI shape, per-node and weighted off-detector power, virtual ROI perimeter power, active detector power without renormalization, calibrated-center EE90, fixed-aperture profile/FWHM, and p401→p601→p801 changes. The p201 candidate FWHM is not an acceptance metric. The full user goal remains 200–600 nm coverage plus converged worst-case FWHM ≤0.020 nm.

## Runtime record

Host `cvm-para-ubuntu-20261020195904`, NVIDIA RTX4090, driver 525.105.17. The cloud block device is 50 GiB but mounted ext4 is still 19.5 GiB with about 2.36 GB available. Do not alter partition/filesystem. Remote output path, command PID, logs, per-level checkpoints, hashes, measured runtime, and final disk status will be appended after execution.


## Actual p401 execution record

- Host: `cvm-para-ubuntu-20261020195904`, RTX4090 / driver 525.105.17; remote project `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project`; isolated `PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs`, `CUPY_CACHE_DIR=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/cupy_cache`.
- Command: `/usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v4.py 64 128 401 3 gpu none 200.0 110 5`; PID 30092; completed 37/37 in 722.2s. Log: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/remote_logs/v57_roi_closure_f5_200nm_m110_p401_20261103_run01.log`.
- Checkpoint SHA256 `505AC40D22759FBFC822450A032A1C4146B0399BFE68490834F6C933C93AC2FE`; result SHA256 `7BA9D9B4F596FB1FC5F78F9516C53AA15E1BD362ECED9D4EF05A852487C6BC7`; weighted virtual-map SHA256 `DEF1BAC696117717352CF6BBECFE28F97DE3CB09117EA953CFC161C2B989D474`. All 37 node NPZ hashes matched the checkpoint both remotely and in the local snapshot. Result is `FULLCORE_PIXEL_INTEGRATED_EDGE_DIAGNOSTIC_NOT_ACCEPTANCE`.
- Weighted 401x401 virtual patch: active subset 396x219 (86,724 pixels); integrated patch power active `2.132956144e9`, off-detector `1.837808922e9`, virtual total `3.970765066e9`; off-detector share within this finite virtual patch 46.2835%. Active-map perimeter fraction 0.7045%; virtual-map perimeter fraction 0.9938%. These are finite-patch quantities, not full-plane total loss or closed encircled energy. Projection width 1899.0573 um / local centerline slope 14956.1688 um/nm = 0.126975 nm, diagnostic only; the projection grows with ROI and is not the frozen fixed-aperture spectral FWHM.
- Independent GPU re-evaluation of node 19 with a fresh output path reproduced the saved p401 node map bitwise: NPZ SHA `39D3D26823425EAC65AB496D13C3270A01E0EE10B76193D282CB4E178D0A7D9D`; max pixel difference 0. It also matched global pixel indices/mask and centerline, tangent, calibration, NR64x128, GL3, 9um pitch/area and operator hash.
- Disk at completion: ext4 remained 20,957,446,144 bytes, available about 2,314,522,624 bytes; `/dev/vdb` is 53,687,091,200 bytes. No partition/filesystem resize performed.
