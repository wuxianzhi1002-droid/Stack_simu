# 五 ROI 对称差分倾角初始化复现说明

本版本在全局搜索所选的每个局部候选上尝试一次倾角更新。历史批次的数据、已执行脚本和远程作业均为只读输入。新增 `run_inverse_v3.py`、`roi_difference_init.py` 和 `replay_roi_difference_init.py`。

## 本地 CPU 对照

从仓库根目录执行。

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 -u work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/replay_roi_difference_init.py --count 1
```

- 环境为 Windows CPU、Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1。
- 输入为 `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/` 下的冻结模型、仪器校准和 `collection_20261021_111120/` 中的 `observations.npz`、参考通道校准及原反演 manifest。由归档的 `local_candidates.json` 读取按原 RMSE 排序的候选起点。使用相同命令与 `--count 8 --init-only` 可只回放八个候选的单步更新。重放时不读仿真真值。
- 角度差分步长为 `1e-7°`，单步最大修正为 `0.002°`。联合精修沿用七参数边界、尺度、中心差分和终止容差，每条局部拟合上限为 100 次函数评估。回放是确定性的，没有随机数。
- 输出为 stdout 中的 JSON Lines，每个候选一行，包括开关对照、实际局部初值、残差判据、参数、RMSE、局部迭代和前向候选数。代码保留完整的七参数预测。

## 新批次入口

在新的、已准备好冻结模型与仪器数据的部署目录，复用原 `code/`、`frozen/` 和 `data/` 目录关系，将 `run_inverse_v3.py` 和 `roi_difference_init.py` 放在 `code/`，与被冻结反演的 `inverse_backend_v2.py` 等依赖并列。执行环境沿用原 CUDA 反演配置和 CuPy。示例命令从部署目录执行，使用新的输出目录。

```bash
python -B -u code/run_inverse_v3.py --observations data/observations.npz --instrument data/known.json --output output/inverse_v3 --generations 40 --local-nfev 100 --seed 2026102101
```

开关默认启用。添加 `--no-roi-difference-init` 可在同一版入口上做对照。输出 `manifest.json` 记录配置，`local_candidates.json` 记录试探步长采用后的 `local_start` 和差分初始化诊断，七参数联合优化结果仍按全谱 RMSE 排序。

本次集成范围是新版七参数解算器入口。验证依据为本地诊断回放。原网页入口和已部署云端入口沿用各自的历史版本。


## 实际验证

L2 数值验证使用归档中 RMSE 最低的候选起点完成一次完整 CPU 开关对照。初始倾角从零更新为 βx = 0.0008024201°、βy = 0.0006002317°，五路全谱均方残差从 1.12924e−4 降至 1.26565e−5，下降 88.79%。

| 指标 | 关闭初始化 | 启用初始化 |
| --- | ---: | ---: |
| 最终联合 RMSE | 1.6472949564333e−4 | 1.6472949564337e−4 |
| 优化器报告的局部函数评估次数 | 6 | 6 |
| 实际计算的前向候选数，含初始化 | 105 | 96 |

完整七参数拟合均成功收敛。四层膜厚最大结果差为 6.19e-9 nm，腔长结果差为 1.93e-9 nm。原批次的八个候选均完成初始化单步检查，均满足双残差接受判据。另七个候选的联合精修对照未纳入此次验证。前向候选数的减少仅在上述完整对照中得到验证，正式 CUDA 全局入口未运行。
