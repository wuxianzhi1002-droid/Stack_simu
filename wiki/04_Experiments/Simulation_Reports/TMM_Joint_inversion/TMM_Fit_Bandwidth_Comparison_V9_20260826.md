---
type: experiment
status: draft
created: 2026-08-27
updated: 2026-08-30
sources:
  - ../../../../work/02_analysis_code/compare_fit_bandwidth_v9.py
  - ../../../../work/04_results_and_datasets/static_stackrt_v9_20260826_111637/simulation_manifest.json
  - ../../../../work/04_results_and_datasets/tmm_fit_bandwidth_comparison_v9_20260826_122414/analysis_report.md
  - ../../../../work/04_results_and_datasets/tmm_fit_bandwidth_comparison_v9_20260826_122414/analysis_manifest.json
tags:
  - experiment
  - stackrt
  - tmm
  - inversion
  - bandwidth
  - v9
---

# V9 固定中心拟合波段宽度对比

## 一句话结论

这组对比说明：在 `Air=100.0` 的 v9 数据口径下，缩小拟合波段可以让局部光谱 RMSE 更低，但并不能稳定带来更好的 Air 与膜厚参数精度；因此不能把“窄带拟合看起来更贴谱”直接解释成“反演更准”。

## 数据口径

- 数据集：`../../../../work/04_results_and_datasets/static_stackrt_v9_20260826_111637/`
- 生成脚本：`../../../../work/01_simulation_models/01_Lumerical_Workflow/main_v9.py`
- 对比脚本：`../../../../work/02_analysis_code/compare_fit_bandwidth_v9.py`
- 结果目录：`../../../../work/04_results_and_datasets/tmm_fit_bandwidth_comparison_v9_20260826_122414/`
- 注意：
  - `simulation_manifest.json` 里 `LAYERS` 的 Air 为 `100.0`
  - 这不是 `2026-08-17/19` 那条 `1 mm` 长腔 v9 主线，应单独管理

## 实验设置

- 窗口宽度：`20 / 40 / 60 / 80 / 100 / 130 / 160 / 200 / 240 / 280 / 320 nm`
- 噪声 case：`clean` 与 `absolute_accuracy_low`
- 反演轴：只用 `estimated_calibrated_wavelengths`
- 公平性：
  - 同一 realization 在不同窗口下共享 optimizer seed 和 Latin-hypercube 初始总体
  - 真值只在拟合结束后读取，不参与起点、残差或排序
- 优化设置：`global_popsize=8`、`global_maxiter=40`、`multistarts=8`、`max_nfev=600`、`stride=1`、`global_stride=2`、`seed=20260810`

## 关键结果

### clean

- Air MAE 最小：`200 nm`，`0.000363427 nm`
- film MAE 最小：`280 nm`，`2.23091e-06 nm`
- Angle MAE 最小：`200 nm`，`0.000838174 deg`
- `160 / 240 / 320 nm` 在这一次 clean realization 上没有成功收敛

解释：

- `clean` 只有 1 个 realization，这是一组确定性配对结果，不代表分布统计
- 即便在 clean 条件下，也没有一个窄窗口同时优于完整 `320 nm` 的 Air 与 film MAE

### absolute_accuracy_low

- Air MAE 最小：`200 nm`，`4.6957 nm`
- film MAE 最小：`320 nm`，`4.41905 nm`
- Angle MAE 最小：`240 nm`，`0.0310576 deg`
- 所有窗口成功率都是 `100%`
- 边界命中率普遍在 `80%` 到 `100%`

最重要的对照：

- `20 nm` 窗口的标准化光谱 RMSE 为 `0.00426415`，明显低于 `320 nm` 的 `0.0361419`
- 但同一对比里：
  - Air MAE 从 `5.788 nm` 恶化到 `14.9662 nm`
  - film MAE 从 `4.41905 nm` 恶化到 `7.12803 nm`

这正是本页最关键的结论：局部谱形拟合更好，不等于参数反演更准。

## 当前解读

1. `200-240 nm` 一带在 `absolute_accuracy_low` 下看起来更平衡，但证据仍不足以支持“窄带优于全带”的普适结论。
2. `320 nm` 虽然标准化谱 RMSE 不占优，但在 film MAE 上仍是当前最佳。
3. 绝对波长准确度残差会被角度与膜厚边界补偿，导致 RMSE 和参数误差出现脱钩。

## 适用边界

- 本页只覆盖 `Air=100.0` 的数据集，不应直接外推到 `1 mm` 长腔 v9 主线
- 只比较 `clean` 与 `absolute_accuracy_low`
- 不包含对 `absolute_accuracy_medium/high`、`combined_*` 等更难 case 的稳定性结论

## 待确认问题

1. 是否把这条带宽对比线与 `1 mm` 长腔 v9 主线在命名和索引上彻底拆开。
2. 是否补更多 realization 和噪声 case，验证 `200-240 nm` 的“较平衡窗口”是否稳定。
3. 是否把“低 RMSE 不等于高参数准确度”上升为后续结果页统一采用的评估规则。
