# 本机复现说明

Windows Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4；CPU，建议 OPENBLAS_NUM_THREADS=1，OMP_NUM_THREADS=1。无随机数。所有入口要求输出目录不存在。使用仓库根目录运行（下面示意路径需替换成新目录）：

```powershell
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/audit_blind.py C:/new/audit
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/blind_fit_v1.py C:/new/fit_v1
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/blind_fit_v2.py C:/new/fit_v2
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/score_v1.py C:/new/fit_v2/blind_fit.json C:/new/score.json
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/assess_v1.py C:/new/assessment C:/new/fit_v2/blind_fit.json
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/sensitivity_v1.py C:/new/sensitivity C:/new/fit_v2/blind_fit.json
```

评分和诊断入口固定验证本次拟合 SHA；不同环境浮点结果字节可能不同，此时应审计并独立封存新哈希，再在新版本入口评分，不能跳过验证。依赖原仓库 `bundle/frozen/interfaces.py` 中材料函数、`bundle/code/model.py` 的 center_carrier、已知几何 `collection_20261021_111120/data/known.json`、主/对照 NPZ；拟合不读取生成配置，评分入口才读取。实际各入口均已运行；模型为点频 13 路面积平均代理，未做 FTS 复传递。所有原始数据保持不变。
