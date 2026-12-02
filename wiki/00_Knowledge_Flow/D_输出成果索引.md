---
type: project
status: draft
created: 2026-07-04
updated: 2026-11-18
sources:
  - ../../work/04_results_and_datasets/
tags:
  - knowledge_flow
  - outputs
---

# D 输出成果索引

## 一句话结论

`wiki/` 只保存输出的知识页入口，原始 NPZ、CSV、PNG、manifest 和批量结果目录仍保留在 `../../work/04_results_and_datasets/`。

## 当前主要结果入口

- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Physical_Noise_Pipeline_v7_20260808]]：v7 物理噪声链正式结果
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V8_20260812]]：v8 单帧静态六参数反演与 `L/P/MAP` 对比
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V9_20260817]]：v9 长腔单帧反演与 2026-08-19 follow-up 修复链
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826]]：固定中心拟合波段宽度对比
- [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]]：V10 GPU 迁移阶段进展，结果以 `gpu_acc/cluster_runs/` 为准

## 输出分类

### 仿真与反演结果

- [[04_Experiments/Simulation_Reports/Root_Simulation_Report]]
- [[04_Experiments/Simulation_Reports/Lumerical_Workflow_Simulation_Report]]
- [[04_Experiments/Simulation_Reports/Dynamic_StackRT_TMM_Single_Spectrum_20260713]]
- [[04_Experiments/Simulation_Reports/Height_Modulated_Lockin_Joint_Inversion_Progress_20260714]]
- [[TMM_Joint_Inversion_Lockin_v3_20260715]]

### ML 结果

- `04_Experiments/ML_Runs/`
- [[04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v2_20260704_180311]]
- [[04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v3_20260706_160929]]
- [[04_Experiments/ML_Runs/residual_mlp_simple_pca_label_uncertainty_v4_20260707_011244]]

### 方法与评审辅助产物

- [[01_Projects/Lumerical_Automation_Summary]]
- [[06_Issues/GPT_Reviews/最终方案]]
- [[01_Projects/Thesis_Plan/GPT评审参考]]

## 2026-08-26 V9 固定中心拟合波段宽度对比

- 来源目录：`../../work/04_results_and_datasets/static_stackrt_v9_20260826_111637/`
- 反演报告：`../../work/04_results_and_datasets/tmm_fit_bandwidth_comparison_v9_20260826_122414/`
- 结论口径：
  - `Air=100.0`，不是 8 月 17 日那条 `1 mm` 长腔 v9 主线
  - 窄窗口可以降低局部光谱 RMSE，但不能同时改善 Air 与 film MAE
  - `absolute_accuracy_low` 下相对更平衡的是 `200-240 nm` 一带，但仍不是“窄带优于全带”的充分证据

## 2026-08-30 V10 GPU 迁移阶段进展

- `Phase 4`：单 NPZ 严格端点等价仍失败，说明 GPU 数值核已闭环，但优化终点仍受 Air-Angle 平坦谷影响
- `Phase 5`：首批 10 个 NPZ 全部通过同参数 CPU/GPU 严格闭环，局部优化吞吐显著提升
- `Phase 6`：401 个 NPZ 全量跑完，`380/401` 成功，`21/401` 为 formal non-convergence，结果被记录为科学/优化问题而非 GPU 内核错误

## 输出沉淀规则

- 原始输出只留在 `work/`
- 进入知识层时，必须补来源路径、关键参数口径、主要结论和适用边界
- 若结果页引用的 `work/` 目录已缺失，只保留知识页存档，不伪装成活跃来源

## 2026-09-05 V13–V15 结果入口

- 综合知识页：[[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]]
- V13：三类 nuisance MAP 均 100/100 PASS；16 帧联合主要改善膜层误差与局部条件
- V14/V15：200–800 nm 在 Air、film MAE、边界率和总信息量上占优
- V15 双角度：适合作为抗 `axis_offset` / `thermal_drift` 专项，不作为默认精度升级

## 2026-09-06 V16 结果入口

- 综合知识页：[[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]]
- 状态快照：[[01_Projects/Chat_Logs/gpu_simulation_development_state_v16_20260906]]
- Stage 3：0.02°/0.20° 非零双角；两个波段共 200 组、400 fits、400/400 closure。
- Stage 1C：100 个 V15 固定测量角 × 5 个等带宽窗口；200–500 nm 为当前代理链高信息区。

## 2026-09-08 V17–V18 单角度结果入口

- 统一配置：[[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]]。
- V17 typical：[[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]]。
- V18：`../../work/04_results_and_datasets/v18_combined_in_spec_50_gpu_job1566102_20260907/results/`，50/50 closure PASS。
- V17 combined_typical 与 V18 combined_in_spec 不得合并统计。

## 2026-11-18 五光纤阶梯光栅方法冻结

- [[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FROZEN_METHOD_REPORT_20261118]]：本轮方法、最终参数、负结果与验证边界。
- [[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FREEZE_MANIFEST_20261118]]：关键处方/实际代码/目录/图形的哈希快照。
- [[03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118]]：可复用方法。
- 原始NPZ/CSV/PNG/SVG/HTML保留`work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/`；有限几何与局部L2不等于全带0.04nm或真实仪器达标。
