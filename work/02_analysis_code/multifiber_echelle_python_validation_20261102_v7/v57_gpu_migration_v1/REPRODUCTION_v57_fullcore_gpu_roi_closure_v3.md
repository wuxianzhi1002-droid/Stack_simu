# v57 GPU ROI closure v3 (single branch, adaptive ROI)

## Purpose and status

This independent Python/GPU calculation refines the most informative cropped nominal-screen response: fiber 5, order 110, 200 nm. The prior p201 screen maps its requested 201x201 window to only 201x119 active detector pixels because its center is at detector pixel index x=8173 of 8192, leaving only 18 pixels to the high-x boundary. The p201 result recorded 2.6526% of included pixel power on the ROI perimeter. These are screening diagnostics, not an acceptance result. The separate 600 nm/order 37 result had a candidate projection width of 1806.42 um, almost the full 1809 um p201 ROI and is also censored.

The v3 runner preserves the v2 propagation and pixel-area formulas. It adds the calibrated PCHIP chief-ray centerline and its calibration samples to metadata so calibrated-center EE90/fixed-aperture postprocessing is reproducible. It stores each raw node image in a compressed NPZ with its SHA-256 and keeps only a compact index in checkpoint JSON, avoiding a second uncompressed copy of all node maps. The 37 weighted core nodes, 9 um square pixels, GL3x3 subpixel area quadrature, NR64xNphi128 propagation, and GPU RS backend are unchanged. No result from this run is itself acceptance.

## Source and inputs

- Runner: `v57_fullcore_gpu_roi_closure_v3.py`
- Local runner SHA-256: `6DDB7CC7A1B19E16C7D83719D0BF4FCAF0A0DD371A71B0D0B8CC1637EB9BB7E3`
- Operator manifest SHA-256: `4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4`
- Source node table SHA-256: `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`
- Wavefront model SHA-256: `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`
- v57 ZMX SHA-256: `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`
- GPU backend SHA-256: `D96C92804DECB87CADD71570ECD8E2495AA86A7184B9FD4107E55268BC716B2C`

## Command and environment

Run from the project root so the runner resolves the same source/model paths:

```text
/usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v3.py 64 128 401 3 gpu none 200.0 110 5
```

This produces 37 per-core compressed pixel maps plus a checkpoint/result under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v1/`. The next ROI levels are p601 and p801, each only after checking the previous output hashes, EE90/captured-power change, fixed-aperture FWHM, and disk free space. Keep at least 2,000,000,000 bytes free on `/mnt/stack_simu_data` before, during, and after each level.

## Verification gates

For each ROI level verify 37/37 node records, the exact matching set of 37 NPZ files, each NPZ SHA in the checkpoint, result/checkpoint hashes, ROI shape after active-array clipping, centerline and input hashes, ROI perimeter power, EE90 width, captured-power ratio relative to the next larger ROI, and fixed-aperture profile/FWHM. Compare p401→p601→p801; do not call convergence until the requested tolerances are met and an independent point confirms them. If the detector boundary clips the expanding window, explicitly record power outside the effective sensor as uncovered/lost and do not renormalize it.

## Runtime record

Prepared for remote host `cvm-para-ubuntu-20261020195904` (RTX 4090, driver 525.105.17). At preparation, `/dev/vdb` reports 53,687,091,200 bytes, while ext4 remains 20,957,446,144 bytes with 2,362,871,808 bytes free. No filesystem resize was performed. Remote run status and result hashes will be appended after the run.
