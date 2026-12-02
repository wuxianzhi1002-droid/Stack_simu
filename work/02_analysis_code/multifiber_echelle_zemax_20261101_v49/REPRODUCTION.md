# v44复现说明

任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。

## 运行

在仓库根目录用现有 `POP_V2` 环境执行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v49/screen_prism_layout_full_source.py'
```

## 输入和冻结身份

- v43结果：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/native_physical_bundle_{200,400,600}nm.npz`。
- 棱镜布局/向量折射函数：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v18/layout_geometry.py` 与 `optimize_layout.py`。
- 起始几何布局、离面光栅坐标变换与上游面表：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v19/optimize_conical_layout.py`。
- 使用完整37个芯面面积节点×61个NA方向节点×5路，并仅在200/400/600nm三个代表波长上作几何预筛；不做Zemax调用、PSF或谱线资格。
- 级次从v43审计报告对应波长记录读取；随机种子：差分进化 `20261102`；边界及变量顺序写在代码和输出JSON。
- 输出：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v44/`。该脚本拒绝覆盖已有输出。

## 环境和验证状态

- 依赖：现有 `POP_V2` Python、NumPy、SciPy；具体版本以执行环境实测记录为准。
- 代码应先做Python语法检查，再执行。逐代检查点保存在`checkpoint.json`，启动/完成状态保存在`continuation.json`；输出记录入口/复现/输入/依赖SHA、种子、样本数、优化参数、实体碰撞及正向传播状态。
- 几何预筛执行成功不等于Zemax实体审计、连续全源资格、衍射或0.020nm线宽通过。候选须在独立原生版本中重新建模并检查首挡、折射/反射、共同固定探测器以及每段正向传播。
