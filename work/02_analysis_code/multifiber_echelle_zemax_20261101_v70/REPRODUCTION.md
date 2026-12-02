# v70：37 与 91 源点输出对照审计

## 目的与范围

只读审计既有 v63（每根纤芯 37 个等面积源点、256×256瞳）与 v68（91 个源点、256×256瞳）在 400 nm、56 级的 Zemax Huygens 及 9 μm 像元积分结果。程序校验两版交付清单、原始场文件和配置身份，比较固定探测器像元图、总功率、质心和投影 LSF/FWHM，并检查像元坐标落在同一固定探测器网格。它不连接 OpticStudio，不修改 v63/v68 文件，也不重新计算光学场。

**解释边界：**两版共同记录的光学/Huygens设置必须一致；37 点与 91 点的确定性圆盘采样集合不嵌套，因此差异同时含样点数和位置变化，只能作为两种有限积分设置间的敏感性对照，不能称作严格的逐级嵌套收敛证明。范围仅为五路、400 nm、56 级；不是 200–600 nm 全带资格，也不是最终仪器线宽认证。

## 环境与命令

使用已有 `POP_V2` Python 环境的 NumPy；不安装依赖。从仓库根目录运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v70/audit_source_quadrature_37_vs_91.py'
```

输入：

- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v63/`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v68/`

输出另存到 `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v70/`：

- `source_quadrature_37_vs_91_audit.json`
- `fiber_37_vs_91_comparison.csv`
- `delivery_manifest.json`

脚本拒绝覆盖已有非空结果目录。应核对实际审计JSON与交付清单；进程退出码本身不代表科学资格通过。
