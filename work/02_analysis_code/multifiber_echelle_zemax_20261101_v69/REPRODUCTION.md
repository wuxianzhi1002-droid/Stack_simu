# v69：37 与 91 源点输出对照审计

## 目的与范围

只读审计既有 v60（每根纤芯 37 个等面积源点）与 v68（91 个源点）在 400 nm、56 级的 Zemax Huygens 及 9 μm 像元积分结果。程序校验两版交付清单、原始场文件和配置身份，比较固定探测器像元图、总功率、质心和投影 LSF/FWHM。它不连接 OpticStudio，不修改 v60/v68 文件，也不重新计算光学场。

**解释边界：**37 点与 91 点的确定性圆盘采样集合不嵌套，因此差异同时含样点数和样点位置变化，只能作为两种有限积分设置间的敏感性对照，不能称作严格的逐级嵌套收敛证明。范围仅为五路、400 nm、56 级；不是 200–600 nm 全带资格，也不是最终仪器线宽认证。

## 环境与命令

使用已有 `POP_V2` Python 环境的 NumPy；不安装依赖。

从仓库根目录运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v69/audit_source_quadrature_37_vs_91.py'
```

输入：

- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v68/`

输出另存到：

- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v69/source_quadrature_37_vs_91_audit.json`
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v69/fiber_37_vs_91_comparison.csv`
- 同目录 `delivery_manifest.json`

脚本拒绝覆盖已有非空结果目录。当前验证状态须以实际生成审计 JSON 及其清单为准；不得仅凭脚本退出码推断科学资格。
