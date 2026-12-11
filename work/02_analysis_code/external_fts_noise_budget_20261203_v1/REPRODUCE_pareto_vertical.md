# 第一阶段竖版帕累托图独立复现说明

## 1. 环境与依赖

- Python：`3.12.4`
- 核心依赖：`numpy 1.26.4`、`pandas 2.2.2`、`matplotlib 3.8.4`
- 线程环境变量：`$env:OPENBLAS_NUM_THREADS='2'`、`$env:OMP_NUM_THREADS='2'`

## 2. 脚本与只读输入

- 绘图脚本：`work/02_analysis_code/external_fts_noise_budget_20261203_v1/plot_pareto_vertical.py`（SHA-256：`a6b2776fbfad95dd781bb7fa2ebfca08698c17d49dee391d23ea1d5ece8e6262`）
- 只读输入数据（未修改）：
  - `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/stage1_bias_sweep.csv`
  - `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/stage1_random_ranking.csv`
  - `work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/stage1_detector_grid.csv`

## 3. 绘图参数与标签映射

- 筛选条件与原版 `generate_stage1_report.py` 保持一致：中扰动档（`tier == "medium"`，剔除 `bias_df` 中纯随机占位行 `A1`）合并 `rand_df` 中扰动档及 `det_df` 主探测点（`continuous`、`dt_int_s = 1e-4`、`t_throughput = 1e-3`、`adc_bits = 24`）。
- 排版与标签改动：采用 `2×1` 竖向双子图（`figsize=(8.4, 9.6)`、`dpi=200`）与竖向对数柱状图（按绝对误差降序从左到右排列 Top-15），每张子图附带颜色图例区分 `Systematic (Medium)` 与 `Random 1-sigma (Medium)`；横轴仅保留短编号并去除原始 `" | 中文/英文解释"` 后缀（其中 `E1_T1e-3_20s -> E1`，`C2a_random_jitter -> C2a_rand`，`A1_unmonitored -> A1_unmon`，`A1_sim_monitor -> A1_mon`，`D3_oob_shot_penalty -> D3_shot`，其余保留原编号如 `C1`、`C4b`、`C4a` 等以区分同子图内的 `C2a` 与 `A1` 两类条目）。
- 随机种子：无（确定性后处理绘图）。

## 4. 执行命令

在仓库根目录 `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu` 执行：

```powershell
$env:OPENBLAS_NUM_THREADS='2'; $env:OMP_NUM_THREADS='2'; python -B -u "work/02_analysis_code/external_fts_noise_budget_20261203_v1/plot_pareto_vertical.py"
```

## 5. 输出路径与验证状态

- 输出图像：`work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/figures/pareto_error_budget_vertical.png`（SHA-256：`ec2424d184d93ec834ff3ac041b1e23b7c140f50ff54ef5fcc7343c33c44cab6`）。
- 历史文件保留：原始 `generate_stage1_report.py` 与 `pareto_error_budget.png` 未被覆盖。
- 实际验证状态：L1 执行通过（退出码 `0`）且已人工/图像读取核验输出图形无标签重叠、无截断；底层数值仍属第一阶段 L2 线性化误差预算结果。
