# 单线与双线核验复现

在仓库根目录 PowerShell 中运行：

```powershell
$env:OPENBLAS_NUM_THREADS='1'
python work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/lines/line_check.py
```

本次环境：NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4；无随机数、无随机种子。代码读取同级 `scan_motion_v2.py` 的光线及插值定义，以及其引用的 geometry、mapping 和 ray trace JSON；不执行原脚本的扫描计算部分，也不使用样品反射结构。参数：OPD ±8 mm、80 nm 间隔、五芯、401 个单线点、101 对带内间隔 0.06 nm 双线、相同入射交叉谱相位、256 点积分和 2401 点连续响应网格。输出写入 `work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1/lines/`，重新运行将覆盖该目录内同名派生结果，原始模型和数据不改写。

本次已成功执行并输出 CSV 与图；九个偏移处与实际离散 DTFT 的比较见结果 CSV。限定结论、验证范围与带边说明见 `wiki/01_Projects/Michelson_Five_ROI_Spectrum_20261130/线型核验.md`。没有进行真实仪器、噪声或任意相位验证。

## 实干涉图对照

相同环境、根目录运行 `python work/02_analysis_code/michelson_five_roi_spectrum_20261130_v1/lines/real_fft_check.py`。复用 `line_check.py` 定义、输入和参数；额外计算蓝端 200/200.06 nm 双线、红端 599.94/600 nm 双线及 600 nm 单线，五芯，恒定背景为任意归一化值 10；无随机数。输出同一结果目录 `real_fft_comparison.csv` 和 `real_fft_bins.csv`，重复运行覆盖同名派生文件。本次执行成功，15 条件的频点对照及限制见报告。
