---
type: experiment
status: reviewed
created: 2026-07-24
updated: 2026-07-30
sources:
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v6.py
  - ../../../work/02_analysis_code/tmm_joint_inversion_lockin_v6.py
  - ../../../work/04_results_and_datasets/static_stackrt_v6/
  - ../../../work/04_results_and_datasets/tmm_joint_inversion_lockin_v6_20260721_164459/
tags:
  - experiment
  - stackrt
  - tmm
  - static-spectrum
  - inversion
  - noise-ablation
  - i-only
  - angle
---

# 静态 I-only 噪声矩阵 v6 2026-07-21

## 一句话结论

`static_stackrt_v6` 与 `tmm_joint_inversion_lockin_v6_20260721_164459` 把 V5 的噪声思路改写为静态 `I(lambda)` 加 `Angle` 的 `I-only` 反演，共覆盖 16 个 case。当前最差 case 仍是 `combined_high` 与 `wavelength_high`，对应膜厚平均误差约 `5.56 nm` 和 `5.48 nm`，其中 `HSQ`、`SOC` 最容易被波长/组合扰动带偏。

## 背景

这一版不再使用动态锁相信号，而是：

- 由 `main_dynamic_v6.py` 生成 `static_stackrt_v6/` 中的静态 StackRT 光谱与 realization 元数据。
- 由 `tmm_joint_inversion_lockin_v6.py` 读取这些 `npz`，对静态 `I(lambda)` 执行带 `Angle` 的 `I-only` 反演，并导出误差矩阵到 `.xlsx`。

它可以视作 [[TMM_Joint_Inversion_V5_I_Only_Noise_Matrix_20260720|2026-07-20 V5 I-only 补充]] 的静态版延伸，用来观察“如果只看静态谱线，哪些噪声因子最先击穿反演稳定性”。

## 关键事实

- `batch_summary.json` 记录：
  - `version = tmm_joint_inversion_lockin_v6`
  - `case_count = 16`
  - `modes = ["I"]`
  - `best_film_mae_case = clean`
  - `worst_film_mae_case = combined_high`
  - `boundary_hit_cases = [combined_high, wavelength_high]`
- `inversion_manifest.json` 记录：
  - 输入来自 `static_stackrt_v6/` 的 16 个 `npz`
  - 拟合波段为 `220-580 nm`
  - `multistarts = 16`
  - `global_popsize = 12`
  - `global_maxiter = 80`
  - `max_nfev = 250`
  - `random_seed = 20260721`
- 各 case 的 Jacobian 条件数量级约 `1.4e4-2.6e4`。

## 结果

### 1. clean 与轻度扰动 case 基本可控

| case | `film_mae_nm` | `air_abs_error_um` | `angle_abs_error_deg` |
|---|---:|---:|---:|
| `clean` | `1.23e-07` | `8.28e-07` | `4.00e-04` |
| `angle_medium` | `1.05e-04` | `7.83e-04` | `1.49e-03` |
| `material_low` | `9.33e-02` | `1.87e-05` | `1.05e-04` |
| `detector_low` | `1.26e-01` | `3.70e-02` | `8.46e-02` |

`clean` 与 `angle_medium` 仍接近理想闭环；`material_low`、`detector_low` 已开始显著抬高误差，但还未达到最坏量级。

### 2. 波长与组合扰动最容易击穿稳定性

| case | `film_mae_nm` | 备注 |
|---|---:|---|
| `wavelength_medium` | `4.11` | 已出现明显系统性偏差 |
| `wavelength_high` | `5.48` | `HSQ`、`SOC` 偏差最重 |
| `combined_medium` | `1.34` | 多因素共同抬升误差 |
| `combined_high` | `5.56` | `HSQ`、`SOC` 同时最脆弱 |

与 `detector` 主导的误差相比，`wavelength` 和 `combined` 更容易把 `HSQ`、`SOC` 同时推向系统性偏差，且在高噪声下更容易触边界。

### 3. detector_high 不是唯一坏 case

`detector_high` 的 `film_mae_nm = 2.675` 已经不低，但仍低于 `wavelength_high` 与 `combined_high`。这说明在静态 `I(lambda)` 口径下，探测器噪声不是唯一瓶颈，波长轴失配仍是更危险的扰动源。

## 当前结论

- 即使把问题收缩到静态 `I-only`，`wavelength` 与 `combined` 仍是最脆弱噪声因子，说明单靠更稳的优化器并不能彻底解决前向模型失配。
- `Angle` 参数的引入让 `Air` 与 `Angle` 在 clean case 下仍可共同收敛，但并未改变高噪声 case 的主导风险排序。
- 这条线与 [[04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v2_20260722|高速静态光谱反演基准 v2]] 互补：v2 更关注速度，v6 更关注静态反演在不同噪声因子下的脆弱性分布。

## 待确认问题

- 是否需要为 `static_stackrt_v6` 与 `tmm_joint_inversion_lockin_v6_20260721_164459` 增加多 realization，确认当前最差 case 不是单次样本偶然？
- 是否要把这套静态矩阵与更早的 `joint` / `I-only` 结果统一进同一长期汇总表，方便跨版本比较？

## 来源路径

- `../../../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v6.py`
- `../../../work/02_analysis_code/tmm_joint_inversion_lockin_v6.py`
- `../../../work/04_results_and_datasets/static_stackrt_v6/`
- `../../../work/04_results_and_datasets/tmm_joint_inversion_lockin_v6_20260721_164459/`
