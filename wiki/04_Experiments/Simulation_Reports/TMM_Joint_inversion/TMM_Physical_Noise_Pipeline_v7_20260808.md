---
type: experiment
status: reviewed
created: 2026-08-08
updated: 2026-08-08
sources:
  - ../../../../work/04_results_and_datasets/noise_monte_carlo_v7_20260808_125149/
  - ../../../../work/04_results_and_datasets/noise_sensitivity_v7_20260808_130101/
  - ../../../../work/04_results_and_datasets/reference_comparison_v7_20260808_130835/
  - ../../../../work/04_results_and_datasets/noise_pipeline_v7_20260808_131225/
  - ../../../../work/04_results_and_datasets/noise_pipeline_v7_20260808_131245/
tags:
  - simulation-report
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

# Monte Carlo appendix

# V7 物理噪声 Monte Carlo 报告

## 数据来源

- 结果目录：`noise_monte_carlo_v7_20260808_125149`。
- 汇总表：`monte_carlo_summary.csv`。
- 原始结果：`monte_carlo_raw_results.csv`。
- realization 真值：`noise_truth.jsonl`。

## 运行口径

- 光学后端：`tmm`。
- 反演模式：`cavity_only`。
- 配置重复次数：`20`。
- 有效结果行数：`360`。
- manifest 失败数：`0`。
- 配置幅度属于 simulation assumption，不是实际仪器规格。
- 真值只在拟合结束后用于误差评价，不参与优化起点。

## 物理口径

- `source_shift_only` 只移动光源能量包络，不改变 TMM/StackRT 使用的物理波长。
- `wavelength_*` 改变报告像素对应的真实物理波长，会影响干涉相位。
- `ILS_only` 对光谱做有限分辨率卷积；若反演端未卷积，会形成 forward-model mismatch。
- fit success 只表示优化器满足数值终止条件，不等于参数准确。

## 汇总结果

| noise_case | runs | fit_success_rate | cavity_bias_nm | cavity_mae_nm | cavity_rmse_nm | cavity_p95_abs_error_nm | cavity_max_abs_error_nm | angle_mae_deg | mean_runtime_s |
|---|---|---|---|---|---|---|---|---|---|
| ideal | 20 | 1 | -1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 0 | 1.179542 |
| source_only | 20 | 1 | -8.485534e-05 | 0.001647 | 0.002096 | 0.003175 | 0.005357 | 0 | 1.16834 |
| interferometer_only | 20 | 1 | -0.359193 | 0.359199 | 0.737163 | 1.73646 | 2.435324 | 0.005172 | 1.111023 |
| spectrometer_only | 20 | 1 | -42.38838 | 120.703024 | 175.27361 | 309.505715 | 311.007116 | 0 | 1.251964 |
| detector_only | 20 | 1 | 0.000118 | 0.000757 | 0.000952 | 0.001488 | 0.002182 | 0 | 1.187154 |
| all_combined | 20 | 1 | -88.36154 | 102.603755 | 154.322255 | 261.719356 | 263.453638 | 0.004232 | 1.234926 |
| source_power_only | 20 | 1 | 3.084268e-05 | 0.00016 | 0.000186 | 0.000316 | 0.000375 | 0 | 1.189421 |
| source_shape_only | 20 | 1 | -0.000384 | 0.001722 | 0.002015 | 0.003151 | 0.004238 | 0 | 1.183212 |
| source_shift_only | 20 | 1 | 3.445592e-06 | 5.929371e-05 | 7.079879e-05 | 0.000129 | 0.000139 | 0 | 1.191211 |
| source_correlated_only | 20 | 1 | -0.000165 | 0.001726 | 0.002138 | 0.004142 | 0.005185 | 0 | 1.192532 |
| wavelength_offset_only | 20 | 1 | 2.030627 | 17.293522 | 20.983006 | 34.248332 | 37.705339 | 0 | 1.120011 |
| wavelength_scale_only | 20 | 1 | -0.035853 | 0.292196 | 0.348879 | 0.62031 | 0.644213 | 0 | 1.142815 |
| wavelength_nonlinearity_only | 20 | 1 | 0.76687 | 1.897064 | 2.477604 | 4.372716 | 4.557435 | 0 | 1.113042 |
| pixel_independent_only | 20 | 1 | 0.006315 | 0.038721 | 0.044836 | 0.071009 | 0.090501 | 0 | 1.176941 |
| pixel_correlated_only | 20 | 1 | 0.024204 | 0.072326 | 0.095334 | 0.185396 | 0.256537 | 0 | 1.138911 |
| ILS_only | 20 | 1 | -258.593946 | 258.593946 | 258.593946 | 258.593946 | 258.593946 | 0 | 1.212123 |
| angle_jitter_only | 20 | 1 | -0.36623 | 0.36623 | 0.826959 | 1.278477 | 3.316877 | 0.005295 | 1.188681 |
| cavity_jitter_only | 20 | 1 | -2.556453e-06 | 2.964033e-05 | 3.540706e-05 | 6.401415e-05 | 6.673895e-05 | 0 | 1.140359 |

## 本目录结果摘要

- 腔长 RMSE 最大的案例是 `ILS_only`，RMSE 为 `258.593946 nm`。
- 该案例 MAE 为 `258.593946 nm`，P95 绝对误差为 `258.593946 nm`。
- 不同目录可能属于 smoke、局部 case 或正式运行，结论只能按本目录 manifest 和表格解释。

## 解释边界

- 正式主模式通常是 cavity_only，膜厚和角度可能固定；不能用固定参数的零误差宣称已完成联合反演。
- 若系统误差没有进入反演 forward model，增加迭代次数不能从根本上消除参数偏差。
- 本报告由当前目录的结构化数据重建，替代原先已经丢失为问号的中文模板。

# Sensitivity appendix

# V7 物理噪声单因素灵敏度报告

## 数据来源

- 结果目录：`noise_sensitivity_v7_20260808_130101`。
- 汇总表：`sensitivity_summary.csv`。
- 原始结果：`sensitivity_raw_results.csv`。
- realization 真值：`noise_truth.jsonl`。

## 运行口径

- 光学后端：`tmm`。
- 反演模式：`cavity_only`。
- 每个幅值重复次数：`5`。
- 有效结果行数：`235`。
- manifest 失败数：`0`。
- 每次只覆盖一个配置参数，并运行该参数对应的最窄 only-case。
- 扫描值是 simulation assumption，不代表统一的 low/medium/high 仪器等级。

## 汇总结果

| parameter | parameter_value | unit | runs | fit_success_rate | cavity_bias_nm | cavity_mae_nm | cavity_rmse_nm | cavity_p95_abs_error_nm | angle_mae_deg | mean_runtime_s |
|---|---|---|---|---|---|---|---|---|---|---|
| source.spectral_shift.static_sigma_nm | 0 | nm | 5 | 1 | -2.609795e-07 | 4.718004e-07 | 5.307312e-07 | 7.277322e-07 | 0 | 1.181612 |
| source.spectral_shift.static_sigma_nm | 0.002 | nm | 5 | 1 | 1.003696e-06 | 2.943693e-06 | 3.328823e-06 | 4.793719e-06 | 0 | 1.179577 |
| source.spectral_shift.static_sigma_nm | 0.005 | nm | 5 | 1 | 1.345784e-05 | 1.546450e-05 | 1.933103e-05 | 3.310668e-05 | 0 | 1.180106 |
| source.spectral_shift.static_sigma_nm | 0.01 | nm | 5 | 1 | 1.623844e-05 | 2.325519e-05 | 2.938228e-05 | 4.925853e-05 | 0 | 1.183518 |
| source.spectral_shift.static_sigma_nm | 0.02 | nm | 5 | 1 | -2.411309e-05 | 4.030655e-05 | 5.313535e-05 | 9.210230e-05 | 0 | 1.177103 |
| source.spectral_shift.static_sigma_nm | 0.05 | nm | 5 | 1 | -5.611689e-05 | 0.000122 | 0.000149 | 0.000252 | 0 | 1.177536 |
| source.spectral_shift.static_sigma_nm | 0.1 | nm | 5 | 1 | -9.816752e-05 | 0.000216 | 0.000257 | 0.000414 | 0 | 1.190304 |
| spectrometer.wavelength_offset.sigma_nm | 0 | nm | 5 | 1 | -1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 0 | 1.183106 |
| spectrometer.wavelength_offset.sigma_nm | 0.002 | nm | 5 | 1 | 1.159282 | 3.273594 | 3.469693 | 4.999165 | 0 | 1.153192 |
| spectrometer.wavelength_offset.sigma_nm | 0.005 | nm | 5 | 1 | 7.084678 | 7.084678 | 7.539548 | 10.931971 | 0 | 1.129691 |
| spectrometer.wavelength_offset.sigma_nm | 0.01 | nm | 5 | 1 | -8.764871 | 28.326943 | 34.095397 | 52.498979 | 0 | 1.135731 |
| spectrometer.wavelength_offset.sigma_nm | 0.02 | nm | 5 | 1 | 17.845767 | 18.463354 | 21.850944 | 32.512794 | 0 | 1.102754 |
| spectrometer.wavelength_offset.sigma_nm | 0.05 | nm | 5 | 1 | -52.912066 | 121.662295 | 192.328386 | 351.448467 | 0 | 1.095085 |
| spectrometer.wavelength_offset.sigma_nm | 0.1 | nm | 5 | 1 | 384.584121 | 603.379954 | 698.457561 | 993.619466 | 0 | 1.106307 |
| spectrometer.wavelength_scale.sigma_ppm | 0 | ppm | 5 | 1 | -1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 0 | 1.187553 |
| spectrometer.wavelength_scale.sigma_ppm | 5 | ppm | 5 | 1 | -0.022726 | 0.069513 | 0.07759 | 0.120157 | 0 | 1.171698 |
| spectrometer.wavelength_scale.sigma_ppm | 10 | ppm | 5 | 1 | 0.015039 | 0.085325 | 0.090369 | 0.12222 | 0 | 1.140356 |
| spectrometer.wavelength_scale.sigma_ppm | 20 | ppm | 5 | 1 | -0.113913 | 0.249019 | 0.277518 | 0.437072 | 0 | 1.143301 |
| spectrometer.wavelength_scale.sigma_ppm | 50 | ppm | 5 | 1 | 0.372754 | 0.39224 | 0.524102 | 0.882765 | 0 | 1.145027 |
| spectrometer.wavelength_scale.sigma_ppm | 100 | ppm | 5 | 1 | -103.076751 | 103.094307 | 162.470102 | 256.966416 | 0 | 1.100129 |
| spectrometer.ils.resolution_fwhm_nm | 0.02 | nm | 5 | 1 | 0.047869 | 0.047869 | 0.047869 | 0.047869 | 0 | 1.176922 |
| spectrometer.ils.resolution_fwhm_nm | 0.05 | nm | 5 | 1 | 1.666399 | 1.666399 | 1.666399 | 1.666399 | 0 | 1.130973 |
| spectrometer.ils.resolution_fwhm_nm | 0.1 | nm | 5 | 1 | -258.593946 | 258.593946 | 258.593946 | 258.593946 | 0 | 1.20516 |
| spectrometer.ils.resolution_fwhm_nm | 0.2 | nm | 5 | 1 | 579.34024 | 579.34024 | 579.34024 | 579.34024 | 0 | 1.12234 |
| spectrometer.ils.resolution_fwhm_nm | 0.5 | nm | 5 | 1 | -1612.806276 | 1612.806276 | 1612.806276 | 1612.806276 | 0 | 1.180327 |
| spectrometer.ils.resolution_fwhm_nm | 1 | nm | 5 | 1 | -1612.824354 | 1612.824354 | 1612.824354 | 1612.824354 | 0 | 1.167379 |
| interferometer.angle.static_sigma_deg | 0 | deg | 5 | 1 | -0.004197 | 0.004197 | 0.004274 | 0.005217 | 0.0006 | 1.177087 |
| interferometer.angle.static_sigma_deg | 0.001 | deg | 5 | 1 | -0.002561 | 0.002561 | 0.003951 | 0.007214 | 0.000321 | 1.196104 |
| interferometer.angle.static_sigma_deg | 0.005 | deg | 5 | 1 | -0.024022 | 0.024022 | 0.043749 | 0.080651 | 0.001249 | 1.183092 |
| interferometer.angle.static_sigma_deg | 0.01 | deg | 5 | 1 | -0.244895 | 0.244895 | 0.43766 | 0.806033 | 0.004233 | 1.174146 |
| interferometer.angle.static_sigma_deg | 0.02 | deg | 5 | 1 | -0.748892 | 0.748892 | 1.57139 | 2.852256 | 0.006535 | 1.184966 |
| interferometer.angle.static_sigma_deg | 0.05 | deg | 5 | 1 | -11.431858 | 11.431858 | 17.559076 | 30.93451 | 0.03382 | 1.136964 |
| interferometer.angle.static_sigma_deg | 0.1 | deg | 5 | 1 | -12.918859 | 12.918859 | 20.446632 | 33.1575 | 0.031591 | 1.13451 |
| interferometer.cavity.shot_sigma_nm | 0 | nm | 5 | 1 | 8.377356e-07 | 2.532461e-05 | 2.863514e-05 | 3.671835e-05 | 0 | 1.16039 |
| interferometer.cavity.shot_sigma_nm | 0.1 | nm | 5 | 1 | 1.636365e-05 | 1.649457e-05 | 2.240531e-05 | 3.823282e-05 | 0 | 1.141279 |
| interferometer.cavity.shot_sigma_nm | 0.2 | nm | 5 | 1 | -9.695714e-06 | 1.321528e-05 | 1.869281e-05 | 3.340601e-05 | 0 | 1.100797 |
| interferometer.cavity.shot_sigma_nm | 0.5 | nm | 5 | 1 | 1.839696e-05 | 3.250295e-05 | 4.497098e-05 | 7.960909e-05 | 0 | 1.139193 |
| interferometer.cavity.shot_sigma_nm | 1 | nm | 5 | 1 | 9.699722e-05 | 0.000177 | 0.000188 | 0.000241 | 0 | 1.150948 |
| interferometer.cavity.shot_sigma_nm | 2 | nm | 5 | 1 | 0.00189 | 0.00189 | 0.002115 | 0.003091 | 0 | 1.144953 |
| interferometer.cavity.shot_sigma_nm | 5 | nm | 5 | 1 | -0.003117 | 0.013578 | 0.016714 | 0.027449 | 0 | 1.128376 |
| source.power.static_sigma_rel | 0 | relative | 5 | 1 | -1.256180e-05 | 1.256180e-05 | 1.329274e-05 | 1.894550e-05 | 0 | 1.195402 |
| source.power.static_sigma_rel | 0.001 | relative | 5 | 1 | 2.650268e-07 | 3.691089e-05 | 4.149896e-05 | 6.491171e-05 | 0 | 1.194586 |
| source.power.static_sigma_rel | 0.005 | relative | 5 | 1 | 7.464598e-05 | 0.000241 | 0.000295 | 0.000398 | 0 | 1.196327 |
| source.power.static_sigma_rel | 0.01 | relative | 5 | 1 | 9.858036e-06 | 0.000319 | 0.00041 | 0.000684 | 0 | 1.19064 |
| source.power.static_sigma_rel | 0.02 | relative | 5 | 1 | -0.000221 | 0.000699 | 0.000897 | 0.001516 | 0 | 1.204159 |
| source.power.static_sigma_rel | 0.05 | relative | 5 | 1 | 0.000754 | 0.00161 | 0.001715 | 0.002204 | 0 | 1.196323 |
| source.power.static_sigma_rel | 0.1 | relative | 5 | 1 | -0.001071 | 0.00143 | 0.00176 | 0.002753 | 0 | 1.168101 |

## 各参数最大扫描值

- `source.spectral_shift.static_sigma_nm`：最大扫描值 `0.1 nm`，腔长 RMSE `0.000257 nm`，P95 绝对误差 `0.000414 nm`。
- `spectrometer.wavelength_offset.sigma_nm`：最大扫描值 `0.1 nm`，腔长 RMSE `698.457561 nm`，P95 绝对误差 `993.619466 nm`。
- `spectrometer.wavelength_scale.sigma_ppm`：最大扫描值 `100 ppm`，腔长 RMSE `162.470102 nm`，P95 绝对误差 `256.966416 nm`。
- `spectrometer.ils.resolution_fwhm_nm`：最大扫描值 `1 nm`，腔长 RMSE `1612.824354 nm`，P95 绝对误差 `1612.824354 nm`。
- `interferometer.angle.static_sigma_deg`：最大扫描值 `0.1 deg`，腔长 RMSE `20.446632 nm`，P95 绝对误差 `33.1575 nm`。
- `interferometer.cavity.shot_sigma_nm`：最大扫描值 `5 nm`，腔长 RMSE `0.016714 nm`，P95 绝对误差 `0.027449 nm`。
- `source.power.static_sigma_rel`：最大扫描值 `0.1 relative`，腔长 RMSE `0.00176 nm`，P95 绝对误差 `0.002753 nm`。

## 解释边界

- 少量随机种子会使曲线局部不严格单调，应结合整体数量级和更多重复判断。
- 若参数改变了 forward model 而反演端没有相同模型，该曲线同时包含物理扰动和模型失配。
- 本报告由当前目录 CSV/manifest 重建，替代原先已经丢失为问号的中文模板。

# Reference appendix

# V7 参考光谱归一化对照报告

## 数据来源

- 结果目录：`reference_comparison_v7_20260808_130835`。
- 汇总表：`reference_comparison_summary.csv`。
- 原始结果：`reference_comparison_raw.csv`。
- realization 真值：`noise_truth.jsonl`。

## 运行口径

- 光学后端：`tmm`。
- 每种模式重复次数：`20`。
- 每个 realization 帧数：`100`。
- 有效结果行数：`100`。
- manifest 失败数：`0`。

## 模式定义

- `none`：不使用实测参考通道，以基线归一化样品信号。
- `fixed`：整个采集期间复用固定参考。
- `simultaneous_shared`：样品和参考共享同一时刻的光源状态。
- `delayed`：使用相对样品存在时间延迟的参考。
- `periodic`：按设定周期更新参考并在间隔内复用。

## 汇总结果

| reference_mode | runs | fit_success_rate | cavity_bias_nm | cavity_mae_nm | cavity_rmse_nm | cavity_p95_abs_error_nm | mean_residual_rmse |
|---|---|---|---|---|---|---|---|
| none | 20 | 1 | -5.636149e-05 | 0.001634 | 0.001983 | 0.003486 | 0.004351 |
| fixed | 20 | 1 | -1.311581e-05 | 0.000289 | 0.000391 | 0.000785 | 0.001783 |
| simultaneous_shared | 20 | 1 | -1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 1.818989e-09 | 1.865798e-11 |
| delayed | 20 | 1 | -1.361050e-05 | 2.698059e-05 | 3.418781e-05 | 6.550666e-05 | 0.000307 |
| periodic | 20 | 1 | -5.557308e-05 | 0.000184 | 0.00025 | 0.000561 | 0.001705 |

## 本目录结果摘要

- RMSE 最低模式为 `simultaneous_shared`，腔长 RMSE 为 `1.818989e-09 nm`。
- simultaneous_shared 是理想共享状态上限，未包含实际双通道响应差、参考臂色散和同步误差。
- 所有配置幅度均为 simulation assumption，不能直接作为实际仪器指标。
- 本报告由当前目录 CSV/manifest 重建，替代原先已经丢失为问号的中文模板。

## Figures

- ? `monte_carlo_error_summary.png`?`noise_sensitivity_curves.png` ? `reference_mode_comparison.png` ????? checkout ?????? CSV ? manifest ?????????????????
- ??????????????????????????????????????? `monte_carlo_summary.csv`?`sensitivity_summary.csv` ? `reference_comparison_summary.csv` ???
