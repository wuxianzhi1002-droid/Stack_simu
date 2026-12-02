# v57 多视场原生 Huygens 网格偏移诊断

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。

## 目的和范围

沿用 v56 保存并重新生成的固定候选，在 400 nm、衍射级次 56 下计算五个 400 μm 纤芯中心和中央光纤一个 +x 边界点的 OpticStudio 原生 Huygens PSF。采用同一 128×128 瞳采样、256×256 像面网格、`ImageDelta=1.0`、不归一化及 `UseCentroid=False`。另以直接原生几何追迹记录各源点主光线在固定探测面上的全局/局部坐标。

该诊断用于确认不同物方视场的原生 PSF 网格如何随源位置变化，不会将输出加成整根光纤响应，也不计算像元面积积分、LSF或线宽资格。数组坐标轴按 API 返回的网格元数据逐项存档；代码对数组轴方向的矩估计是假设性诊断，不用于移动或求和。

## 冻结输入

- v55 源瞳门模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v55/v53_source_pupil_gate.zmx`
- v56 中心芯点 Huygens 模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v56/v55_source_pupil_huygens_pilot.zmx`
- v56 试算报告：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v56/native_huygens_pilot.json`
- v55 瞳门报告：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v55/source_pupil_gate.json`
- v53 原生几何报告：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/native_candidate_replay.json`

运行入口在启动 OpticStudio 前校验任务身份、输入文件哈希、上游门控，并检查是否已有 OpticStudio 进程；发现已有进程即拒绝启动。代码会把所有修改后模型另存 v57，不改写旧模型/旧结果。

## 环境和执行命令

- OpticStudio 2024 R1 / 本机 ZOS-API。
- Python：`D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`，使用现有环境，不安装或更新依赖。
- 仓库根目录 PowerShell：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v57/validate_huygens_field_shifts.py'
```

## 输出和验证边界

- 模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx`
- 结果、CFG、原生文本、NPZ、检查点及清单：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/`
- `field_shift_validation.json`/`continuation.json`记录实际执行状态、错误、主光线全局/探测器局部坐标、原生PSF网格字段和每个输入哈希；`delivery_manifest.json`逐文件给出大小和SHA256。

此处的视场/芯边点有限采样不能替代圆芯面积积分。即使网格偏移关系看起来可按主光线平移，也必须继续验证两轴、采样和绝对像面坐标，再做完整芯面强度非相干积分、真实9 μm像元面积积分、LSF/FWHM和收敛比较。
