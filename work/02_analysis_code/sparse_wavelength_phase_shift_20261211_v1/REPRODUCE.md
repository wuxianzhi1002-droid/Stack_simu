# 验证 B：最优稀疏离散波段 + 四步压电相移含失配非线性盲反演复现说明

## 1. 运行环境与依赖

- 操作系统：Windows 11 本机 CPU
- Python 环境：Anaconda Python `3.12.4`（`D:\Users\wuxianzhi\anaconda3\python.exe`）
- 核心依赖：NumPy、SciPy、pandas、Matplotlib
- 并行与线程约束：运行前强制设置单线程 BLAS，控制多进程池 `workers` 在 `4–6` 之间（避免 8 核过载）：

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONUTF8 = '1'
```

## 2. 只读冻结输入

本版代码严格只读引用以下冻结基线（运行前由 `m1_band_selection_crlb.py` 快照至 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/frozen_input_hashes.json`，运行后由 `generate_figures_and_manifest.py` 逐项复核前后 SHA-256 完全一致）：

- `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/spectral_transfer_v3.npz`（`Port_1`、`NA=0.0125`、`Diel_5050` / `Metal_5050`）
- `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/radiometric_stage2_workpoint_v3.json` 与 `.csv`
- `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_summary.json`
- `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json` 与 `score.json`
- `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/` 冻结色散/多层膜/几何模块
- `work/02_analysis_code/external_fts_noise_budget_20261203_v1/` 与 `external_fts_stage2_mc_20261208_v2/` 物理与扰动定义

## 3. 执行命令（从 `STACK_simu` 根目录执行）

```powershell
$code = 'work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v1'
python -B "$code/common_baseline.py"
python -B "$code/m1_band_selection_crlb.py"
python -B "$code/m2_rf_etalon_coherence.py"
python -B "$code/m3_phase_shift_inversion.py" --workers 5
python -B "$code/m4_multi_cavity_adaptivity.py" --workers 5
python -B "$code/generate_figures_and_manifest.py"
```

## 4. 随机种子与物理口径

- **M1**：`200–600 nm` 间隔 `1 nm`（`401` 候选通道），复振幅 $r_c(\lambda; \theta)$ 与 7 参数中心差分 Jacobian（步长减半列相对差 $< 10^{-6}$），基于 `step` 模式 UV-Si PD + TIA + 24-bit ADC 噪声在 `equal_total_power`（同 `Port_1` 均功率 $3.724\ \mu\mathrm{W/ROI}$）与 `filtered_eq99x`（$0.3\ \mathrm{nm}$ 原灯带通滤波）及 $T_{\mathrm{total}} \in \{20\ \mathrm{s}, 1\ \mathrm{s}\}$ 下执行贪心+单交换优化，对比 `D-opt` / `E-opt` / `A-opt` 并与 53,334 频点 FTS 正面对照。
- **M2**：`0°` 平行 `3 mm` C79-80 RF 窗严格 1D 膜片传递模型（含上表面 AR `0.5%` 与未镀膜 Fresnel `~4%` 对比）结合 13 路径空气腔，在 $7\sigma_\lambda$ 高分辨率积分网格上与解析高斯可见度交叉核验（误差 $< 10^{-6}$），并注入 $\Delta T \in \{0, 0.05, 0.2, 0.5\}\ \mathrm{K}$ 评估 4 步解调相位失真与盲反演腔长偏差。
- **M3**：`MC_SEED_BASE = 20261211`，`DE_SEED = 20261011`（`POP=56`, `GEN=40`, `LOCAL_LIMIT=12`）。先在 $\pm 10\ \mu\mathrm{m}$ 与 $\pm 50\ \mu\mathrm{m}$ 宽腔长搜索窗下验证零噪声全局盲解闭合（解调闭合 $< 10^{-12}$，腔长误差 $< 10^{-3}\ \mathrm{nm}$，膜厚 $< 10^{-4}\ \mathrm{nm}$），再对 4 组代表波段配置运行 S1–S4 共 12 档工况（每档 $n=10$ 独立种子）。
- **M4**：对 $L_0 \in \{50, 100, 500\}\ \mu\mathrm{m}$ 与 $\Delta\lambda_{\mathrm{FWHM}} \in \{0, 0.05, 0.10\}\ \mathrm{nm}$ 执行零噪声与 `S3_B1b_E2_T1`（$n=5$ 种子）盲反演适应性验证。
- **评分双口径**：主口径采用 2026-12-09 严苛工程限值 `[1.0 nm, 0.002°, 0.002°, 0.5 nm, 0.5 nm, 0.5 nm, 0.5 nm]`（严格 `<` 且无触边、无跳纹）；辅口径保留旧筛查限值 `[100 nm, 0.002°, 0.002°, 1.0 nm, ...]`。

## 5. 输出目录与清单

全部数据、图表与 SHA-256 指纹封存位于 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/`，总校验清单为 `manifest_sha256.json`。当前验证等级为 **L2 数值验证**（尚未接入实机标定与 Tier-2 全波场 POP 样本）。
