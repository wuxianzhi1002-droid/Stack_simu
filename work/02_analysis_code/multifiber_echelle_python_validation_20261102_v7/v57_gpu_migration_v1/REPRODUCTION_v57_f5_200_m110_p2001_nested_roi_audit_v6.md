# Reproduction: p2001 nested ROI audit v6

## Scope and status

This is a single-anchor edge/ROI diagnostic for f5, 200 nm, m110. It checks integrity and nested consistency of p401/p601/p801/p1001/p1201/p1601/p2001, then measures local-ROI W90, virtual/active-array power, a fixed pilot-aperture profile, and successive ROI ring differences. It is not a full-band acceptance result. The branch W90 is not frozen, pupil/subpixel convergence remains pending, and the finite ROI gives no upper bound on power beyond the computed window.

## Inputs and hash binding

- Operator manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json`, SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Analysis module: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_fixed_extraction_batch_v1.py`, SHA256 `4D208A600249CC439C5A0C58FBB7F4ED853D0742BAEDC76139AB14193973AD0A`.
- Audit script: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v6_p2001.py`, SHA256 `0784E31326ACBDB501D32A606AB987C6A3B7E2866550F6883A2870E7E037C274`.
- p2001 runner: `v57_fullcore_gpu_roi_closure_v12_nested_p2001.py`, SHA256 `00A38AF861E6D07FE6BD2E2A4C8B6A4E8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB`; checkpoint 37/37 SHA256 `01AF6FD49031BF675E09BBFF2B0F3A4C9519863FBD1971C3F33CD05BBA9331A6`; result SHA256 `879714B0310E35187504806F38355AAC72B226B87A267934D8D4948B47FA9C6A`. Parent p1601 checkpoint SHA256 `A5CFDF5D8B8FB11E27B8E43D4653964A4730015CD1D79044CDE4DA75003AE14B`.
- The audit validates all 37 node NPZs at each of seven levels, result/checkpoint identity, expected runner pins (p801–p2001), operator SHA and each nested parent-checkpoint link. Common crops are compared element-by-element.

## Run command and environment

Remote host: `cvm-para-ubuntu-20261020195904`, key-only SSH with previously verified host key. Python 3.10 uses `PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs` (NumPy 1.26.4). The audit script was uploaded to the isolated directory `.../audit_nested_roi_v3_transfer_20261103/`; audit output was written as a new file under p2001 output, without changing the raw simulation outputs. The execution command was:

```bash
BASE=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project
AUD="$BASE/work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103"
DATA="$BASE/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1"
export PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs
/usr/bin/python3 "$AUD/audit_fixed_aperture_nested_roi_v6_p2001.py" \
 --p401 "$DATA/same_anchor_fullcore_roi_closure_v2/f5_200nm_m110_nr64_np128_p401_s3_gpu" \
 --p601 "$DATA/same_anchor_fullcore_roi_closure_v4/f5_200nm_m110_nr64_np128_p601_s3_gpu" \
 --p801 "$DATA/same_anchor_fullcore_roi_closure_v5/f5_200nm_m110_nr64_np128_p801_s3_gpu" \
 --p1001 "$DATA/same_anchor_fullcore_roi_closure_v6/f5_200nm_m110_nr64_np128_p1001_s3_gpu" \
 --p1201 "$DATA/same_anchor_fullcore_roi_closure_v7/f5_200nm_m110_nr64_np128_p1201_s3_gpu" \
 --p1601 "$DATA/same_anchor_fullcore_roi_closure_v8/f5_200nm_m110_nr64_np128_p1601_s3_gpu" \
 --p2001 "$DATA/same_anchor_fullcore_roi_closure_v9/f5_200nm_m110_nr64_np128_p2001_s3_gpu" \
 --operator-manifest "$AUD/operator_manifest_v1.json" \
 --analysis-module "$AUD/analyze_fixed_extraction_batch_v1.py" \
 --output "$DATA/same_anchor_fullcore_roi_closure_v9/audit_nested_roi_v6_p2001_result.json"
```

## Result

Remote audit JSON SHA256 `EAF0EE1495345936243DAECA477F819E0E2D8688062C7BD711846C8F675AD68A`; the collected local copy has the same SHA. All common crops, including active detector maps, had zero differing pixels. From p1601 to p2001 the added ring contributes 35.9809% of p2001 ROI power; p1601 contains only 64.0191% of the p2001 local-ROI power. Local W90 grows from 13,049.333 to 16,308.591 µm. With the same fixed pilot aperture (4,898.993 µm), active profile FWHM changes from 0.495430 to 0.619099 nm. The p2001 window spans 18,009 µm, so its W90 diameter is about 90.56% of the window width. The active array excludes 70.3027% of p2001 virtual-ROI power. These values indicate continued severe ROI/array sensitivity; they do not provide a finite tail error bound. The repeated FWHM values from 0.126504 nm at p401 to 0.619099 nm at p2001 are diagnostic and not the final calibrated branch FWHM.

Remote p2001 directory size at completion was 1,178,686,634 bytes; free persistent-disk space was 29,739,417,600 bytes; GPU was idle. A p2401 outer-ring extension is feasible by storage, estimated at about 1.44 times p2001 data (roughly 1.7 GB total) and about 2.5 hours if runtime scales with pixel count.
