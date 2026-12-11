# 第二阶段 OLS 分档位独立重绘图复现说明

## 1. 环境与依赖

- Python：`3.12.4`
- 核心依赖：`numpy 1.26.4`、`matplotlib 3.8.4`
- 线程环境变量：`$env:OPENBLAS_NUM_THREADS='2'`、`$env:OMP_NUM_THREADS='2'`

## 2. 脚本与只读输入

- 绘图脚本：`work/02_analysis_code/external_fts_stage2_mc_20261208_v2/plot_figures_ols_by_tier.py`（SHA-256：`8cd52b47a77055c2690a40bbc214d912a97fd0cd47eb55841f253819e3c6d57f`）
- 只读输入：`work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_summary.json`（SHA-256：`ca3f07f0d5421c81bad7707f93ec84ff6a62f9286a0a6e381a148aab7e38a87d`，未修改）

## 3. 筛选与绘图规则

- 统计口径：仅筛选 `reference == "theta_opt"` 且 `solver == "ols"`，每组展示 7 个反演参数的绝对误差 `OLS median` 与 `OLS q95`。
- 分档规则：按批次与扰动档位（`tier`）完全拆分独立出图（不将 `tier 1` 与 `tier 2` 混在同一张图中），并保留原始 `stage2_score_and_report.py` 与 `figures/*.png` 不变。
- 随机种子：无（确定性后处理绘图）。

## 4. 执行命令

在仓库根目录 `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu` 执行：

```powershell
$env:OPENBLAS_NUM_THREADS='2'; $env:OMP_NUM_THREADS='2'; python -B -u "work/02_analysis_code/external_fts_stage2_mc_20261208_v2/plot_figures_ols_by_tier.py"
```

## 5. 输出路径与验证状态

输出目录：`work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/figures/ols_by_tier/`

| 文件名 | 批次与档位 | SHA-256 |
| --- | --- | --- |
| `mc1_top6_errors_ols_tier1.png` | `MC-1` 第 1 档（6 组） | `ed385dbdab1df45dbddcb292315fcf0963ba39d733ef2c15350e7568b1f1dc9c` |
| `mc1_top6_errors_ols_tier2.png` | `MC-1` 第 2 档（6 组） | `e0b65a03529a6ed1528ec01ccb421a35bbe247a2d78bd2e9de7b8acc29ec44c1` |
| `mc2_combined_power_ols_tier0.png` | `MC-2` 第 0 档（1 组） | `9bbd59632b58e8905357a33d9f7b8dbcd2e003e0932a3175b3562c118ebe9f1b` |
| `mc2_combined_power_ols_tier1.png` | `MC-2` 第 1 档（4 组） | `057e6630c3f66d0c7e158c4d788766a0c77f07d0f4fe558851eb3ddbc08873b2` |
| `mc2_combined_power_ols_tier2.png` | `MC-2` 第 2 档（1 组） | `4b0c0fb7e391dfa57953f7241cf599d81efc112d8ff5578c6315c1b7084bca85` |
| `mc3_reference_strategy_ols_tier1.png` | `MC-3` 第 1 档（3 组） | `cba9554dcc93a2b9bf03f4b0e85da26174324628ccc03a88b8b0ab58fa271088` |
| `mc4_zpd_estimators_ols_tier1.png` | `MC-4` 第 1 档（30 组） | `a1b9cdc57b0037821836986009316e6685c8ef818792300fc94a5b4b081603f0` |

- 验证状态：L1 执行通过（退出码 `0`）且已逐张读取检查主要输出图像；底层数值来自已封存的第二阶段 L2 结果 `stage2_summary.json`。
