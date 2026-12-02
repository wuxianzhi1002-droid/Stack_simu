# v60 五路完整纤芯 37 节点原生 Huygens（400 nm）

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。

## 目的和范围

沿用同一固定候选，对五根完整直径 400 μm 圆芯的 37 个等面积权重源点（每路共 37 点）逐点计算 OpticStudio 原生 Huygens PSF：200/400/600 nm 中本轮先做 400 nm、固定级次 56。空间节点取自 v43 源包，但仅复用源点 XY 及其由61个瞳射线权重合成的面积权重；v43 的旧几何轨迹不复用。每个源点独立原生计算瞳/像面响应，`UseCentroid=False`，保留 Huygens 文本、CFG、强度数组、主光线坐标和模型。

绝对坐标基准已由 v57/v59 对照：Huygens 文本“中心坐标”与固定探测面主光线坐标一致；API `Grid.Values` 的 axis 0 对应像面 Y，axis 1 对应像面 X，正向与文本质心偏移吻合。逐源 PSF 在该坐标下做非相干强度累积，再以固定探测器像元边缘为原点做每像元 18×18 的 0.5 μm 中点面积积分。随后用同一级次 `λ±0.005 nm` 的中心主光线差分得到一个初步的 400 nm 投影 LSF/FWHM。

## 当前局限

这是进入完整芯面计算的第一阶有限空间采样，37→91 节点收敛尚未完成；瞳、像面、子像元网格、PSF窗口、色散差分步长均未做收敛比较；也只算一个波长、一个级次，不能代表全带 0.020 nm 资格。线型以固定像元栅格内沿局部色散方向投影的总功率定义，需在后续版本固定/验证提取口径。超出 PSF 数据窗口的翼部不重新归一化，边缘和能量保留比例都会报告。

## 冻结输入

- 固定 Zemax 模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx`
- 输入源节点：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/native_physical_bundle_400nm.npz`
- 源瞳门：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v55/source_pupil_gate.json`
- Huygens绝对坐标/场偏移：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/field_shift_validation.json`
- 数组轴审计：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59/grid_axis_audit.json`
- 固定结构物理门：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/native_candidate_replay.json`

入口逐项校验任务身份、输入SHA、上游门控、37点×61瞳点关系、节点在完整圆芯内、面积权重和为1，以及固定探测面坐标系。发现已有 OpticStudio 进程会拒绝启动。输出只写 v60 新目录。

## 环境和命令

- Ansys Zemax OpticStudio 2024 R1 / 本机 ZOS-API。
- Python：`D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`，不安装/更新依赖。
- 从仓库根目录运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v60/run_full_core_huygens_400nm.py' 2>&1 | Tee-Object 'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/local_run.log'
```

## 输出

- 固定模型另存：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v60/fixed_v57_37node_full_core_400nm_order56.zmx`
- 单点原生 PSF/CFG/文本：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/`
- 五路稀疏像面像元响应：`pixel_integrated_fiber{1..5}_400nm_order56.npz`
- 主报告/检查点/文件SHA：`full_core_huygens_400nm.json`、`continuation.json`、`delivery_manifest.json`

文件均按 `delivery_manifest.json` 的实际SHA核对。执行成功仅指当前节点集生成完毕，不等同于数值收敛、全带覆盖或FWHM合格。
