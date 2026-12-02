---
type: experiment
status: draft
created: 2026-08-12
updated: 2026-08-15
sources:
  - ../../../../work/01_simulation_models/01_Lumerical_Workflow/main_v8.py
  - ../../../../work/01_simulation_models/01_Lumerical_Workflow/problem.txt
  - ../../../../work/01_simulation_models/01_Lumerical_Workflow/prompt.txt
  - ../../../../work/02_analysis_code/tmm_joint_inversion_v8.py
  - ../../../../work/02_analysis_code/tmm_compare_L_P_MAP.py
  - ../../../../work/04_results_and_datasets/static_stackrt_v8_20260811_142049/
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_lockin_v8_20260811_144205/
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_lockin_v8_20260812_094452/
  - ../../../../work/04_results_and_datasets/tmm_compare_L_P_MAP_v1_final_20260812_113857/
tags:
  - experiment
  - stackrt
  - tmm
  - inversion
  - static-spectrum
  - v8
---

# v8 单帧静态六参数反演与参数化对比

## 一句话结论

`v8` 聚焦 `Air + HSQ + PSS + SOC + TiO2 + Angle` 六参数单帧静态光谱反演，并比较 `L_theta / P_fixed / P_theta_MAP` 三种参数化。目前它更适合被视为“参数化与口径诊断页”，不宜直接升格为正式精度基线，因为 `fit.stride=5`、反演端缺 `ILS`、`theta_deg` 定义变化三项高优先级问题仍未关闭。

## 背景

这条线延续 [[TMM_Static_I_Only_Noise_Matrix_v6_20260721|静态 I-only v6]] 和 [[TMM_Physical_Noise_Pipeline_v7_20260808|v7 物理噪声链]] 的静态谱思路，但把目标收缩为单帧谱六参数反演，并显式比较不同参数化对稳定性、速度和角度恢复的影响。

核心来源共有三组：

1. `tmm_joint_inversion_lockin_v8_20260811_144205/`：首轮 v8 六参数结果。
2. `tmm_joint_inversion_lockin_v8_20260812_094452/`：加入更严格成功口径后的复核结果。
3. `tmm_compare_L_P_MAP_v1_final_20260812_113857/`：在 `static_stackrt_v8_20260811_142049/` 数据上对比 `L_theta`、`P_fixed`、`P_theta_MAP`。

## 关键事实

### v8 主结果不是正式精度基线

- `2026-08-11` 结果按目录汇总可视为 `811/811` 全部成功。
- `2026-08-12` 复核后只保留 `796/811`，因为部分样本虽然数值上给出最优值，但 SciPy 未达到收敛状态，不应继续参与最优解排序。
- 这说明当前“是否成功”的定义会显著影响统计结论，因此 v8 还不适合作为正式精度基线。

### 误差最大的 case 仍集中在空气腔与组合扰动

按 `2026-08-12` 复核口径，误差较大的代表 case 包括：

- `absolute_accuracy_high`：Air `RMSE 31.47 nm`，四膜层平均 `MAE 7.77 nm`。
- `combined_high`：Air `RMSE 27.40 nm`，四膜层平均 `MAE 7.82 nm`。
- `combined_medium`：Air `RMSE 27.69 nm`，四膜层平均 `MAE 7.12 nm`。
- `laser_wavelength_high`：Air `RMSE 13.34 nm`。
- `angle_low`：只有 `24/30` 成功，Air `RMSE 66.76 nm`，说明角度自由度最不稳。

这些 case 延续了旧结论：空气腔长度与角度耦合，再叠加波长或综合扰动时，单帧谱最容易失稳。

### `L / P / MAP` 参数化对比支持优先转向 `P`

`tmm_compare_L_P_MAP_v1_final_20260812_113857/` 在 `54` 个样本上的汇总如下：

| 参数化 | 成功数 | `L MAE (nm)` | `P MAE (nm)` | 角度 `MAE (deg)` | 平均耗时 |
|---|---:|---:|---:|---:|---:|
| `L_theta` | `53/54` | `7.754` | `6.306` | `0.04890` | `13.670 s` |
| `P_fixed` | `54/54` | `6.536` | `6.191` | 不估计 | `1.658 s` |
| `P_theta_MAP` | `54/54` | `6.536` | `6.191` | `0.01051` | `2.019 s` |

可以直接得到三点：

1. `P` 参数化明显更稳更快，`P_fixed` 相比 `L_theta` 约快 `8.25x`。
2. `P_theta_MAP` 只比 `P_fixed` 稍慢，但保留了受先验约束的角度恢复能力。
3. 当前没有证据支持继续把“单帧谱内生恢复真实几何角度”作为主路线。

## 审计边界

`work/04_results_and_datasets/tmm_compare_L_P_MAP_latest.txt` 指出三项高优先级口径问题：

- `fit.stride=5`：把 `0.02 nm` 采样下采样到 `0.10 nm`，在 `450-580 nm`、`1 mm Air` 条件下已接近或超过关键条纹信息的 Nyquist 边界。
- 反演端缺 `0.1 nm ILS` 卷积：会把 forward model mismatch 混入膜厚误差。
- `theta_deg` 定义变化：当前 Air angle 与 `RefReflector(n=5.8284)` 介质内角混用风险尚未完全消除。

此外，`problem.txt` / `prompt.txt` 保留了两条方法边界：

- 当前更接近离线单帧拟合，不等价于逐帧 `L(t)`、`theta(t)` 时序跟踪。
- `20` 帧平均得到的 `spectrum_measured` 不能直接代表 `100 Hz` 帧级在线问题。

## 适用口径

- 把 `v8` 视为参数化、验收规则和 forward-model 口径的诊断页。
- 在 `stride / ILS / angle definition` 未修正前，不把其数值结果写成正式精度承诺。
- 若继续扩展，应优先沿 `P_fixed` 或 `P_theta_MAP` 路线推进。

## 待验证问题

- 是否统一采用“未触发 SciPy 收敛状态不参与最优解排序”作为正式验收标准。
- 是否先补 `stride=5`、反演端缺 `ILS`、`theta_deg` 定义变化三项问题，再讨论更大规模扩展。
- 是否把 `v8` 与真正逐帧时序反演任务明确拆开管理。

## 来源路径

- `../../../../work/01_simulation_models/01_Lumerical_Workflow/main_v8.py`
- `../../../../work/01_simulation_models/01_Lumerical_Workflow/problem.txt`
- `../../../../work/01_simulation_models/01_Lumerical_Workflow/prompt.txt`
- `../../../../work/02_analysis_code/tmm_joint_inversion_v8.py`
- `../../../../work/02_analysis_code/tmm_compare_L_P_MAP.py`
- `../../../../work/04_results_and_datasets/static_stackrt_v8_20260811_142049/`
- `../../../../work/04_results_and_datasets/tmm_joint_inversion_lockin_v8_20260811_144205/`
- `../../../../work/04_results_and_datasets/tmm_joint_inversion_lockin_v8_20260812_094452/`
- `../../../../work/04_results_and_datasets/tmm_compare_L_P_MAP_v1_final_20260812_113857/`
