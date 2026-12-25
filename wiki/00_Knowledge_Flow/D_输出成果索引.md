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


## 2026-12-23 可见近红外四层膜双路线筛选

- [1 s 墙时十通道光栅与八线激光的正式 L2 筛选](../04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261223_Report.md)收录 12 月 23 日新仿真的前置控制、正式阶段 B、舍入补验及独立验收。原始数据与代码版本为 `visnir_stage_b_screening_20261223_v2`。
- [12 月 22 日封存筛选及 12 月 23 日终审降级](../04_Experiments/VisNIR_Grating_vs_Eight_Laser_Screening_20261222_Historical_Assessment.md)收录前一自然日的仿真和当日降级结案。原始数据与代码版本为 `visnir_stage_b_screening_20261222_v1`。
- 阶段 A-v2 的原始独立校准报告仍见 [12 月 22 日校准及协议签字](../04_Experiments/VisNIR_ZeroUV_Tier0_V2_Signoff_20261222.md)。
- 两版原始证据索引及已登记的源码入口见 [来源总表](../sources.md)、[项目日志](../log.md) 和 [代码函数索引](../05_CodeNotes/Analysis_Code_Function_Index.md)。

## 历史仿真与评审入口

- 默认倾角的 60 代 DE 控制复用原 GH5 观测、仅标定输入、M0 模型与两个原种子。局部解和远程回收通过，两个 DE 仍耗尽预算。这一范围及复现见 [收敛检查](../04_Experiments/OAP_Tilt_DE60_Convergence_20261026.md#复现与文件) 与结果目录 `work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/` 的 `delivery_manifest.json`。
- Optiland 五纤 1 倍成像保留后级尺寸、位置与面型，88 级两种源模式的逐面审查发现出口棱镜、相机 OAP 与 CCD 局部不足。另一次 200 mm 尺寸、40% 接受目标的测试使用 f75/D25/off25 入口，前端达有限几何目标而后级失败。［[固定后级审查](../01_Projects/Optiland_Five_Fiber_M1_Fixed_Optics_Review_20261112/FINAL_REVIEW.md)］［[入口与后级审查](../01_Projects/Optiland_Five_Fiber_Entrance40_200mm_Review_20261112/FINAL_REVIEW.md)］
- 单 60° 棱镜五纤系统的尺寸因果解释提供来源和局部尺度关系，验证范围沿用原模型。[尺寸来源与因果关系](../01_Projects/Optiland_System_Size_Provenance_20261112/SIZE_CAUSALITY.md)。
- 三路线展示含 12 页横向 PDF，逐页渲染与目检记录覆盖原理、接受率、尺寸权衡、三个候选及来源。原仿真及归档结论由母线程横向审查给出。[展示与复现](../01_Projects/Optiland_Three_Routes_Review_20261114/Presentation_Report_20261116/Report.md)。
- 光谱 CNN CPU 检查以含 2,000 点的实际数据口径及测试拆分为准。[CPU 最终同字节摘要](../04_Experiments/ML_Runs/CNN_spectral_cnn_compare_quick_cpu_final.md)。
- 简单残差 MLP 的特征对照保留一份完整统计及输入白名单。[残差 MLP 同字节摘要](../04_Experiments/ML_Runs/residual_mlp_simple_20260629_173532.md)。
