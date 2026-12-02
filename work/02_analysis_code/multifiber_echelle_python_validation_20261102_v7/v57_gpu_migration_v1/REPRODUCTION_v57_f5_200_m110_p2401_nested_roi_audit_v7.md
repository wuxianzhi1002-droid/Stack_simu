# Reproduction: p2401 nested ROI audit v7

## Scope and status

This is a single-anchor edge/ROI diagnostic for fiber 5, 200 nm, order 110. It audits p401/p601/p801/p1001/p1201/p1601/p2001/p2401 nested maps, all 37 node hashes per level, shared-crop equality, parent checkpoint links, local virtual-ROI W90, active-array power loss, ROI-edge energy, and the same pilot fixed-aperture active-array profile at each level. It is not a full-band acceptance result. The fixed width remains a pilot (max p401/p601 W90); branch calibration, dispersion-map holdouts, pupil/subpixel convergence, and outside-ROI tail error remain unresolved.

## Inputs and hashes

- Operator manifest: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103/operator_manifest_v1.json`, SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Analysis module: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103/analyze_fixed_extraction_batch_v1.py`, SHA256 `4D208A600249CC439C5A0C58FBB7F4ED853D0742BAEDC76139AB14193973AD0A`.
- Audit script: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v7_p2401.py`, SHA256 `8402468723490D5C0C06C3ADFD63118FA32F9B71493810EC28DB5CDD4FC4282B`.
- p2401 runner v14 SHA256 `7BD033D882CFCD650C93AA26571CA22F762F6F985323BF78BFC8F97AE188C2B7`; result SHA256 `E576DCF8862FFBBD4E17A37732027A1C87A115CB6E97A8A0DCE5D1724EEC973E`; checkpoint SHA256 `177AB3044ABD0A32E2A8B9EA9DA043C5BF7521AEDB907794D22C78AB45A18229`.
- p2401 checkpoint contains 37 nodes; wrapper log recorded `COMPLETE_37_37`. Node37 NPZ SHA256 `B9FCFBE1390990404083F6D9E7BEFFBDA916EE92D614E790536294D2A7CEAC29`.
- Remote audit JSON SHA256 `BB58BB9FB54E492D13FB3FC1AE4936593FB9A9E55847914F528C3038899EC8A9`; local collected JSON has the same SHA.

## Remote execution

Host was the previously verified GPU host, key-only SSH with strict host-key checking. Python 3.10, NumPy 1.26.4 from `PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs`. The v7 script was uploaded into an isolated audit directory, compiled, and run read-only over the eight existing response directories. It wrote a separate JSON output and did not modify raw maps.

```bash
BASE=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project
AUD="$BASE/work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v7_p2401_20261104"
PREV="$BASE/work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103"
DATA="$BASE/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1"
export PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs
/usr/bin/python3 "$AUD/audit_fixed_aperture_nested_roi_v7_p2401.py" \
 --p401 "$DATA/same_anchor_fullcore_roi_closure_v2/f5_200nm_m110_nr64_np128_p401_s3_gpu" \
 --p601 "$DATA/same_anchor_fullcore_roi_closure_v4/f5_200nm_m110_nr64_np128_p601_s3_gpu" \
 --p801 "$DATA/same_anchor_fullcore_roi_closure_v5/f5_200nm_m110_nr64_np128_p801_s3_gpu" \
 --p1001 "$DATA/same_anchor_fullcore_roi_closure_v6/f5_200nm_m110_nr64_np128_p1001_s3_gpu" \
 --p1201 "$DATA/same_anchor_fullcore_roi_closure_v7/f5_200nm_m110_nr64_np128_p1201_s3_gpu" \
 --p1601 "$DATA/same_anchor_fullcore_roi_closure_v8/f5_200nm_m110_nr64_np128_p1601_s3_gpu" \
 --p2001 "$DATA/same_anchor_fullcore_roi_closure_v9/f5_200nm_m110_nr64_np128_p2001_s3_gpu" \
 --p2401 "$DATA/same_anchor_fullcore_roi_closure_v11/f5_200nm_m110_nr64_np128_p2401_s3_gpu" \
 --operator-manifest "$PREV/operator_manifest_v1.json" \
 --analysis-module "$PREV/analyze_fixed_extraction_batch_v1.py" \
 --output "$AUD/audit_nested_roi_v7_p2401_result.json"
```

## Result and limits

The audit reported `PILOT_NOT_ACCEPTANCE`; all eight levels had 37/37 node NPZ hashes matching checkpoints, each nested parent link passed, and every adjacent common crop matched exactly for both virtual and active maps (0 differing pixels). At p2001→p2401, the newly added ring is 30.5411% of p2401 local virtual-ROI power. Local W90 increases from 16,308.591 to 19,567.565 µm. Using the same pilot aperture W=4,898.993 µm, the active-array fixed-profile FWHM changes from 0.619099 to 0.742166 nm. At p2401, the virtual-ROI edge fraction is 0.1666%, but the W90 diameter occupies about 90.55% of the 21.609 mm ROI width; the active sensor omits 71.3476% of virtual-ROI power. The small perimeter fraction does not bound the uncomputed far tail. ROI closure is not established, and this anchor cannot decide the full-band threshold.

Remote output: `work/02_analysis_code/.../audit_nested_roi_v7_p2401_20261104/audit_nested_roi_v7_p2401_result.json`. Collected local output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v7_p2401_20261104/audit_nested_roi_v7_p2401_result.json`.
