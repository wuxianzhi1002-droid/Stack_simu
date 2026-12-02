# 复现说明

2026-11-10，一次系统参数分析；不运行COMSOL、Optiland原生模型或远程作业。

在仓库根目录，以 `D:/Users/wuxianzhi/anaconda3/python.exe -X utf8` 执行 `COMPUTATION.md` 中唯一的Python代码块。可用下面的Python入口从文档提取执行：

```python
from pathlib import Path
p=Path("wiki/01_Projects/Echelle_6mm_Parameter_Feasibility_20261110/COMPUTATION.md")
exec(compile(p.read_text(encoding="utf-8").split("```python\n",1)[1].rsplit("```",1)[0],str(p),"exec"))
```

依赖Python标准库与NumPy；实际版本和冻结来源SHA256见RESULTS.md。确定性计算，无随机采样/随机种子。stdout的JSON保存于RESULTS.md，不向work写入。当前范围只产生Markdown文档。

输入：旧版论文数学模型的纯函数、CaF2四项Sellmeier材料、COMSOL冻结处方（哈希与核对入口）。参数：6mm光束，200–600nm，7.5°离面角，13.5μm/2048²面阵；案例与网格范围以代码为准。按半整数边界唯一覆盖FSR。二维结果是理想角度模型和入口一阶Jacobian包络，未建新相机处方。

一维LSF为均匀非相干矩形狭缝、均匀圆瞳、像元矩形积分的传递函数近似，不是实际系统波前计算；只用于筛选。0.06nm最终验收需指定FWHM/双线准则并进行全带真实PSF及采样收敛验证。

验证：代码已实际执行；129/257点二维离散对照及一维输出步长减半的差异见RESULTS.md。仅支持本数学模型的内部数值检查；无新原生模型L1、无新系统L2/L3。旧工程只读、不恢复其他任务。
