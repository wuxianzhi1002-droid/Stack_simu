# 复现

仓库根目录，本机 Windows Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Optiland 0.6.2、Matplotlib；不调用 GPU/远端。输入与代码哈希在结果目录 `source_sha256.json`。

```powershell
$py='.\work\06_environment\open_optics_validation_20261001\Scripts\python.exe'
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/trace_500.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/trace_band.py
$env:ROI_OUTPUT_SUBDIR='snr_v2'
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/evaluate_v2.py
Remove-Item Env:ROI_OUTPUT_SUBDIR
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/verify_v2.py
& $py -B -X utf8 work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/broadband_v2.py
```

腰斑对照用 `evaluate.py` 设置 `ROI_WAIST_MM=0.025`、`ROI_OUTPUT_SUBDIR=waist25um`，和 0.050、`waist50um`。确定性计算无随机数；独立噪声控制使用固定种子 20261130。脚本覆盖本任务同名结果，`trace_band.py` 跳过已存在节点；需保留既有结果时先更改输出位置。宽带 v1 与单色 v1 是已知有误的历史对照，不作为最终估计。详情见中文报告。

## 单色对照折线图

在仓库根目录运行以下命令，将同一图重建到临时目录的空闲文件名。省略 --output 时使用项目内的正式图路径。

```powershell
& ./work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/02_analysis_code/michelson_five_roi_fringe_20261130_v1/plot_monochromatic_controls.py --output (Join-Path $env:TEMP 'monochromatic_controls_reproduced.png')
```

运行环境为 Windows、项目 Python 和 Matplotlib 3.8.4，中文字体使用微软雅黑。图的输入为本项目结果目录下的 `snr_v2/monochromatic_results.csv` 与 `snr_v2/snr_photons.csv`，输出为同目录 `monochromatic_controls.png`。四个离散波长、每种对照五芯，光子数取每相位 10 ms、振幅 SNR=5 的结果。绘图为确定性汇总，无随机种子。脚本已运行，两项极值及对应 ROI 与原报告 16 行逐项一致。
