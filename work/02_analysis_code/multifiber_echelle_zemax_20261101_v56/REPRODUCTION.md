# v56 原生 Huygens 中心芯点试算

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。

## 范围

从 v55 已通过的源瞳门模型出发，在 400 nm、固定级次 56、中央光纤芯中心（object height `[0,0]`）运行 OpticStudio 原生 Huygens PSF；比较 64×64 与 128×128 瞳采样。保留未归一化数据、CFG、文本结果和独立几何射线命中的固定探测面主光线坐标。使用 `UseCentroid=False`，不把每个点源的 PSF 人为重心对齐。

此试算仅检查原生分析接口、结果网格导出及中心点坐标记录。它不是完整 400 μm 芯面的非相干响应、9 μm 像元面积积分、LSF 或 FWHM 资格；也没有把中心点的点扩散响应当成整根光纤的线宽。

## 冻结输入

- v55 源瞳模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v55/v53_source_pupil_gate.zmx`
- v55 门控记录：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v55/source_pupil_gate.json`
- v53 原生几何记录：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/native_candidate_replay.json`
- 本代码会在启动 OpticStudio 前核验 TASK_ID/REPORT_ID、v55 三波长瞳门、v53几何门及模型 SHA256，并拒绝已有 OpticStudio 进程。

## 环境与运行

- OpticStudio 2024 R1 / 本机 ZOS-API。
- Python：`D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`，使用该既有环境，不安装或修改依赖。
- 仓库根目录 PowerShell 命令：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v56/run_native_huygens_pilot.py'
```

## 输出

所有新输出只写入 `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v56/`；独立重存模型在 `work/01_simulation_models/multifiber_echelle_zemax_20261101_v56/`。原输入、v53和v55均不覆盖。运行实际状态、错误、模型与源码哈希记录在 `native_huygens_pilot.json` 和 `continuation.json`。

## 验证解释

64/128 瞳采样的峰值/原始和差异仅是小试诊断，不构成收敛资格。不得只凭本试算宣称 FWHM≤0.020 nm；完整任务仍需完整圆芯源节点积分、PSF绝对位置对齐验证、像元面积积分、提取 LSF、采样/视场/芯面积分收敛及逐谱段最差线宽。
