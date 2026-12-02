# v57 全 375 个分支 chief-ray 映射几何审计

## 用途与边界

本组分析复用既有 v57 1 nm 全核光线/覆盖扫描，并对 operator manifest 的 375 个 fiber/order branch 做 chief-ray 色散映射检查。它只验证几何映射的采样误差，不计算有限芯 PSF、固定 aperture 的 EE90/W90、探测器光信号或分辨率；这些结果不能作为全带接收或 0.020 nm 验收。

## 输入与哈希

- operator manifest：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json` SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`。共 375 branches、1519 calibration rows（其中1478 handoff-side rows）、794 holdout rows。
- 既有 1 nm `order_samples.jsonl`：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1/order_samples.jsonl` SHA256 `410B3C0D1603458F5ACD91D3274DD2CA8F7B161BF1DCDDF68F41AB339A12F557`。审计逐行读取文件，提取每个 fiber/order 已接收光线的最小 detector-edge margin；没有重跑该扫描。
- 源节点表：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json` SHA256 `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`。
- 几何模型：`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py` SHA256 `86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`。光纤中心依既有 v57 context builder 规则，从各纤芯 37 个 source node 的 `field-offset` 坐标分别取中位数，调用 `chief_detector(origin, wavelength_um, order)`。

## 运行环境与复现命令

在仓库根目录的 Python 环境（NumPy、SciPy 可导入；PCHIP 使用 `scipy.interpolate.PchipInterpolator`）执行：

```powershell
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_mapping_v1.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_mapping_v1.py --output-dir work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_all_branch_geometry_mapping_v1
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_mapping_refine_v1.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_mapping_refine_v1.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/finalize_all_branch_geometry_mapping_refine_v1.py
python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_highrisk_refine_v2.py
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_highrisk_refine_v2.py
```

Output directories are immutable run targets: scripts refuse existing outputs. Main all-branch runner writes branch checkpoint records atomically; refinement writes one JSON per branch. Preserve `v57_all_branch_geometry_highrisk_refine_v1` as the record of a post-computation summary TypeError (all 62 branch JSON records were written); the corrected v2 runner wrote a new output directory and did not overwrite v1 artifacts. The finalizer emits summary/checkpoint without re-tracing. No random seed is used; chief-ray geometry is deterministic.

## Sampling design

1. Level 1: for every manifest branch, fit PCHIP centerline and projected `s→lambda` map on 0.5 nm calibration grid plus exact manifest calibration rows; validate at independent 0.25 nm offset grid plus manifest holdout wavelengths. The 0.25 nm heldout points are excluded from the fit.
2. Level 2: all 375 branches use 0.25 nm calibration and independent 0.125 nm test spacing; exact manifest calibration rows are included, and heldout wavelengths are excluded from fit.
3. Level 3: refine the union of the top 25 level-2 mapping-error branches, top 25 curvature branches, lowest 25 1 nm accepted-ray margin branches, and 14 previously identified worst-coverage neighbor branches. This yielded 62 unique branches, tested using 0.125 nm calibration and independent 0.0625 nm offset rays.
4. Mapping error is inverse PCHIP wavelength residual after projecting the actual chief-ray hit onto the local tangent derived from the calibration PCHIP. Reported maxima are sampled heldout maxima; no analytic continuous-error theorem is claimed.

## Results

- Level 1: 375/375 branches valid, zero chief-ray trace failures; max sampled heldout map error `3.1944734877e-4 nm`.
- Level 2: 375/375 branches valid, zero invalid test points or trace failures; max sampled heldout map error `5.4744382965e-5 nm`; p95 `5.0576593253e-5 nm`; median `2.2255186479e-5 nm`.
- Level 3: 62/62 targeted high-risk branches valid; max sampled heldout error `6.0533374722e-6 nm`; p95 `5.9916089086e-6 nm`; zero invalid test points or trace failures.
- Existing 1 nm scan branch minimum accepted-ray detector edge margin: global minimum `0.0002398937 px`; 24/375 branches have minimum `<0.05 px`, 35/375 `<0.1 px`, and 119/375 `<0.5 px`. These are near-edge accepted ray margins, not full PSF encircled-energy margin and not a proof of complete signal capture.
- All 375 branches include one or more handoff calibration rows; 1478 handoff-side calibration rows are represented. Independent tests include manifest holdouts, but this is chief-ray map verification only.

## Artifacts

- Level 1 code `audit_all_branch_geometry_mapping_v1.py` SHA256 `4F437F049B0FAC7859F1F7ACD079C3D450FD0E76760F5D014BE8A6629A9E2631`; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_all_branch_geometry_mapping_v1/summary.json` SHA256 `D5AE8431A9D1B570AD8821D183F9C9B1F8088EC736A5B1B0AAD8568228153C67`; per-branch output SHA256 `FDB89BA1DEE4B72140485858D9465925BDA838C5C76148223C84586C2B210C49`.
- Level 2 code `audit_all_branch_geometry_mapping_refine_v1.py` SHA256 `0B8CDB549B2066EA9015DDCB933998E1F0E7EAAB167E4CB37CE49F91101A3735`; finalizer `finalize_all_branch_geometry_mapping_refine_v1.py` SHA256 `AFA095552990631335FD7E9CF8E99D2CDB34C3ECB12A643EEF92974B10A546B2`; summary `.../v57_all_branch_geometry_mapping_refine_v1/summary.json` SHA256 `D3E019EF1C9739CAEDBD09C601A4C8DBB2C4366C1C2E9067502644A1823FF72C`.
- Level 3 corrected code `audit_all_branch_geometry_highrisk_refine_v2.py` SHA256 `0AB4EC5B669DF561D3A3E77EE8DCFA82636C3CAC15441C2D0F3D6A8A81373801`; summary `.../v57_all_branch_geometry_highrisk_refine_v2/summary.json` SHA256 `D5041A9A45AB0D215974C02A66319A53F6C138C3ED7D1D4EDFD197D1953A1F16`.

## Validation status and next step

These results are empirical, sampled geometric interpolation errors and show a decreasing error trend across the three levels. They are not rigorous continuous error bounds and do not close wavefront/PSF sampling, core incoherent addition, pixel-area integration, W90 freezing, fixed extraction, detector edge energy or FWHM. Continue with geometric risk points and then branch-stream full-response calibration/holdout; do not use this geometry audit alone as PASS.
