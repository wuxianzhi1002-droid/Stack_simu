# 外置五路 FTS 全链路含噪误差预算第一阶段复现说明

## 1. 环境与依赖

- 操作系统：`Windows-11-10.0.26100-SP0`
- Python：`3.12.4`
- 核心数值库：`numpy 1.26.4`、`scipy 1.13.1`、`pandas 2.2.2`、`matplotlib 3.8.4`
- 线程限制：`$env:OPENBLAS_NUM_THREADS='2'`、`$env:OMP_NUM_THREADS='2'`

## 2. 冻结输入与只读复用源码

- 外置五路 FTS $0.01^\circ$ 全谱数据集：`work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01/output/guard_filon_correction_01/data.npz`（SHA-256：`4e3b8ec3f0e27b5f2abe2bb034063cc9b6ee563a2f99a2c173f4c7343fcd8660`，脚本运行时自动校验）
- 无噪联合反演最优解与真值：`work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json`、`score.json`
- 上游几何与名义权重：`work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/collection_20261021_111120/data/known.json`、`data/instrument.npz`
- 只读复用的点频模型代码：`work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_seven_v1.py`、`fit_gap_v1.py`
- 光源辐射定标表：`wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv`（实际覆盖 $200\text{–}800\ \mathrm{nm}$，名义展度 $G_{\mathrm{nom}} = 4.96004\times 10^{-5}\ \mathrm{mm}^2\cdot\mathrm{sr}$）
- 复合方案 $50{,}000\ \mathrm{e}^-$ 对比摘要：`work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/common_workpoint_summary.json`

## 3. 代码清单与 SHA-256

所有脚本位于 `work/02_analysis_code/external_fts_noise_budget_20261203_v1/`：

| 脚本 | 功能 | SHA-256 |
| --- | --- | --- |
| `physics_chain.py` | 冻结输入校验、剥离名义 `electron_weight`、EQ-99X 光电流标定、UV-Si PD+TIA+ADC 电路自洽模型、Jacobian 与步长减半检查 | `602183b21d460c9595ebca56e8828c2531030dc43946c403d1c9bf3a696a8263` |
| `stage1_bias_sweep.py` | Step 0 零注入去背景对照与 Step 1 全 24 项系统偏差扫参、单位灵敏度、共因温压场景及 ZPD 三类估计量对照 | `61b390b3bbb0f3805cc4fbf723a6044dac4e33574100ff1b283cc102e8b2fa99` |
| `stage1_random_covariance.py` | Step 2 & 3 伴随 DFT $O(N\log N)$ 隐式三明治协方差、200 次线性 MC 闭合、连续/停稳探测链扫描、$50{,}000\ \mathrm{e}^-$ 横向对照与 A1/C2a/D3 随机排序 | `36098668e45a4b1e496477074f066c0fdddfc1f0194b92be8ba45a53abd24436` |
| `generate_stage1_report.py` | 生成 4 幅第一阶段汇总图表 | `1649b98d9d8e902dff118cf44d4e8e64b9da3d9418dd0801320afc397eadb159` |

## 4. 执行命令与参数

从仓库根目录 `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu` 执行：

```powershell
$env:OPENBLAS_NUM_THREADS='2'
$env:OMP_NUM_THREADS='2'
python -B -u "work/02_analysis_code/external_fts_noise_budget_20261203_v1/physics_chain.py"
python -B -u "work/02_analysis_code/external_fts_noise_budget_20261203_v1/stage1_bias_sweep.py"
python -B -u "work/02_analysis_code/external_fts_noise_budget_20261203_v1/stage1_random_covariance.py"
python -B -u "work/02_analysis_code/external_fts_noise_budget_20261203_v1/generate_stage1_report.py"
```

- 固定随机种子：`20261203`（用于伴随恒等式随机向量与 200 次线性投影 MC 闭合校验）。
- 实测耗时：`stage1_bias_sweep.py` 约 `1132.46 s`；`stage1_random_covariance.py` 约 `151.77 s`；`generate_stage1_report.py` 约 `5 s`。

## 5. 输出路径与实际验证状态

输出目录：`work/04_results_and_datasets/external_fts_noise_budget_20261203_v1/`（完整哈希清单见 `stage1_manifest.json`）。

- **L1 静态与执行验证**：全部 4 个脚本在本地环境退出码 0，生成全部 9 个 JSON/CSV 数据文件及 4 幅 PNG 图表。
- **L2 数值一致性验证**：
  - Jacobian 步长减半最大相对列范数差：`4.161×10⁻⁸`（`< 10⁻⁶` 门槛通过）；缩放条件数 `39.18`。
  - 伴随 DFT 算子恒等式最大相对误差：`3.012×10⁻¹⁴`（`< 10⁻¹²` 门槛通过）。
  - 高信噪比区 200 次线性投影 MC 闭合：7 参数经验标准差与解析隐式三明治公式最大相对差 `3.45%`（`closure_passed_within_20pct = true`）。
  - 零注入 4 阶多项式去背景闭合：光谱比值 RMS 差 `7.19×10⁻¹⁰`，中心腔长偏移 `1.73×10⁻⁹ nm`。
- **L3 科学有效性**：未申报 L3；所有非实测器件误差幅值均为 `simulation_assumption_not_instrument_specification`，且第一阶段尚未包含第二阶段非线性全局盲反演（MC-1 至 MC-4）与 Tier-2 三维波场抽样重追迹。
