# 复现说明：验证 B（`_v1–_v4`）与外置五路 FTS（`_v2`）全工况误差矩阵 Excel 导出

## 1. 运行环境与依赖
- 操作系统：Windows
- Python 版本：Anaconda Python `3.12.4`
- 核心依赖：`openpyxl==3.1.2`、`pandas==2.2.2`、`numpy`

## 2. 执行命令
在仓库根目录 `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu` 执行：
```powershell
python work/02_analysis_code/sparse_wavelength_error_matrix_export_20261215_v1/export_error_matrix_workbook.py
```

## 3. 只读输入来源（零改动冻结输入）
脚本读取以下 5 套已封存仿真数据（共 `30` 项只读文件，全部记录于 `frozen_input_hashes.json` 并执行运行前后 SHA-256 一致性校验）：
- 参考旧模板（只读结构参考）：`work/04_results_and_datasets/tmm_joint_inversion_lockin_v6_20260721_164459/noise_and_fit_error_matrix_5.xlsx`
- 外置五路 FTS `_v2`：`work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/`（`stage2_all_cases.csv`、`stage2_summary.json`）
- 验证 B `_v1`：`work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/`（`m3_mc_all_cases.csv`、`m3_mc_summary.json`、`m2_thermal_drift_bias.json`）
- 验证 B `_v2`：`work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/`（`m3_8p_mc_all_cases.csv`、`m3_8p_mc_summary.json`、`m2_dz_arm_ablation.csv`、`m2_consistency_and_ablation.json`、`m4_8p_multicavity_cases.csv`、`m4_8p_multicavity_summary.json`）
- 验证 B `_v3`：`work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/`（`m1_h1_mc_cases.csv`、`m1_h1_pareto_summary.json`、`m2_tolerance_all_cases.csv`、`m2_tolerance_summary.json`、`m3_h2_mc_cases.csv`、`m3_h2_rin_speckle_summary.json`、`m3_mmf_speckle_modes.csv`、`m4_nuv300_cases.csv`、`m4_hardware_decision_matrix.csv`、`m4_hardware_decision_matrix.json`）
- 验证 B `_v4`：`work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/`（`m1_blind_all_cases.csv`、`m1_blind_summary.json`、`m2_pzt_hysteresis_creep_cases.csv`、`m2_pzt_hysteresis_creep_summary.json`、`m3_b2_relay_comparison.csv`、`m3_b1_diffraction_gap.csv`、`m3_b1_ghost_tilt.csv`、`m3_optiland_schemeB_summary.json`）

## 4. 关键参数与统计口径
- **随机种子**：纯确定性统计汇总与校验，无随机抽样。
- **严苛七参限值**：`[1.0 nm, 0.002 deg, 0.002 deg, 0.5 nm, 0.5 nm, 0.5 nm, 0.5 nm]`（严格 `<`，无跳纹 `|ΔL0| <= 100 nm`，无膜厚触边 `<= 0.05 nm`）。
- **仅几何达标限值**：`(|ΔL0| < 1.0 nm) AND (max(|Δβ_x|, |Δβ_y|) < 0.002 deg) AND (not fringe_skip)`。
- **Wilson 95% 置信区间**：`z = 1.959963984540054`。
- **FTS `_v2` 严格重算口径**：按 2026-12-09 修订规范，从 `stage2_all_cases.csv`（`reference == 'theta_opt'`）以新严苛限值重算 `OLS/WLS` 七参归一化最大分歧与 `strict_joint_accept`。

## 5. 输出产物与验证状态
- 主输出工作簿：`work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/VerificationB_and_FTS_Noise_Error_Matrix_20261215_v1.xlsx`
- 冻结输入指纹：`work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/frozen_input_hashes.json`
- 产物封存清单：`work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/manifest_sha256.json`
- **验证等级**：数据工程汇总与一致性校验 **L1/L2**（自动回读 `.xlsx` 核查零 `NaN`/`Inf`/错误值、与原封存 summary JSON 误差 `< 1e-9`、全部冻结输入运行前后 SHA-256 一致；底层物理数据本身仍保持原仿真赋予的 L2 数值验证边界）。
