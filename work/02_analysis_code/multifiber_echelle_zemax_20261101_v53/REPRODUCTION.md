# v53 原生回放复现说明

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。

## 用途和边界

本版将 v49 的固定棱镜/相机候选实际写入本机 OpticStudio 序列模型，并用 v43 保存的完整圆芯/NA 样本，在 200、400、600 nm 和对应固定级次作原生几何回放。检查面间首挡、实体棱镜体、真实反射/Snell/光栅方向、正向传播、上游原生几何复现及共同固定探测器。v49 搜索器未收敛；其候选只作为需要独立验证的几何起点。

此版不计算 Huygens PSF、9 μm 像元二维面积积分、LSF/FWHM、全带覆盖或串扰资格；不得将几何通过写成 0.020 nm 通过。

## 输入与冻结身份

- v49 候选：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v49/full_source_prism_search.json`。
- v43 固定上游报告：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/biconic_physics_and_dispersion.json`。
- v43 原生样本：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/native_physical_bundle_{200,400,600}nm.npz`。
- v41 冻结材料/Sellmeier 字典来源：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/native_biconic_replay.json`。v43 审计只保留材料名和 catalog SHA；入口要求 v41 字典哈希与 v43 一致，并再次读取本地玻璃目录校验。
- v20 原生建模入口及其锁定依赖链：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v20/run_native_candidate.py`、v13/v10/v9/v8。
- v43 物理定律/首挡审计函数：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v43/audit_native_biconic.py`。
- 输入 SHA、依赖 SHA、Zemax 模型 SHA 和固定几何 SHA 写入 v53 结果与清单；运行前须读取实际文件哈希核对，不得仅凭目录名认定版本。

## 运行环境与命令

在仓库根目录，以已有 OpticStudio `POP_V2` Python 环境运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v53/replay_v49_candidate_native.py'
```

依赖：本机既有 Python 3.11 环境、NumPy、SciPy、pythonnet、OpticStudio 2024 R1 与现有 ZOS-API 许可；不安装或升级组件。入口先检查 OpticStudio/Zemax 进程，若发现任何同类进程就拒绝启动，不关闭他人实例。脚本仅关闭由本次入口创建的自有应用。

## 固定设置及输出

- 每波长 11,285 条上游保存射线：37 个圆芯面积节点 × 61 个 NA 方向节点 × 5 路。
- 固定级次从 v43 对应波长的已记录审计读取：200 nm 为 m=111，400 nm 为 m=56，600 nm 为 m=37；不对每条光线/每个级次移动实体。
- 使用 v49 的同一套面/实体候选和 8192×8192、9 μm 固定探测器。
- 原生模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v53/native_v49_fixed_structure_replay.zmx`。
- 原生数组、逐面表、物理定律/首挡汇总、continuation 与 manifest：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/`。

## 验证解释

模型保存后重新打开并比较固定几何 SHA；各波长重新设定波长和固定级次，几何 SHA 必须不变。native replay 与 v43 的 R1/R2/C/Echelle 交点和入射方向另作比较。实体/光程审计使用实际连续线段和棱镜凸包；失败记录保留，不能据此直接判整个允许设计分支不可能。即使本门通过，也只允许继续到原生完整芯 Huygens/像元面积积分门，不代表最终光谱仪资格。
