---
type: index
status: draft
created: 2026-07-03
updated: 2026-11-18
sources:
  - ../work/
tags:
  - index
---

# STACK_simu 知识库

这是当前仓库的 Obsidian 知识层。原始代码、数据、仿真工程和结果目录保留在 `../work/`，`wiki/` 只负责沉淀索引、结论、方法页和问题页。

## 入口

- [[00_Knowledge_Flow/README]]：知识沉淀流程与页面分工
- [[sources]]：`work/` 重要来源路径登记
- [[log]]：知识库维护日志
- [[05_CodeNotes/STACK_simu_code_map]]：代码和结果目录地图
- [[05_CodeNotes/Analysis_Code_Function_Index]]：analysis_code完整逐文件功能索引；包含当前空间/TMM/GPU/网页主线与历史源码，新增代码同步维护。
- [[05_CodeNotes/STACK_simu_GPU_Acceleration_New_Chat_Runbook]]：新对话 GPU 上手指南；说明 V18 模块依赖、CuPy 架构合同、Paratera/Slurm smoke-to-production 流程、结果回收与验收门槛。
- [[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]]：V1–V18 配置、实际入口和当前 V18 基线总览
- [[06_Issues/open_questions]]：待人工确认的问题

## 当前重点阅读顺序

- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V8_20260812]]：v8 单帧静态六参数反演，定位为参数化与口径诊断页
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V9_20260817]]：v9 长腔单帧反演及 2026-08-19 follow-up 修复链
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826]]：固定中心拟合波段宽度对比，说明低 RMSE 不等于更准的参数
- [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]]：V10 的 GPU 迁移边界、阶段进展与当前阻塞

## 目录说明

- `00_Knowledge_Flow/`：索引、方法沉淀与输出回流
- `01_Projects/`：项目级背景和研究路线
- `02_Literature/`：外部资料与文献摘要
- `03_Methods/`：算法、仿真和测量建模方法
- `04_Experiments/`：实验与仿真结果知识页
- `05_CodeNotes/`：代码入口、脚本职责和数据结构备注
- `06_Issues/`：冲突、风险和待确认事项

## 近期增量

### 2026-08-08 v7 物理噪声链

- [[03_Methods/Simulation/physical_spectral_noise_pipeline_v7]]
- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Physical_Noise_Pipeline_v7_20260808]]

### 2026-08-12 v8 单帧静态反演

- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V8_20260812]]

### 2026-08-18 至 2026-08-21 v9 长腔与 follow-up

- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Static_Single_Frame_V9_20260817]]
- [[03_Methods/Simulation/V9_Noise_Level_Selection_Basis_20260818]]
- [[03_Methods/Simulation/Spectrometer_Resolution_Accuracy_Comparison_20260818]]

### 2026-08-26 带宽与 V10 迁移入口

- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Fit_Bandwidth_Comparison_V9_20260826]]
- [[03_Methods/Simulation/V10_GPU_Acceleration_Requirements_20260826]]

### 2026-08-30 本轮整理

- 修复 `index`、`sources`、`log`、`D_输出成果索引`、`STACK_simu_code_map`、`open_questions` 的近期乱码段落
- 将 `gpu_acc` 的 Phase 2-6 进展补入 V10 方法页与来源索引
- 复核 wiki 本地图片引用，显式失效 `0`

### 2026-09-05 V13–V15 进展

- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V13_V15_Progress_20260905]]
- V13：单 nuisance MAP 与 16 帧联合反演
- V14/V15：200–800 nm 在总误差与边界率上优于 220–580 nm
- V15：双角度提高可辨识性，但尚未改善总体 Air 精度

### 2026-09-06 V16 非零角度与波段信息

- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]]
- [[01_Projects/Chat_Logs/gpu_simulation_development_state_v16_20260906]]
- 非零双角 0.02°/0.20° 提高可辨识性，但尚未改善总体 Air 精度。
- 等带宽信息分析表明 200–500 nm 明显优于 600–800 nm；结论仍受材料与仪器代理模型可信度限制。

### 2026-09-06 V17 200–600 nm 单角度消融

- [[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V17_200_600_Single_Angle_Ablation_20260906]]：记录正式波段、0.1°–0.2° 单角度/0.01° 测角配置，以及 combined typical 单因素减弱实验。

### 2026-09-07 当前误差等级统一定义

- [[03_Methods/Simulation/V10_V17_Noise_Level_Definitions_20260907]]：V10–V17 的 typical、in_spec、spec_limit、out_of_spec_stress 配置上限、realization 抽样区间、波长准确度口径及当前 V17 reduced 设置。
- [[CURRENT_SIMULATION_TASK]]：**新对话唯一项目上下文入口**；汇总当前五参数目标、V18–V20 结论、0.1° 角度决策、自由空间 reference-flat 主方案、模型边界和下一步实验行动。

### 2026-09-08 V1–V18 配置总览与 V18 基线

- [[03_Methods/Simulation/TMM_StackRT_V1_V18_Configuration_Overview_20260908]]：统一版本配置、代码入口和历史缺口。
- V18：EQ-99X、200–600 nm、combined_in_spec、固定测量角 σ=0.01°、50 realizations，50/50 closure PASS。


### 2026-10-26 默认倾角 M0 DE60 收敛检查

- [[04_Experiments/OAP_Tilt_DE60_Convergence_20261026]]：同一GH5观测和两个新起点的DE上限从40提高到60；两seed仍未满足DE收敛判据，局部拟合成功不等于全局收敛。
- [[01_Projects/OAP_Tilt_DE60_TASK_STATE]]：该follow-up的完成状态、输入哈希、云端回执和本地复现路径。

## 2026-11-18 阶梯光栅光谱仪方法冻结

- [[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FROZEN_METHOD_REPORT_20261118]]：五纤200–600nm双臂参考模型冻结；有限几何2px通过，红端0.0501–0.0530nm未达0.04nm。
- [[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/index]]：报告、代码、数据、静态/三维交互图及哈希入口。
- [[03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118]]：源分母、原生传播、包络/固定CCD、线宽与收敛审查方法。
- 已归档，不作为当前活跃仿真恢复入口。
