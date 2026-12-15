# 验证 B `_v2`：8 参数全耦合压力测试复现说明

## 1. 运行环境与依赖

- 操作系统：Windows 11 本机 CPU
- Python 环境：Anaconda Python `3.12.4`（`D:\Users\wuxianzhi\anaconda3\python.exe`）
- 核心依赖：NumPy、SciPy、pandas、Matplotlib
- 并行与线程约束：运行前强制设置单线程 BLAS，控制多进程池 `workers` 在 `4–6` 之间：

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONUTF8 = '1'
```

## 2. 只读冻结输入

本版代码严格只读引用以下冻结基线（含 `_v1` 全部依赖及 `_v1` 自身代码/结果/报告合计 `35` 项，运行前由 `m1_8p_crlb_band_selection.py` 快照至 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/frozen_input_hashes.json`，运行后由 `generate_figures_and_manifest.py` 逐项复核前后 SHA-256 完全一致）：

- `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/spectral_transfer_v3.npz`、`radiometric_stage2_workpoint_v3.json/.csv`、`v3_verification_manifest.json`
- `work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_summary.json`、`instrument_frequency_calibration.npz`
- `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json`、`score.json`
- `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/`
- `work/02_analysis_code/external_fts_noise_budget_20261203_v1/` 与 `external_fts_stage2_mc_20261208_v2/`
- `work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v1/`、`work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/` 与 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_Feasibility_20261211_v1.md`（绝对冻结零改动）

## 3. 执行命令（从 `STACK_simu` 根目录执行）

```powershell
$code = 'work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v2'
python -B "$code/common_baseline.py"
python -B "$code/m1_8p_crlb_band_selection.py"
python -B "$code/m2_dz_arm_ablation_and_check.py" --workers 5
python -B "$code/m3_8p_coupled_mc.py" --workers 5 --n-seeds 20
python -B "$code/m4_8p_multicavity.py" --workers 5 --n-seeds 10
python -B "$code/generate_figures_and_manifest.py"
```

## 4. 随机种子与物理口径

- **8 参数向量**：$\boldsymbol{\theta}_8 = [L_0\ (\mu\mathrm{m}),\ \beta_x\ (^\circ),\ \beta_y\ (^\circ),\ d_{\mathrm{HSQ}},\ d_{\mathrm{PSS}},\ d_{\mathrm{SOC}},\ d_{\mathrm{TiO_2}}\ (\mathrm{nm}),\ \Delta Z_{\mathrm{arm}}\ (\mu\mathrm{m})]$。
- **真实观测端（第一性原理高斯光谱积分）**：采用 $\Delta\lambda_{\mathrm{FWHM}} = 0.05\ \mathrm{nm}$ 高斯线型、$0^\circ$ 平行 `3 mm` C79-80 RF 窗（主口径 `AR 0.5%`，对照未镀膜 `4%`）及随机窗温漂 $\Delta T \sim \mathrm{Uniform}(-0.5, +0.5)\ \mathrm{K}$，叠加上表面反射与参考臂未知位移 $\Delta Z_{\mathrm{arm}} \sim \mathrm{Uniform}(-5, +5)\ \mu\mathrm{m}$ 及 `B1b`、`E2`、`B3`（主口径共空气）、`D1`、`B2a/B2b`、PZT 标定/抖动、毫秒光源起伏含监测、`UV-Si PD + TIA + 24-bit ADC` 噪声，经名义相移矩阵 GLS 解调。
- **反演端（8 参数盲反演）**：`ComplexCavityModel8P` 仅含腔口 $j=0$ 与腔内 $j=1\dots 12$，对全部 $j=0\dots 12$ 路径计算 $\mathrm{OPD}_{c,j} = 2jL_c\cos\theta_c - 2\Delta Z_{\mathrm{arm}}$ 的相位与高斯包络；不知道真实 $\Delta T$、不知道 RF 上表面反射、不知道真值 $L_0$ 与 $\Delta Z_{\mathrm{arm}}$。搜索窗：$L_0 \in [L_{\mathrm{nom}}-10, L_{\mathrm{nom}}+10]\ \mu\mathrm{m}$，$\Delta Z_{\mathrm{arm}} \in [-10, +10]\ \mu\mathrm{m}$。
- **随机种子**：`MC_SEED_BASE = 20261211`（`SeedSequence([MC_SEED_BASE, 7777, seed])` 生成配对 $(\Delta Z_{\mathrm{arm}}, \Delta T)$；`SeedSequence([MC_SEED_BASE, 9999, seed])` 生成 $\sigma_d=0.5\ \mathrm{nm}$ 外部膜厚先验），`DE_SEED = 20261011`（`DE_POP = 64`, `DE_GEN = 45`, `LOCAL_LIMIT = 14`）。
- **滤波功率口径**：`C1_E1_filt20s` 带宽严格由 `_v1` 的 `0.3 nm` 对齐至本版真实线宽 `0.05 nm`。

## 5. 输出目录与清单

全部数据、图表与 SHA-256 指纹封存位于 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/`，总校验清单为 `manifest_sha256.json`。当前验证等级为 **L2 数值验证**。
