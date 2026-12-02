---
type: experiment
status: reviewed
created: 2026-09-06
updated: 2026-09-06
sources:
  - ../../../../work/01_simulation_models/01_Lumerical_Workflow/main_v15.py
  - ../../../../work/02_analysis_code/gpu_acc/v17_optimizer/
  - ../../../../work/04_results_and_datasets/v17_combined_typical_ablation_stackrt_200_600_20260906_170000/
  - ../../../../work/04_results_and_datasets/v17_combined_typical_ablation_gpu_job1560960_20260906/results/v17_ablation_analysis_zh.md
  - ../../../../work/04_results_and_datasets/v17_combined_typical_ablation_50pairs_gpu_job1561252_20260906/results/v17_ablation_50pairs_analysis_zh.md
tags:
  - V17
  - GPU
  - EQ-99X
  - single-angle
  - noise-ablation
  - combined-typical
---

# TMM Joint Inversion V17：200–600 nm 单角度 combined typical 消融

## 一句话结论

后续正式仿真固定采用 200–600 nm、0.1°–0.2° 单角度与 0.01° 独立测角不确定度，反演固定测量角。扩展至每场景 50 个 paired realization 后，测角精度和高阶绝对波长标定残差均能稳定改善 Air，二者之间无法可靠排序；膜厚 MAE 则明确由高阶绝对波长标定残差主导。

## 已确认的正式配置

- 有效反演波段：200–600 nm。
- 光源：数字化 EQ-99X 归一化谱形。
- 输出采样：0.02 nm；内部严格网格：0.002 nm；Gaussian ILS FWHM：0.02 nm。
- 角度模式：单角度、固定独立测量值（方案 A）。
- 真实设定角：每个 realization 独立采样于 [0.1°, 0.2°]。
- 测量关系：b = a + e，e ~ N(0, 0.01² deg²)。
- 自由参数：Air、HSQ、PSS、SOC、TiO2；Angle 不是自由参数，也不使用 Angle MAP。
- 数据生成：本地 Lumerical StackRT；反演：RTX 4090 严格 full-ILS GPU 全局 DE + GPU 局部残差/Jacobian。

## combined typical 单因素减弱设计

降低倍率统一为 typical 幅值的 10%，每次只降低一项，其他项保持 combined typical：

| 场景 | 被降低项 | 变化 |
|---|---|---|
| baseline | 无 | combined typical 原始配置 |
| reduce_angle_measurement | 独立测角误差 | σ 0.01° → 0.001° |
| reduce_source_center_drift | 光源中心漂移 | typical × 0.1 |
| reduce_source_power | 光源功率谱形扰动 | typical × 0.1 |
| reduce_axis_offset | 波长轴常数偏移 | typical × 0.1 |
| reduce_axis_scale | 波长轴尺度误差 | typical × 0.1 |
| reduce_thermal_drift | 光谱仪热漂移 | typical × 0.1 |
| reduce_absolute_accuracy | 高阶绝对波长标定残差 | typical × 0.1 |
| reduce_material | 四层材料 n/k 偏差 | typical × 0.1 |
| reduce_detector | 探测器噪声倍率 | typical × 0.1 |

V15 私有 kernel 产生的 legacy angle 项会被独立角度合同覆盖，仅保留审计值；因此本轮角度消融针对真正进入反演输入的独立测角误差。

## 统计设计

- 每个场景 10 个 realization，共 100 个单角光谱与 100 次拟合。
- 场景之间按 realization 使用相同基础 seed，优先比较 paired difference。
- 主要指标：Air absolute error、四膜层 MAE；同时保留边界命中、优化器终止状态、exact RMSE 与闭合误差。
- 主导度定义：baseline 的误差均值减去单项降低后的误差均值；正值越大，说明该项对 combined typical 的贡献越强。
- 由于每场景只有 10 个 realization，主导排序同时报告均值、配对改善次数和离散性，不把微小均值差异解释为稳定因果关系。

## 初始 10 对结果（历史）

- 数据集：`work/04_results_and_datasets/v17_combined_typical_ablation_stackrt_200_600_20260906_170000/`，本地 StackRT 共 100 个 NPZ；场景之间按 realization 成对。
- GPU 结果：`work/04_results_and_datasets/v17_combined_typical_ablation_gpu_job1560960_20260906/`。
- Slurm job `1560960`：RTX 4090，100/100 正常终止，100/100 CPU 闭环通过，结果级 `overall=PASS`；拟合净运行 580.768 s，吞吐 10.331 cases/min，GPU 峰值内存 2.911 GiB。
- baseline（10 个 realization）：Air 绝对误差均值 2.4818 nm、中位数 1.7531 nm、P95 5.6792 nm；膜厚 MAE 均值 1.7694 nm、中位数 1.3802 nm、P95 4.5920 nm。

## 主导项判读

| 指标 | 第一候选 | 缩减到 10% 后均值 | 配对均值改善 | 改善次数 | 配对 bootstrap 95% CI |
|---|---|---:|---:|---:|---:|
| Air absolute error | 独立测角误差，σ 0.01° → 0.001° | 1.6706 nm | 0.8112 nm（32.7%） | 7/10 | [-0.2754, 2.0241] nm |
| Air absolute error | 高阶绝对波长标定残差 | 1.9626 nm | 0.5192 nm（20.9%） | 7/10 | [-0.3145, 1.3111] nm |
| 膜厚 MAE | 高阶绝对波长标定残差 | 0.3427 nm | 1.4267 nm（80.6%） | 10/10 | [0.6835, 2.5250] nm |

- **膜厚结论较明确**：只有高阶绝对波长标定残差表现出大幅、10/10 一致且区间不跨 0 的改善，是当前 combined typical 膜厚误差的主导项。
- **Air 结论应保守**：测角误差与高阶绝对波长标定残差是前两位候选，但 10 对样本下区间均跨 0，不能声称二者已有稳定显著排序。
- `absolute_accuracy` 在本模型中对应 `calibration_residual_max_nm`（高阶/残余波长标定误差，0.0075 nm → 0.00075 nm）；`axis_offset` 是独立的常数轴偏移（0.001 nm → 0.0001 nm）。本轮减小 `axis_offset` 对 Air 和膜厚均未产生稳定改善，不能把两者合并解释。
- 材料 n/k、探测器、光源中心/功率、轴尺度和热漂移的配对均值改善均很小或区间跨 0；本轮不将其判定为 combined typical 主导项。

## 50 对扩展结果（当前正式结论）

- r0–r9 沿用 job `1560960`；新增 r10–r49 由 RTX 4090 job `1561252` 完成。合计每场景 50 realization、10 场景、500 次拟合；500/500 正常终止且 500/500 CPU 闭环通过。
- baseline：Air 绝对误差均值 1.8167 nm、中位数 1.4146 nm、P95 4.2823 nm；膜厚 MAE 均值 1.7107 nm、中位数 1.3880 nm、P95 5.0167 nm。

| 指标 | 缩减项 | 缩减后均值 | 配对均值改善 | 改善次数 | bootstrap 95% CI |
|---|---|---:|---:|---:|---:|
| Air absolute error | 测角 σ 0.01° → 0.001° | 1.2091 nm | 0.6075 nm（33.4%） | 39/50 | [0.2943, 0.9437] nm |
| Air absolute error | 高阶绝对波长标定残差 | 1.2444 nm | 0.5722 nm（31.5%） | 38/50 | [0.2874, 0.8513] nm |
| 膜厚 MAE | 高阶绝对波长标定残差 | 0.3399 nm | 1.3707 nm（80.1%） | 50/50 | [1.0376, 1.7572] nm |

- Air 的两项改善区间均完全高于 0，说明它们现在都可判定为主导贡献项。
- 但两项直接比较时，测角缩减只多改善 0.0353 nm，25/50 更优，95% CI [-0.3155, 0.4125] nm；因此二者不能可靠排序，应视为并列的工程优先项。
- 膜厚方面，绝对标定残差相对第二名材料 n/k 缩减额外改善 1.2984 nm，50/50 更优，95% CI [1.0061, 1.6393] nm，主导结论明确。
- 完整结果：`work/04_results_and_datasets/v17_combined_typical_ablation_50pairs_gpu_job1561252_20260906/results/v17_ablation_50pairs_analysis_zh.md`。

## 适用范围

- 该结论只适用于当前 EQ-99X、200–600 nm、单角度固定测量值、0.01° baseline 测角不确定度和 one-factor-at-a-time 10% 消融。
- 各改善量不能直接相加；误差源可能相互作用。Air 排序如用于硬件指标分配，建议把前两项扩展到至少 50–100 个 paired realization 再确认。
- 完整排序与逐 realization 数值见 `results/v17_ablation_analysis_zh.md`、`v17_ablation_scenario_means.csv` 和 `v17_ablation_paired_differences.csv`。
