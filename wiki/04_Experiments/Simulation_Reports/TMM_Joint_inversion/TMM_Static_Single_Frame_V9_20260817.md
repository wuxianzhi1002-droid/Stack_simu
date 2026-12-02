---
type: experiment
status: draft
created: 2026-08-18
updated: 2026-08-21
sources:
  - ../../../../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py
  - ../../../../work/02_analysis_code/tmm_joint_inversion_v9.py
  - ../../../../work/04_results_and_datasets/static_stackrt_v9_20260817_175345/
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260817_182044/
  - ../../../../work/04_results_and_datasets/v8_v9_result_comparison_20260818/
  - ../../../../work/04_results_and_datasets/static_stackrt_v9_20260819_121305/
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_122421/analysis_report.md
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_133311/analysis_report.md
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_142454/analysis_report.md
tags:
  - experiment
  - stackrt
  - tmm
  - inversion
  - static-spectrum
  - v9
---

# v9 单帧静态六参数反演与后续修复链

## 一句话结论

`v9` 仍应视为“长腔/校正轴/参数口径”的诊断线，而不是正式精度基线；`2026-08-19` 的三轮 follow-up 说明同一套 `v9` 思路可以从明显失配修到基本收敛，但数据集中的 Air 腔长口径和最终应采纳的参考结果还需要人工确认。

## 背景

`2026-08-18` 首轮知识回流的核心结论是：

1. `v9` 不是简单的 `v8` rerun，而是围绕更长 Air 腔、可见校正轴和参考归一化重构的单帧静态反演线。
2. clean 基线可以闭环，但 `absolute_accuracy_medium/high` 与 `combined_medium/high` 暴露出长腔对校正后波长残差极敏感。
3. `v8` 与 `v9` 不能按“只改一个变量”的版本关系读取，更合理的读法是：
   - `v8` 用于看 `L_theta / P_fixed / P_theta_MAP` 的参数化差异。
   - `v9` 用于看长腔下校正轴残差、参考归一化和角度退化会被放大到什么程度。

本轮新增的 `2026-08-19` 来源不是一条新实验线，而是同一 `v9` 方向上的连续修复/调参链：

1. `static_stackrt_v9_20260819_121305/`
2. `tmm_joint_inversion_v9_20260819_122421/analysis_report.md`
3. `tmm_joint_inversion_v9_20260819_133311/analysis_report.md`
4. `tmm_joint_inversion_v9_20260819_142454/analysis_report.md`

## 2026-08-18 正式 v9 口径

### 关键事实

- `tmm_joint_inversion_v9_20260817_182044/` 共处理 `901` 条输入谱，成功 `873` 条，成功率约 `96.89%`。
- clean case 的 Air `MAE` 为 `0.236116 nm`，说明理想条件下仍能回到正确分支。
- 但 `absolute_accuracy_medium/high` 与 `combined_medium/high` 的 Air `MAE` 已上升到 `1800-3000 nm` 量级，表明长腔下校正后波长残差是主导风险。
- `v8_v9_result_comparison_20260818/` 继续支持一个旧判断：单帧近法向谱更稳定地约束的是 `P = L cos(theta_air)`，而不是独立恢复 `L + theta`。

### 适用口径

- 可以把这批结果当作“长腔 + 可见校正轴 + 参考归一化”条件下的结构性压力测试。
- 不能直接把它写成 `1 mm` 腔已经达到可用精度的结论。

## 2026-08-19 follow-up 修复链

### 新数据集 manifest 暴露了一个口径冲突

`static_stackrt_v9_20260819_121305/simulation_manifest.json` 记录：

- 数据集数：`301`
- clean 重复：`1`
- 非 clean 重复：`10`
- 采样：局部 `0.02 nm`，全局 `0.04 nm`
- `LAYERS` 中 Air 项为 `100.0`

这和 `2026-08-18` 页面对 `v9` 的“`1000 um` 长腔”描述并不完全一致。本轮先把它记为必须显式确认的口径问题：

- 可能是 `2026-08-19` 这批数据集已经回到 `100 um`
- 也可能是 manifest 的字段单位、页面描述或脚本语义存在偏差

在这个问题澄清前，不应把 `2026-08-19` 的结果直接并入“正式长腔基线”。

### 第一轮：`122421` 明显失真

`tmm_joint_inversion_v9_20260819_122421/analysis_report.md` 的特征非常集中：

- `301` 条输入谱，仅成功 `261` 条
- clean 的 Air `MAE = 896850 nm`
- 多数 case 的 Air `MAE` 都在 `~898000-902000 nm`
- `boundary_hit_rate = 1`
- 四层膜 `film_mae_nm_mean` 长期停在 `7.7-8.6 nm`

这更像“合同/单位/排序口径出错”而不是单纯噪声变大。它适合作为诊断证据，不适合作为任何基线。

### 第二轮：`133311` 部分修回，但仍不稳定

`tmm_joint_inversion_v9_20260819_133311/analysis_report.md` 相比 `122421` 有明显改善：

- clean Air `MAE` 从 `896850 nm` 降到 `327.027 nm`
- `absolute_accuracy_*` 降到 `8-82 nm` 区间
- `combined_*` 降到 `21-45 nm` 区间

但它仍不够稳定：

- `angle_low/high`、`axis_offset_high`、`axis_scale_high`、`thermal_drift_medium` 等 case 成功率仍只有 `0.2-0.5`
- clean case 仍偏离 `327.027 nm`
- 多个 case 仍伴随较高 boundary 命中或大条件数

这说明主问题已经从“彻底失真”变成“口径大致正确但实现仍不稳”。

### 第三轮：`142454` 基本收敛，但代价和边界仍明显

`tmm_joint_inversion_v9_20260819_142454/analysis_report.md` 是目前这条修复链里最可信的一轮：

- clean Air `MAE = 0.000976 nm`
- `absolute_accuracy_low/medium/high` 的 Air `MAE` 分别约为 `7.65 / 21.25 / 32.24 nm`
- `combined_low/medium/high` 的 Air `MAE` 分别约为 `12.11 / 21.29 / 28.41 nm`
- `angle_high` 的 Air `MAE` 已降到 `0.48 nm`
- `axis_offset/axis_scale/thermal_drift` 多数 case 回到 `1e-3 - 1e-2 nm` 或更低

但这轮还不能直接当最终生产口径：

- `angle_*`、`axis_*`、`material_*`、`thermal_*` 的单次运行时间普遍升到 `100-170 s`
- `detector_medium/high`、`source_power_high`、`combined_*` 仍是多 nm 到几十 nm 的误差源
- `combined_*` 与 `absolute_accuracy_*` 仍说明波长残差建模没有真正退出主舞台

更准确的定位是：`142454` 证明这条实现链能修回正确分支，但还没有把“快、稳、可验收”同时做到。

## 当前口径

### 可以确定的事实

- `2026-08-19` 不是新课题，而是 `v9` 同一路线上的三轮修复链。
- 这三轮结果按时间顺序呈现出清晰的“失真 -> 部分修复 -> 基本收敛”轨迹。
- 当前最值得保留的是 `142454` 相对于前两轮的改进幅度，而不是把三轮结果混成一个平均结论。

### 仍不应越界的结论

- 不能把 `122421` 或 `133311` 视为正式基线。
- 不能在 Air 腔长口径未确认前，把 `2026-08-19` 整批结果直接宣传为“`1 mm` 长腔 v9 已修复”。
- 不能因为 `142454` 的 clean/axis case 已恢复，就忽略 `combined`、`absolute_accuracy` 和长运行时的剩余风险。

## 待验证问题

- `static_stackrt_v9_20260819_121305/simulation_manifest.json` 中 Air=`100.0` 与此前“`1000 um` 长腔”叙述是否属于单位/字段差异，还是这轮数据集确实回到了 `100 um`？
- `tmm_joint_inversion_v9_20260819_122421/` 的 `~9e5 nm` Air 偏差是否应明确归档为合同/单位错误样例，而不是继续与后两轮并列讨论？
- `tmm_joint_inversion_v9_20260819_142454/` 是否应作为新的 `v9` 参考口径，还是仍需附带脚本 hash、完整配置 JSON 与环境快照后才允许升级为“正式参考结果”？
- 长腔 `v9` 后续是否直接转向 `P_fixed / P_theta_MAP` 或带强先验的 `P + angle` 口径，而不是继续自由联合拟合 `L + theta`？
- 波长残差是否要正式提升为低维 nuisance 参数，而不是继续让腔长和膜厚吸收这类失配？

## 来源路径

- `../../../../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py`
- `../../../../work/02_analysis_code/tmm_joint_inversion_v9.py`
- `../../../../work/04_results_and_datasets/static_stackrt_v9_20260817_175345/`
- `../../../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260817_182044/`
- `../../../../work/04_results_and_datasets/v8_v9_result_comparison_20260818/`
- `../../../../work/04_results_and_datasets/static_stackrt_v9_20260819_121305/`
- `../../../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_122421/analysis_report.md`
- `../../../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_133311/analysis_report.md`
- `../../../../work/04_results_and_datasets/tmm_joint_inversion_v9_20260819_142454/analysis_report.md`
