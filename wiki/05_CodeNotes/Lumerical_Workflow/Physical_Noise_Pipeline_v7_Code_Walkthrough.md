---
type: code_note
status: reviewed
created: 2026-08-08
updated: 2026-08-08
sources:
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/run_noise_monte_carlo_v7.py
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/run_noise_sensitivity_v7.py
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/run_reference_comparison_v7.py
  - ../../../work/02_analysis_code/tmm_noise_inversion_v7.py
tags:
  - code-walkthrough
  - v7
---

# V7 物理光谱噪声链设计与结果分析报告

## 文档状态

原文件中的中文已经不可逆地变成连续问号。本版本依据当前 v7 配置、源码、正式 CSV、manifest、truth JSONL 和 NPZ 重新构建，不尝试猜测已经丢失的逐字原文。

## 1. 目标

v7 的目标是把静态宽带反射测量拆成可独立验证的物理模块，而不是继续用单一的整体波长轴平移代表所有光谱误差。主要研究对象是 1 mm Air 腔和 HSQ/PSS/SOC/TiO2 多层膜。

测量链为：

`报告波长 -> 噪声状态 -> 真实物理波长 -> StackRT/TMM -> 光源 -> ILS -> 探测器 -> 参考归一化 -> 多帧平均 -> TMM 反演`。

## 2. 核心来源

- 配置：`noise_config_v7.json`。
- 测量链：`noise_pipeline_v7.py`。
- 单次生成与 StackRT 桥接：`main_dynamic_v7.py`。
- Monte Carlo：`run_noise_monte_carlo_v7.py`。
- 灵敏度：`run_noise_sensitivity_v7.py`。
- 参考模式：`run_reference_comparison_v7.py`。
- 反演：`../../02_analysis_code/tmm_noise_inversion_v7.py`。

## 3. 参数口径

- 配置标记：`simulation_assumption_not_instrument_specification`。
- 波长范围：`450-580 nm`，间隔 `0.02 nm`。
- 每次 realization：`20 frames`，帧间隔和曝光均为 `0.01 s`。
- 名义 Air 腔长：`1000 um`。
- HSQ/PSS/SOC/TiO2：`30/10/40/40 nm`。
- 入射角限制：`0-0.1 deg`。
- 光速：`299792458 m/s`。

## 4. 光源模型

光源由包络、功率、谱形、中心漂移和波长相关噪声组成。中心漂移定义为能量包络的横向移动：

`S_t(lambda) = S_0(lambda - delta_lambda_source)`。

该项不改变 TMM/StackRT 使用的物理波长，因此不会直接把干涉条纹相位整体平移。

## 5. 干涉仪模型

Air 腔长和角度均可包含静态偏差、线性漂移、随机游走、逐帧抖动和正弦振动。角度最终裁剪在 0-0.1 deg。正式批量反演采用 cavity_only，角度变化会投影为等效腔长误差。

## 6. 光谱仪模型

光谱仪把报告像素映射为真实物理波长，包含零点、比例、二/三阶非线性、像素独立误差、像素相关误差和热漂移。有限分辨率通过 Gaussian ILS 卷积实现。

光源中心漂移和光谱仪波长误差的区别：前者只改变能量分布，后者改变反射率 forward model 的采样位置和干涉相位。

## 7. 探测器模型

探测器依次处理波长响应、Poisson 计数、读出噪声、暗偏置/暗电流/暗噪声、饱和和 16 bit ADC。样品与参考通道分别采集后再扣暗场并做比值。

## 8. 参考归一化

支持 `none`、`fixed`、`simultaneous_shared`、`delayed` 和 `periodic`。simultaneous_shared 是理想共模消除上限，并不包含实际双通道不一致。

## 9. NPZ 数据契约

- `reported_wavelengths_nm`：报告波长。
- `physical_wavelengths`：每帧真实物理波长。
- `L_t` / `angle_t_deg`：每帧腔长与角度。
- `spectra_physical`：物理反射率。
- `source_sample` / `source_reference`：两通道光源。
- `sample_detector_output` / `reference_detector_output`：探测器输出。
- `spectra`：逐帧归一化测量谱。
- `spectrum_measured`：多帧平均、反演主输入。
- `noise_truth_json` / `config_json`：realization 真值与配置快照。

v7 是静态光谱方案，`modulation_enabled=false`、`lockin_available=false`；全零 `dIdL_1f` 仅用于兼容旧读取链。

## 10. 反演策略

- `cavity_only`：确定性 Air 网格扫描后进行多起点 least_squares。
- `cavity_angle`：differential evolution 加局部精修。
- `full_stack`：Air、膜厚和可选角度的高维全局到局部搜索。

所有模式均明确禁止真值起点。局部结果先按 success 排序，再按 cost 排序；如果没有成功结果则报错，未收敛结果不能成为最终最优解。

## 11. 正式仿真完整性

- Monte Carlo：`360/360` 成功，18 case，每 case 20 seeds。
- 单因素灵敏度：`235/235` 成功。
- 参考模式：`100/100` 成功。
- clean StackRT/TMM 对比：MAE `5.1363e-13`，RMSE `1.0552e-12`，max `6.0424e-12`。

## 12. 正式 Monte Carlo 关键结果

- ideal RMSE：`1.818989e-09 nm`。
- source_only RMSE：`0.002096 nm`。
- detector_only RMSE：`0.000952 nm`。
- angle_jitter_only RMSE：`0.826959 nm`。
- wavelength_offset_only RMSE：`20.983006 nm`。
- spectrometer_only RMSE：`175.27361 nm`。
- ILS_only RMSE：`258.593946 nm`。
- all_combined RMSE：`154.322255 nm`。

当前主导项是未进入反演 forward model 的 ILS 和波长标定。拟合全部成功并不代表参数准确；优化器可以用错误腔长补偿错误模型。

## 13. 参考模式正式结果

- `none`：腔长 RMSE `0.001983 nm`。
- `fixed`：腔长 RMSE `0.000391 nm`。
- `simultaneous_shared`：腔长 RMSE `1.818989e-09 nm`。
- `delayed`：腔长 RMSE `3.418781e-05 nm`。
- `periodic`：腔长 RMSE `0.00025 nm`。

## 14. 结论与优先级

1. 优先在反演端加入与生成端一致的 ILS 卷积。
2. 对波长 offset/scale/nonlinearity 做外部标定或带先验 nuisance 联合拟合。
3. 在引入更多优化迭代前，先修复 forward-model mismatch。
4. 选择 ILS、波长 offset、角度和 combined 的代表 seed 用原生 StackRT 复核。
5. 用实测数据替换当前 simulation assumption 幅度。

## 15. 已知边界

- 正式批量主要使用 TMM backend；StackRT 只完成 clean 闭环。
- 正式 cavity_only 固定膜厚和角度，不能证明已完成联合反演。
- 材料不确定性和有限相干长度在正式配置中关闭。
- simultaneous_shared 参考是理想上限。
- 自动报告原先的乱码来自中文在非 UTF-8 管道中被替换成问号；三个 runner 模板已改为 UTF-8 中文，本文件也已基于结构化证据重建。

## Function and class index

| File | Module | Current lines |
|---|---|---:|
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `load_config` | 50-51 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `save_config` | 54-55 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `deep_set` | 58-63 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `deep_get` | 66-70 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `active` | 73-74 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `enabled` | 77-81 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `correlated_standard_noise` | 84-96 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `random_walk` | 99-108 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `material_n` | 111-127 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `tmm_reflectance` | 130-179 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `NoiseState` | 183-196 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `NoiseStateModel` | 199-380 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `SourceNoiseModel` | 383-412 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `SpectrometerNoiseModel` | 415-448 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `DetectorNoiseModel` | 451-494 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `ReferenceNormalizationModel` | 497-545 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `MeasurementPipeline` | 548-690 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `tmm_solver_factory` | 693-707 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `__init__` | 200-208 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `_draw` | 210-211 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `realize` | 213-380 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `__init__` | 384-387 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `ideal_envelope` | 389-396 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `spectrum` | 398-412 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `__init__` | 416-419 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `true_wavelengths` | 421-439 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `apply_ils` | 441-448 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `__init__` | 452-456 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `response` | 458-465 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `acquire` | 467-494 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `__init__` | 498-500 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `reference_indices` | 502-524 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `normalize` | 526-545 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `__init__` | 549-564 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `run` | 566-690 |
| `01_simulation_models/01_Lumerical_Workflow/noise_pipeline_v7.py` | `solve` | 696-705 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `n_matrix_for` | 46-54 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `StackRTSolver` | 57-136 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `scalar_array` | 139-140 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `save_result` | 143-222 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `parse_cases` | 225-232 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `parse_args` | 235-245 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `main` | 248-290 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `__init__` | 58-63 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `__call__` | 65-84 |
| `01_simulation_models/01_Lumerical_Workflow/main_dynamic_v7.py` | `_batch` | 86-136 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_monte_carlo_v7.py` | `save_mc_npz` | 35-65 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_monte_carlo_v7.py` | `simulate_and_fit` | 68-110 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_monte_carlo_v7.py` | `summarize` | 113-135 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_monte_carlo_v7.py` | `save_plots` | 138-168 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_monte_carlo_v7.py` | `write_report` | 173-203 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_monte_carlo_v7.py` | `parse_args` | 205-217 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_monte_carlo_v7.py` | `main` | 220-278 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_sensitivity_v7.py` | `summarize` | 41-61 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_sensitivity_v7.py` | `unit_for` | 64-73 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_sensitivity_v7.py` | `plot_summary` | 76-96 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_sensitivity_v7.py` | `write_report` | 101-122 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_sensitivity_v7.py` | `parse_args` | 124-134 |
| `01_simulation_models/01_Lumerical_Workflow/run_noise_sensitivity_v7.py` | `main` | 137-208 |
| `01_simulation_models/01_Lumerical_Workflow/run_reference_comparison_v7.py` | `summarize` | 29-43 |
| `01_simulation_models/01_Lumerical_Workflow/run_reference_comparison_v7.py` | `parse_args` | 46-56 |
| `01_simulation_models/01_Lumerical_Workflow/run_reference_comparison_v7.py` | `main` | 59-121 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `FitResult` | 32-44 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `scalar` | 47-48 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `read_npz` | 51-74 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `fit_parameter_names` | 77-84 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `bounds_for` | 87-100 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `vector_to_model` | 103-113 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `robust_scale` | 116-120 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `fit_measurement` | 123-295 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `result_row` | 298-329 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `parse_args` | 332-338 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `main` | 341-375 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `model` | 142-144 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `residual` | 146-147 |
| `02_analysis_code/tmm_noise_inversion_v7.py` | `robust_objective` | 151-163 |

## Related pages

- [[physical_spectral_noise_pipeline_v7]]
- [[TMM_Physical_Noise_Pipeline_v7_20260808]]
