---
type: experiment
status: reviewed
created: 2026-09-05
updated: 2026-09-05
sources:
  - ../../../../work/02_analysis_code/gpu_acc/v13_optimizer/
  - ../../../../work/02_analysis_code/gpu_acc/v14_stage1/
  - ../../../../work/02_analysis_code/gpu_acc/v15_optimizer/
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v13_axis_offset_gpu_job1546139_20260904/results/v13_map_axis_offset_nm_summary.md
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v13_axis_scale_gpu_job1546140_20260904/results/v13_map_axis_scale_ppm_summary.md
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v13_source_center_gpu_job1546141_20260904/results/v13_map_source_center_drift_nm_summary.md
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v13_multiframe_gpu_job1546142_20260904/results/v13_multiframe_summary.md
  - ../../../../work/04_results_and_datasets/tmm_band_sensitivity_v14_stage1_220_580_to_200_800_20260904/v14_stage1_analysis.md
  - ../../../../work/04_results_and_datasets/v15_eq99x_stage1_stage3_analysis_20260905_1325/v15_eq99x_stage1_stage3_analysis_zh.md
tags:
  - V13
  - V14
  - V15
  - GPU
  - nuisance-MAP
  - multi-frame
  - multi-angle
  - bandwidth
  - EQ-99X
---

# TMM Joint Inversion V13–V15：nuisance、宽波段与双角度进展

## 一句话结论

V13 证明三类单 nuisance MAP 与 16 帧联合反演均可稳定运行；V14/V15 的配对实验一致支持将默认波段从 220–580 nm 拓宽到 200–800 nm。V15 的 0°/0.2° 双角度提高了局部可辨识性，但尚未转化为总体 Air 精度收益，因此多角度当前应作为抗轴偏移/热漂移专项方案，而不是默认精度方案。

## V13：单 nuisance MAP 与多帧

三项 220–580 nm、typical-only、固定测量角 `sigma=0.001 deg` 的任务均为 `100/100 PASS`，且无边界命中：

| nuisance | Air abs mean / nm | film MAE mean / nm | nuisance abs mean |
|---|---:|---:|---:|
| axis offset / nm | 0.487366 | 0.433787 | 0.000278723 |
| axis scale / ppm | 0.480227 | 0.408256 | 1.51932 |
| source center drift / nm | 0.530261 | 0.448469 | 0.000831489 |

16 帧对比中，平均谱和联合拟合把 film MAE mean 从单帧 `0.0556693 nm` 降至约 `0.0302 nm`；联合拟合的 `sigma_min` 从约 `6.36` 升至 `25.45`。但 Air 改善较小（`0.155073 -> 0.142172 nm`），说明新增帧主要改善局部条件与膜层稳定性。

## V14/V15 Stage 1：波段拓宽

V14 仪器代理与 V15 EQ-99X 光源代理给出一致排序：200–800 nm 在 Air、膜层误差和边界率上最好。V15 中从 220–580 拓宽到 200–800 nm：

- Air 绝对误差均值：`0.532755 -> 0.354978 nm`，下降 `33.37%`。
- 薄膜 MAE：`0.553033 -> 0.407435 nm`，下降 `26.33%`。
- 边界命中率：`2% -> 0%`。
- `sigma_min(Jw)` 增加 `10.47%`，但单位采样点信息密度仍以 220–580 nm 最高。

因此“200–800 最优”是总信息量、参数误差和边界率共同支持的结论，不应只由未归一化 Fisher 指标得出。V14/V15 使用的光源、QE 与探测器曲线仍是仪器链代理，不能宣称为实测硬件闭环。

## V15 Stage 3：双角度

固定角度为 0° 与 0.2°，Angle 不拟合。双角度相对同组单角度：

- 220–580 nm：`sigma_min` 增加 `52.61%`，条件数下降 `11.84%`；Air 误差反而增加 `7.27%`，film MAE 增加 `7.57%`。
- 200–800 nm：`sigma_min` 增加 `51.63%`，条件数下降 `11.45%`；Air 误差增加 `8.87%`，film MAE仅下降 `0.23%`。
- 双角度对 `axis_offset` 与 `thermal_drift` 最有价值；对原本误差很小的 angle/source/material/detector 类，引入约 `0.05–0.10 nm` 的 Air 误差底噪。

结论是第二角度确实提供独立信息，但当前联合损失、残差权重与独立帧噪声尚未把信息增益转成总体精度收益。

## 适用边界

- Stage 1 与 Stage 3 单角度来自不同数据集，不能逐 realization 配对；单/双角度结论应以 Stage 3 同组比较为准。
- V13 nuisance 结果只覆盖 typical、220–580 nm 和单 nuisance，不代表 combined/out-of-spec 情况。
- V15 的 EQ-99X 数字化曲线覆盖 200–800 nm，但仍属于代理光谱；正式硬件结论需要实测光源、QE、探测器响应与协方差。

## 后续优先级

1. 默认候选波段采用 200–800 nm，同时保留 220–580 nm 作为高信息密度/历史基线。
2. 多角度先用于 `axis_offset` 与 `thermal_drift` 专项，并测试逐角度协方差归一化和残差权重。
3. 区分两角度共享 nuisance 与独立 nuisance，并做等总前向预算的单角度多起点对照。
4. 将 V13 单 nuisance 扩展到 combined 与 out-of-spec，确认 MAP 先验在复合偏差下是否仍稳定。

## 来源路径

- V13 三类 nuisance 与多帧结果：`../../../../work/04_results_and_datasets/tmm_joint_inversion_v13_*_20260904/results/`
- V14 波段分析：`../../../../work/04_results_and_datasets/tmm_band_sensitivity_v14_stage1_220_580_to_200_800_20260904/v14_stage1_analysis.md`
- V15 联合分析：`../../../../work/04_results_and_datasets/v15_eq99x_stage1_stage3_analysis_20260905_1325/v15_eq99x_stage1_stage3_analysis_zh.md`
- V15 完整结果与审计：`../../../../work/04_results_and_datasets/v15_eq99x_remote_collected/`

## 2026-09-06 后续修正

本页的 0°/0.2° 属于 V15 历史边界实验，不再作为当前实验建议。V16 已排除 0°，在非零候选集合中重新优化并完成正式仿真。最新口径与结论见 [[TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]]。
