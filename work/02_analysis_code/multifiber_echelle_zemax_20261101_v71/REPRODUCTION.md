# v71：181节点/纤芯原生Huygens

## 目的与范围

按既有P2方案，在固定v57 Zemax处方、400 nm/56级、五根完整直径400 μm圆芯上，将相同 `nc.disk(n)` 等面积金角圆盘规则提高到每纤181个节点，逐节点运行OpticStudio原生Huygens PSF。保持256×256瞳、256×256像面、0.5 μm像面采样、非归一化以及固定9 μm像元积分。预计总计905个原生场点。

该规则与37/91点集合不嵌套；与既有结果比较只能说明有限节点密度设置的敏感性，不能据此称严格收敛。只运行400 nm/56级，不是全带资格或最终0.020 nm认证。本版本不更改既有模型、结果或网页。

## 运行命令和环境

从仓库根目录运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v71/run_181node_core_huygens_400nm.py'
```

使用现有 `POP_V2`（NumPy、SciPy、pythonnet及本机ZOS-API）；不安装依赖。入口启动前检查OpticStudio进程并在结果目录保存每场回执、CFG/TXT/NPZ、continuation、模型及清单。出现输出时应以完整continuation、字段数和manifest核对实际完成状态，而非只看进程返回码。

输入来源：v55源瞳门、v57场偏移与固定Zemax模型、v59网格轴审计、v43完整芯物理源包、v53固定几何门及v63 37节点对照报告。新增模型、输出、代码及配置均在 `work/01_simulation_models/`、`work/04_results_and_datasets/` 与 `work/02_analysis_code/` 同名v71目录内。
