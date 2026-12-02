# 本机复现（进行中）

本任务在仓库根目录、本机 CPU 上运行。环境为 Windows、Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1 和 Optiland 0.6.2。源文件为 EQ-99X 数字化表与 `oap_real_reflection_field_20261021_v1/fields_06` 或冻结原生节点的 OAP 孔前/孔后 ZBF；不将旧 RF 或旧样品回光作为照明。

```powershell
$py='.\work\06_environment\open_optics_validation_20261001\Scripts\python.exe'
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/make_bs_modes_v2.py --wavelength 400
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/audit_lct_all.py --wavelength 400
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/lct_ray_wave_control_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/gh5_lct_fast_v4.py --wavelength 400
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/gh5_refscan_v4.py --wavelength 200
```

需事先运行对应波长 `audit_ref_scan.py` 才能执行扫描。25空间点×2偏振按固定概率相加，不使用随机数。GH脚本每5模式保存含代码与元数据哈希的检查点，输入改变时拒绝恢复。新运行只应写入独立新目录，避免覆盖现有结果。

**版本警告：** `lct_polar_dynamic.py` 使用了错误的 B⁻ᵀ 频率映射；其结果和 `frame_v3` 下的五芯及谱结果不得用于验收。正确核为 `lct_polar_corrected_v4.py`，正确结果位于 `corrected_v4`。源复场在 `corrected_v2`，加载时需进行右手坐标变换；相应计算由 v4 脚本处理。历史直接积分对照无法检出转置错误，新的射线—波动控制保存于 `lct_ray_wave_control_400.json`。

本说明为中间检查点，未证明完整波段、真实多模耦合或硬件性能。参数、状态及未通过对照见项目状态文件。

当前修正核的独立留出与完整节点队列：

```powershell
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/spectral_holdout_v4.py --train 209 219 229 239 --holdout 224
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/node_driver_v4.py 334 364
```

宽带、噪声与线型脚本后缀为 `_v4`；仅在其全部输入节点检查完毕后运行。源节点及参考扫描应使用日志与哈希校验，不能将 v3 的相同文件名混入 v4。

元数据勘误：`lct_200_crop_v4_2_1_1.json` 的旧 definition 文本误写为中心点/x；按脚本源文件和目标文件共同的参数构造、`field_interface_200.json` 映射，该结果实际为 GH5 2_1 节点、偏振索引 1（y）。原始文件保留不改，独立勘误、原文件 SHA-256 和复现参数见 `lct_200_crop_v4_2_1_1_metadata_erratum.json`。

## 已运行的宽带和复谱命令（v4）

```powershell
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_diagnostic_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_diagnostic_snr_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_stage1_workpoints_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_dc_correct_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_truth_noise_dc_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/spectral_availability_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/window_weakpoints_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_offgrid_control_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_half_step_control_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/line_controls_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/line_controls_extra_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/line_controls_halfopen_v4.py
```

命令写入固定结果目录；复验前应将目录参数改为新隔离版本以保留历史结果。输入字段与哈希见 `corrected_v4/manifest_v4.json` 和各 `field_interface_*.json`。固定随机种子 20261201；光子噪声来自样品与标准镜两次独立随机扫描。已检查单色、离格频率、有限窗直算和离散线型；GH5 源积分、全部模式 NA、实测绝对效率及器件噪声尚未验证。

## 204 nm 留出及加点敏感性

```powershell
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/node_driver_v4.py 204
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/spectral_holdout_v4.py --train 200 209 214 219 --holdout 204
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/holdout_standard_204_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_refined_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_snr_refined_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_dc_refined_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_truth_noise_refined_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/spectral_availability_refined_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/window_weakpoints_refined_v4.py
& $py -B -X utf8 work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/compare_204_refinement_v4.py
```

先保存独立留出，然后使用该节点开展后处理；新旧版输出分别在 `eq_band_refined_v4` / `eq_band_dc_refined_v4` 和 `eq_band_diagnostic_v4` / `eq_band_dc_corrected_v4`，运行前更换输出目录以保护历史。204 nm 的动镜包络沿用原有节点插值。
