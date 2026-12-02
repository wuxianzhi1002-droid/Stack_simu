# Reproduction: p3201 nested ROI audit v8

## Scope and status

Read-only nested ROI audit of the f5 / 200 nm / m110 anchor across p401, p601, p801, p1001, p1201, p1601, p2001, p2401, and p3201. The audit verifies each level's 37 node NPZ hashes against its checkpoint, the runner hashes pinned for p801 and above, operator/identity consistency, every nested checkpoint link, active-mask semantics, and exact common pixel crops. It reports local virtual-map W90, active-array power loss, ROI edge fractions, pilot fixed-aperture profiles/FWHM, and each added outer-ring power.

Status: `PILOT_NOT_ACCEPTANCE`. All nine levels pass node-hash checks; adjacent virtual and active shared crops have zero mismatched pixels. p3201 is not ROI-closed; no bound exists for uncomputed outside-window energy. This is one edge anchor and does not settle full-band coverage or the frozen branch FWHM target.

## Inputs and hashes

- Audit script: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v8_p3201.py`, SHA256 `164258849ADF4D5BA52C824B33034FC7508940282B6FACBBB33C4A5C2E2627A1`.
- Operator manifest: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103/operator_manifest_v1.json`, SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Fixed extraction module: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103/analyze_fixed_extraction_batch_v1.py`, SHA256 `4D208A600249CC439C5A0C58FBB7F4ED853D0742BAEDC76139AB14193973AD0A`.
- p3201 runner v15 SHA256 `817659F9518E78F2225E4AA6CC18DA5A078868B99DD395E1946A337CCE4809DC`; result SHA256 `544EAB068026E5CAD59E8118DFDCCBB7899177F458D4C56BC566BCE52F23C980`; checkpoint SHA256 `CCEB92E273A8412D2D4D31DD57442D1419FE501103F1370FA2FD0D0CAC406653`; 37/37 nodes.
- p2401 parent checkpoint SHA256 `177AB3044ABD0A32E2A8B9EA9DA043C5BF7521AEDB907794D22C78AB45A18229`; p3201 parent binding verified by the audit.
- Result: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v8_p3201_20261104/audit_nested_roi_v8_p3201_result.json`, SHA256 `8B1CFCE36945359A011B3FC463DA4E8A3684CE27BE5C2CF7A858E1F6919FBFEA`.

## Remote execution

Host `cvm-para-ubuntu-20261020195904`, Python 3.10, NumPy 1.26.4 from `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs`. The script was uploaded to an isolated audit directory, compiled, and run on CPU; raw response files were opened read-only. GPU was idle after the p3201 job.

Command (from the remote project root):

```bash
BASE=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project
DATA="$BASE/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1"
AUD="$BASE/work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v8_p3201_20261104"
PREV="$BASE/work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103"
export PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs
/usr/bin/python3 -m py_compile "$AUD/audit_fixed_aperture_nested_roi_v8_p3201.py"
/usr/bin/python3 "$AUD/audit_fixed_aperture_nested_roi_v8_p3201.py" \
  --p401 "$DATA/same_anchor_fullcore_roi_closure_v2/f5_200nm_m110_nr64_np128_p401_s3_gpu" \
  --p601 "$DATA/same_anchor_fullcore_roi_closure_v4/f5_200nm_m110_nr64_np128_p601_s3_gpu" \
  --p801 "$DATA/same_anchor_fullcore_roi_closure_v5/f5_200nm_m110_nr64_np128_p801_s3_gpu" \
  --p1001 "$DATA/same_anchor_fullcore_roi_closure_v6/f5_200nm_m110_nr64_np128_p1001_s3_gpu" \
  --p1201 "$DATA/same_anchor_fullcore_roi_closure_v7/f5_200nm_m110_nr64_np128_p1201_s3_gpu" \
  --p1601 "$DATA/same_anchor_fullcore_roi_closure_v8/f5_200nm_m110_nr64_np128_p1601_s3_gpu" \
  --p2001 "$DATA/same_anchor_fullcore_roi_closure_v9/f5_200nm_m110_nr64_np128_p2001_s3_gpu" \
  --p2401 "$DATA/same_anchor_fullcore_roi_closure_v11/f5_200nm_m110_nr64_np128_p2401_s3_gpu" \
  --p3201 "$DATA/same_anchor_fullcore_roi_closure_v12/f5_200nm_m110_nr64_np128_p3201_s3_gpu" \
  --operator-manifest "$PREV/operator_manifest_v1.json" \
  --analysis-module "$PREV/analyze_fixed_extraction_batch_v1.py" \
  --output "$AUD/audit_nested_roi_v8_p3201_result.json"
```

## Results and limits

- Each level: 37/37 node NPZ hashes match its checkpoint; all parent links and runner/operator bindings pass. Adjacent nested virtual and active pixel crops have zero exact mismatches.
- p2401→p3201 added ring is `43.7336%` of p3201 virtual ROI power; local virtual W90 grows from `19567.565` to `26083.608 µm`.
- Pilot fixed-aperture FWHM changes `0.742166`→`0.989301 nm`; width is held at `4898.993 µm` (max p401/p601 local W90), not a frozen branch calibration width.
- p3201 virtual ROI edge fraction is `0.1249%`; active array loss is `72.7402%`. Small perimeter flux does not bound uncomputed far-tail power.
- ROI closure and full-band FWHM/coverage acceptance remain unestablished; this audit does not support PASS or FAIL for the 200–600 nm requirement.
