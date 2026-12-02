# Reproduction: f5 / 200 nm / m110 / p1201 nested ROI

## Purpose and limits

This is a single-anchor ROI growth diagnostic. It reuses only the p1001 central 1001×1001 map per source node after checking identity and hashes, then propagates the new p1201 outer ring under the frozen direct-RS model. It cannot establish the all-band worst FWHM. The fixed extraction width is the existing p401/p601 pilot width (4,898.993 µm), not a frozen branch calibration width. Report whether the aperture cross-strip touches the ROI boundary; use active detector pixels without renormalization for signal.

## Frozen model inputs

- Fiber 5, wavelength 200.0 nm, order 110; 37 weighted finite source-core nodes.
- Direct RS pupil grid NR64×Nphi128; OPD/pupil fit grid NR32×Nphi64, degree 8; 9 µm square pixel pitch, GL3×3 area integration.
- Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Previous p1001 run 37/37; result SHA256 `6C7978DEF9AA374645CBF52FAB8692E0DA98ACE13E09A0F59B3AF9B7D4F36A21`; checkpoint SHA256 `1746378F7BD29BC9992F893812AC7051DC3A5169CE80CF200927CAEDD03E1F8F`; prior runner SHA256 `97604CBBD92DC446468181AE1BB8D323EAB2110A1373801C1B431249E82F2FA9`.

## Local code

- Runner `v57_fullcore_gpu_roi_closure_v10_nested.py`, SHA256 `DE074697795BA43ECD3C1760B317D62D62C3B04B515F242DA8D92FF020ABF523`. It differs from v9 only in p1001→p1201 output paths, previous-patch binding, expected p1001 runner hash, and diagnostic strings; propagation and extraction formulas are unchanged.
- Guarded wrapper `v57_run_p1201_guarded_v1.py`, SHA256 `4BAA112F6FE7F63EDA9C47ACA9C0C1F7C0372D75A01FAB92B430AF9C51BAD2ED`; sequentially checks each node NPZ against checkpoint and retains at least 2GB free disk.
- Remote output: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v7/f5_200nm_m110_nr64_np128_p1201_s3_gpu/`.
- Remote log: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1201_f5_200_m110_nr64_np128_20261103_run01.log`.
- Launch from project root: `nohup /usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p1201_guarded_v1.py > /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1201_f5_200_m110_nr64_np128_20261103_run01.log 2>&1 < /dev/null &`.

## Verification

Record the actual wrapper/child PID, each node checkpoint/hash and disk check, 37/37 completion, p1001→p1201 nested map crop, W90 and ring energy, fixed-window aperture edge-intersection and captured fraction, active-detector FWHM, result/checkpoint hashes, and limits. Finite local W90 and ROI ring shares are not rigorous energy-tail error bounds; lack of closure requires another ROI level or a justified independent tail bound.

## Execution status

Pending launch.
