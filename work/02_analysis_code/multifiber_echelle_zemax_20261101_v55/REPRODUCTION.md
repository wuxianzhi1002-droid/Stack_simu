# v55：在 v53 固定物理结构上检查原生物方 NA / 瞳设置

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。

## 目的与范围

v54 读取 v53 原生固定结构，在本机 OpticStudio 中设定物方 NA=0.00625、物方远心、R1 为光阑、Object Height 场和径向 1.8 mm 归一化。对 5 个纤芯中心和每个 0.4 mm 圆芯的 4 个基数边界点，在 200/400/600 nm、固定级次下用 7 个归一化瞳点核射线方向/错误码，并与相同物点、相同方向余弦的 DirectUnpol 射线命中位置比较。

这只是 PSF 前的源瞳设置门；并未运行 Huygens、未做圆芯面积非相干强度积分、未做像元积分或 FWHM。

## 输入及环境

- 固定原生模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v53/native_v49_fixed_structure_replay.zmx`。
- 核验报告/固定表：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/native_candidate_replay.json`。
- 已知正确源瞳接口的历史只读参照：v31/v34；v54 重新对 v53 模型做实际测试，不沿用旧模型通过结果。
- 环境：既有 OpticStudio 2024 R1 / ZOS-API、`D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`；不安装环境。

## 执行

仓库根目录运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v55/validate_v53_huygens_source_pupil.py'
```

脚本执行前拒绝任何现有 OpticStudio 进程，只关闭本入口创建的实例；代码、依赖、输入、模型和原始射线输出按 SHA256 记录。门槛为主光线 NA<1e-5、瞳边界实际 NA 与 0.00625 相差不超过 1%、所有归一化/DirectUnpol 错误与渐晕码为零、每条对应命中点差<1e-6 mm；固定实体几何在保存/重开后须保持同 SHA。

输出：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v55/`；自有瞳门模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v55/v53_source_pupil_gate.zmx`。

通过只表示可基于该源瞳定义继续 Huygens 接口/完整芯积分；不表示线宽或全谱资格。
v55 是 v54 瞳门版本的独立几何哈希诊断副本：它保留 v53 报告哈希是否逐字匹配，并额外逐面比较实际导入/重开模型中的全局位置、姿态、曲率、圆锥常数、材料和口径。仅当逐面数值属性在记录容差内一致时才继续瞳射线检查。v54 的哈希差异及失败记录不覆盖。

