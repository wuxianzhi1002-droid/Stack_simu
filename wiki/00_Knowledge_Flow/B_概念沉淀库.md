---
type: project
status: draft
created: 2026-07-04
updated: 2026-08-08
sources:
  - ../../work/
tags:
  - knowledge_flow
  - concepts
---

# B 概念沉淀库

## 一句话结论

本页汇总已经从原始资料中抽象出来的项目事实、理论概念、参数口径、实验结论和待验证假设。

## 当前沉淀入口

- 项目主线：[[01_Projects/STACK_simu]]
- 项目上下文：[[01_Projects/STACK_simu_project_context]]
- 材料参考：[[02_Literature/Materials/Material_References]]
- 谱域干涉与 FFT 腔长解算：[[03_Methods/Signal_Processing/sdi_principle]]
- Lumerical 参数设置：[[03_Methods/Simulation/Simulation_Parameters_Guide]]
- 倾斜入射相关记录：[[03_Methods/Oblique_Incidence/oblique_incidence_prompt]]
- 仿真与训练结果沉淀：`04_Experiments/`

## 沉淀标准

一条知识进入本层时，至少应包含：

- 来源路径或来源页面。
- 适用条件，例如材料体系、波长范围、模型假设、训练数据规模。
- 结论类型：事实、推断、建议或待验证问题。
- 与后续方法或输出的连接。

## 待复盘问题

- 哪些实验结论已经足够稳定，可以从 `04_Experiments/` 提炼到 `03_Methods/`。
- 哪些评审问题应从 `06_Issues/` 提炼为项目设计约束或验收 Gate。

## 2026-08-08 v7 概念沉淀

- [[../03_Methods/Simulation/physical_spectral_noise_pipeline_v7|物理光谱噪声链]]：区分源漂移、真实波长映射、ILS、探测器和参考。
- [[../04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Physical_Noise_Pipeline_v7_20260808|结果证据]]：主导问题是 ILS 和波长标定缺项。
- 正式批量固定膜厚和角度，不能把零误差解释为联合反演精度。
