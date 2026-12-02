# 原生格与 PEC 有限扫描复现说明

Windows、Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4，纯 CPU；固定 OPENBLAS_NUM_THREADS=1、OMP_NUM_THREADS=1；无随机数。以下路径仅为示例，输出目录必须不存在，评分输出文件必须不存在。以仓库根目录运行；保留原 [盲搜索复现说明](REPRODUCE.md)。

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/native_refine_v1.py C:/new/native C:/saved/fit_v2/blind_fit.json
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/finite_scan_v1.py C:/new/finite_first C:/new/native/results.json
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/finite_scan_v2.py C:/new/finite_2x C:/new/native/results.json
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/finite_scan_4x_v1.py C:/new/finite_4x C:/new/native/results.json C:/new/finite_2x/finite_scan.json
python -B work/02_analysis_code/fts_5roi_inverse_20261127_v1/score_native_v1.py C:/new/native/results.json C:/new/finite_2x/finite_scan.json C:/new/score.json
```

实际均已运行；主观测和4×对照的路径、SHA、已知材料/几何依赖见主报告和原复现说明。PEC 前向只从各聚合 NPZ 读取 `reference_cross_slow` 与 `slow_opd_m`，硬编码公开8个留出波长；名义权重为 `oap_corrected_fullband_inverse_20261021_v1/data/instrument.npz`，哈希和85节点哈希保存在有限扫描 JSON。4×和2×均未做Filon端点修正。评分脚本验证本次拟合文件固定SHA，跨环境重跑浮点序列可能导致哈希不同，须以新版本先封存、审计再评分，不能跳过验证。绘图脚本 `summarize_native_v1.py` 的首参数为包含 `native_refine/`、`finite_scan_v2/`、`finite_scan_4x/` 的父目录，第二参数为新输出目录。源数组未改动。
