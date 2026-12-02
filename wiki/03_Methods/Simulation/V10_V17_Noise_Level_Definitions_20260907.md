---
type: method
status: reviewed
created: 2026-09-07
updated: 2026-09-08
sources:
  - ../../../work/04_results_and_datasets/v18_combined_in_spec_50_gpu_job1566102_20260907/results/v18_combined_in_spec_results.json
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/main_v10.py
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/main_v15.py
  - ../../../work/04_results_and_datasets/static_stackrt_v17_joint_calibration_angle_50pairs_20260907_010532/simulation_manifest.json
  - ../../CURRENT_SIMULATION_TASK.md
tags:
  - noise-levels
  - V10
  - V17
  - V18
  - wavelength-calibration
  - error-budget
---

# V10–V18 仿真误差等级定义

## 一句话结论

V10–V18 沿用同一套四档误差上限。已完成的 V17 使用 `combined typical`；自 2026-09-07 起，后续新仿真默认使用 `in_spec`，组合场景默认 `combined_in_spec`，除非特别说明才运行 typical。`absolute_accuracy` 对应高阶波长标定残差 `calibration_residual_max_nm`，不等同于常数轴偏移 `axis_offset_max_nm`。

## 适用范围

本页用于 V10–V18 的数据生成和结果解释。文件名保留 `V10_V17` 只是为避免破坏既有链接。旧页 `V9_Noise_Level_Selection_Basis_20260818` 记录的是 V9 历史配置，其 low/medium/high 数值不能代入当前 V17。

四档工程语义：

- `typical`：常规运行的代表性水平；
- `in_spec`：仍在产品规格内，但明显劣于 typical；
- `spec_limit`：单项设置接近规格边界；
- `out_of_spec_stress`：超规格压力测试，不代表正常运行精度。

## 配置上限

下表数值是每个误差项的目标上限，不是所有 realization 都固定取该值。

| 配置键 | 单位/含义 | typical | in_spec | spec_limit | out_of_spec_stress |
|---|---|---:|---:|---:|---:|
| `n_real_sigma_rel` | 材料折射率实部相对扰动 | 0.0002 | 0.0005 | 0.002 | 0.005 |
| `k_sigma_rel` | 材料消光系数相对扰动 | 0.005 | 0.010 | 0.050 | 0.100 |
| `angle_max_deg` | 旧内核角度扰动上限，deg | 0.002 | 0.010 | 0.050 | 0.100 |
| `source_center_drift_max_nm` | 光源中心漂移上限，nm | 0.005 | 0.020 | 0.100 | 0.200 |
| `source_power_curve_peak_rel` | 光源谱形相对峰值 | 0.001 | 0.003 | 0.010 | 0.050 |
| `axis_offset_max_nm` | 波长轴常数偏移上限，nm | 0.001 | 0.003 | 0.006 | 0.020 |
| `axis_scale_max_ppm` | 波长轴线性尺度误差，ppm | 5 | 10 | 30 | 60 |
| `thermal_drift_max_nm` | 波长轴热漂移上限，nm | 0.001 | 0.003 | 0.006 | 0.020 |
| `calibration_residual_max_nm` | 高阶绝对波长标定残差峰值，nm | 0.0075 | 0.018 | 0.035 | 0.060 |
| `detector_noise_multiplier` | 探测器噪声倍率 | 1.0 | 1.5 | 2.0 | 3.0 |

## realization 幅值抽样

每个非 clean realization 从对应区间均匀抽取上限系数：

| 等级 | 上限系数区间 |
|---|---:|
| typical | 0.70–1.00 |
| in_spec | 0.80–1.00 |
| spec_limit | 0.90–1.00 |
| out_of_spec_stress | 0.90–1.00 |

带方向的误差在抽取幅值后随机取正负号；曲线峰值和噪声倍率使用正幅值。

| 误差项 | typical | in_spec | spec_limit | out_of_spec_stress |
|---|---:|---:|---:|---:|
| 材料 n 相对幅值 | 0.00014–0.00020 | 0.00040–0.00050 | 0.0018–0.0020 | 0.0045–0.0050 |
| 材料 k 相对幅值 | 0.0035–0.0050 | 0.008–0.010 | 0.045–0.050 | 0.090–0.100 |
| 光源中心漂移绝对值，nm | 0.0035–0.0050 | 0.016–0.020 | 0.090–0.100 | 0.180–0.200 |
| 光源谱形相对峰值 | 0.0007–0.0010 | 0.0024–0.0030 | 0.009–0.010 | 0.045–0.050 |
| 波长轴常数偏移绝对值，nm | 0.0007–0.0010 | 0.0024–0.0030 | 0.0054–0.0060 | 0.018–0.020 |
| 波长轴尺度误差绝对值，ppm | 3.5–5.0 | 8–10 | 27–30 | 54–60 |
| 热漂移绝对值，nm | 0.0007–0.0010 | 0.0024–0.0030 | 0.0054–0.0060 | 0.018–0.020 |
| 高阶标定残差峰值，nm | 0.00525–0.00750 | 0.0144–0.0180 | 0.0315–0.0350 | 0.054–0.060 |
| 探测器噪声倍率 | 0.70–1.00 | 1.20–1.50 | 1.80–2.00 | 2.70–3.00 |

## 波长准确度口径

波长轴总误差由常数轴偏移、线性尺度误差、整体热漂移和高阶平滑标定残差组成。`absolute_accuracy` 在代码中只映射为 `calibration_residual_max_nm`，描述无法由简单 offset/scale 校正吸收的残余误差；它不是光谱分辨率，也不是波长轴总误差。

在当前 200–600 nm 波段，按四项上限简单相加得到保守三角界：

| 等级 | offset | scale 边缘项 | thermal | 高阶残差 | 总三角界 |
|---|---:|---:|---:|---:|---:|
| typical | 0.001 | 0.001 | 0.001 | 0.0075 | 0.0105 nm |
| in_spec | 0.003 | 0.002 | 0.003 | 0.018 | 0.026 nm |
| spec_limit | 0.006 | 0.006 | 0.006 | 0.035 | 0.053 nm |
| out_of_spec_stress | 0.020 | 0.012 | 0.020 | 0.060 | 0.112 nm |

三角界是最保守的同向叠加，不等于随机 realization 的实际峰值。`wavelength_accuracy_spec_nm = 0.05 nm` 是总轴误差验收阈值；因此 `spec_limit` 表示单项接近规格边界，不保证四项最坏同向叠加仍小于 0.05 nm。

## 当前 V17 独立测角口径

当前 V17 不使用表中的 `angle_max_deg` 作为反演角度不确定度：

- 真实角度在 0.1°–0.2° 内采样；
- baseline 独立测角标准不确定度为 0.01°；
- reduced 独立测角标准不确定度为 0.001°；
- 反演固定使用测量角，不拟合 Angle，不使用 Angle MAP；
- 旧内核角度扰动只保留为 audit 字段，不得和独立测角 σ 混用。

## 后续默认等级

- 后续新仿真默认使用 `in_spec`；不再默认运行 typical。
- 未单独指定噪声因素时，组合场景默认使用 `combined_in_spec`。
- `in_spec` 的高阶标定残差上限为 0.018 nm；若明确执行 0.1× 消融，则为 0.0018 nm。
- 独立测角 baseline σ 暂保持 0.01°，不会因切换到 in_spec 自动改变。
- 已完成的 typical 数据与未来 in_spec 数据必须分开统计。

## 已完成的 V17 reduced typical 场景

V17 job `1561991` 只对 `combined typical` 同时进行两项 0.1× 缩减：

| 项目 | baseline | reduced |
|---|---:|---:|
| 高阶标定残差上限 | 0.0075 nm | 0.00075 nm |
| 独立测角 σ | 0.01° | 0.001° |

轴偏移、轴尺度和热漂移仍保持 typical 上限，不能把该场景解释为“所有波长轴误差均缩小到 0.1×”。


## 已完成的 V18 combined in_spec

V18 job `1566102` 已完成 50 例：EQ-99X、200–600 nm、固定测量角 σ=0.01°、五参数、`combined_in_spec` 幅值 0.80–1.00，50/50 closure PASS。calibration residual、axis offset、axis scale、thermal drift 上限为 0.018 nm、0.003 nm、10 ppm、0.003 nm。不得与 V17 combined typical 合并。

## 使用规则

- 报告误差等级时同时写出配置上限和 realization 抽样区间。
- 不同等级不得合并求均值；已完成 V17 结果统计 combined typical，后续新仿真默认统计 combined in_spec。
- `absolute_accuracy`、`axis_offset`、`axis_scale` 和 `thermal_drift` 必须分项记录。
- 比较消融结果时使用相同 realization/seed 配对。
- 引用 V17 时以 [[CURRENT_SIMULATION_TASK|当前仿真任务唯一摘要]] 为最新决策入口。

## 来源路径

- `work/01_simulation_models/01_Lumerical_Workflow/main_v10.py`：四档 `NOISE_LEVELS`、幅值抽样和波长轴误差定义。
- `work/01_simulation_models/01_Lumerical_Workflow/main_v15.py`：V17 使用的 EQ-99X 与独立测角数据生成入口。
- `work/04_results_and_datasets/static_stackrt_v17_joint_calibration_angle_50pairs_20260907_010532/simulation_manifest.json`：当前 reduced typical 的实际配置。
- `wiki/CURRENT_SIMULATION_TASK.md`：当前任务决策和执行状态。
