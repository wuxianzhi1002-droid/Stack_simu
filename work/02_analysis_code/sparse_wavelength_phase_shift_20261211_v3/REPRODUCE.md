# 验证 B `_v3`：0.05 nm 黄金线宽离散光源硬件可行性与容差核算复现说明

## 1. 运行环境与依赖

- 操作系统：Windows 11 本机 CPU
- Python 环境：Anaconda Python `3.12.4`
- 核心依赖：NumPy、SciPy、pandas、Matplotlib
- 并行与线程约束：运行前强制设置单线程 BLAS，控制多进程池 `workers` 在 `4–6` 之间：

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONUTF8 = '1'
```

## 2. 只读冻结输入

本版代码严格只读引用以下冻结基线（含 `_v1`、`_v2` 全部代码/结果/图件/报告及全部上游冻结契约共 `60` 项，运行前由 `m1_h1_eq99x_pareto.py` 快照至 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/frozen_input_hashes.json`，运行后由 `generate_figures_and_manifest_v3.py` 逐项复核前后 SHA-256 完全一致）：

- 验证 B `_v2` 全套代码、结果、`4` 幅 PNG 及报告 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_8Param_Coupled_20261211_v2.md`
- 验证 B `_v1` 全套代码、结果及报告 `wiki/04_Experiments/Sparse_Wavelength_PhaseShift_Feasibility_20261211_v1.md`
- 上游冻结契约：`spectral_transfer_v3.npz`、`radiometric_stage2_workpoint_v3.csv`、`v3_verification_manifest.json`、`stage2_summary.json`、`instrument_frequency_calibration.npz`、`fit.json`/`score.json`、`EQ-99X_datasheet_digitized_220_580nm_5nm.csv` 及第一/二阶段与光学基线源码。

## 3. 执行命令（从 `STACK_simu` 根目录执行）

```powershell
$code = 'work/02_analysis_code/sparse_wavelength_phase_shift_20261211_v3'
python -B "$code/common_baseline.py"
python -B "$code/m1_h1_eq99x_pareto.py" --workers 5 --n-seeds 20
python -B "$code/m2_tolerance_and_lineshape.py" --workers 5 --n-seeds 10
python -B "$code/m3_h2_rin_speckle.py" --workers 5 --n-seeds 20
python -B "$code/m4_hardware_matrix.py" --workers 5 --n-seeds 20
python -B "$code/generate_figures_and_manifest_v3.py"
```

## 4. 物理口径、随机种子与审稿门禁落实

- **8 参数向量**：$\boldsymbol{\theta}_8 = [L_0\ (\mu\mathrm{m}),\ \beta_x\ (^\circ),\ \beta_y\ (^\circ),\ d_{\mathrm{HSQ}},\ d_{\mathrm{PSS}},\ d_{\mathrm{SOC}},\ d_{\mathrm{TiO_2}}\ (\mathrm{nm}),\ \Delta Z_{\mathrm{arm}}\ (\mu\mathrm{m})]$，名义工作点取冻结 `theta_opt`，盲反演搜索窗 $L_0 \in [90, 110]\ \mu\mathrm{m}$、$\Delta Z_{\mathrm{arm}} \in [-10, +10]\ \mu\mathrm{m}$。
- **随机种子**：`MC_SEED_BASE = 20261211`，`DE_SEED = 20261011`（`DE_POP = 64`、`DE_GEN = 45`、`LOCAL_LIMIT = 14`）。配对 $(\Delta Z_{\mathrm{arm}}, \Delta T)$ 使用 `SeedSequence([MC_SEED_BASE, 7777, seed])`；外部膜厚先验（$\sigma_d = 0.5\ \mathrm{nm}$）使用 `SeedSequence([MC_SEED_BASE, 9999, seed])`；通道随机波长偏差使用 `SeedSequence([MC_SEED_BASE, 3100, seed])`。
- **外部独立审稿补强门禁**：
  1. `V3-M2` 执行 `2×` 光谱积分点数加密收敛检验（覆盖 `200 nm` 未镀膜 `4%` RF 窗、高阶条纹与洛伦兹 `±25 FWHM` 余弦渐缩截断窗），并清理 `common_baseline.py` 中未调用的自递归占位函数。
  2. `V3-M1/M3` 显式记录 `wls_success`、`ols_success`、`map_success` 与终止 `status`，严格仅从 `success=True` 候选中优选（若全未收敛再兜底并标注 `used_fallback`）；同步报告主解单解严苛通过率与叠加 `OLS/WLS` 分歧拒收（$\max\lvert\Delta\theta_{7,\mathrm{rel}}\rvert > 1$）的参考 FTS 口径通过率。
  3. `V3-M1` 在 $\eta=0.30, T=20\ \mathrm{s}$ 工作点增设 `C3_floor001_closedPZT`（无外部膜厚先验、仅含 `0.01` 模型底噪重加权）对照组，精确拆解“底噪重加权”与“外部先验”各自对严苛七参通过率的贡献。

## 5. 输出目录与清单

全部数据、图表与 SHA-256 指纹封存位于 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/`，总校验清单为 `manifest_sha256.json`。当前验证等级为 **L2 数值验证**。
