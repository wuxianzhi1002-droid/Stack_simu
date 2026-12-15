# 验证 B `_v4`：跨膜厚/跨腔长独立盲评与 `OAP5` 方案 B `Optiland` 光机复核复现说明

## 1. 双运行环境与依赖

1. **反演与蒙特卡洛（`V4-M1`、`V4-M2`、图件生成与清单封存）**
   - 操作系统：Windows 11 本机 CPU
   - 解释器：Anaconda Python `3.12.4`（`D:\Users\wuxianzhi\anaconda3\python.exe`）
   - 核心依赖：NumPy、SciPy、pandas、Matplotlib
   - 线程与进程约束：`OPENBLAS_NUM_THREADS=1`、`OMP_NUM_THREADS=1`、`MKL_NUM_THREADS=1`，并行池 `workers` 控制在 `4–6`：

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
```

2. **`Optiland 0.6.1` 三维追迹与凸包净空核算（`V4-M3`）**
   - 解释器：`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`（Python `3.12.4`，内置 `Optiland 0.6.1`；脚本入口校验 `optiland.__version__ == "0.6.1"`）
   - 严禁向冻结目录 `work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2/` 写入任何文件或字节码（统一加 `-B` 并设 `PYTHONDONTWRITEBYTECODE=1`）。

## 2. 只读冻结输入

本版只读引用验证 B `_v1` / `_v2` / `_v3` 全部代码、结果与报告，以及 `external_fts_high_throughput_optiland_20261208_v2` 光学模型与全套上游契约共计 `89` 项文件。运行前由 `common_baseline_v4.py` / `m1_blind_cross_regime.py` 快照至 `work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/frozen_input_hashes.json`，全部阶段结束后由 `generate_figures_and_manifest_v4.py` 逐项复核前后 SHA-256 完全一致。

## 3. 执行命令（从 `STACK_simu` 根目录执行）

```powershell
$code = 'work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4'
$opt  = 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'

python -B "$code/common_baseline_v4.py"
python -B "$code/m1_blind_cross_regime.py" --workers 5
python -B "$code/m2_pzt_hysteresis_creep.py" --workers 5
& $opt -B "$code/m3_optiland_schemeB.py"
python -B "$code/generate_figures_and_manifest_v4.py"
```

## 4. 随机种子、盲评封存与验证等级

- **盲评样本生成与先封存后求解**：`BLIND_TRUTH_SEED = 2026121401`（`30` 组跨腔长 `[40,60]` / `[90,110]` / `[490,510] µm`、真值偏离窗中心 `±2–8 µm`、$\beta_{x,y}\in[-0.015^\circ,+0.015^\circ]$、四层非名义膜厚、$\Delta Z_{\mathrm{arm}}\in[-6,+6]\ \mu\mathrm{m}$、$\Delta T\in[-0.5,+0.5]\ \mathrm{K}$），无偏先验 `PRIOR_UNBIASED_SEED = 2026121402`，有偏先验 `PRIOR_BIASED_SEED = 2026121403`（`±0.30 nm` 系统偏置 + `0.40 nm` 随机误差，总 RMS `0.50 nm`）。求解前生成 `blind_truth_table.json`、`blind_observations.npz` 与 `blind_truth_sealed_hashes.json`；求解器仅读取 `blind_observations.npz`，求解完成后核对封存哈希再解封真值评分。
- **`V4-M2` 非理想相移与复合压力**：在 `mid_100um` 10 组非名义样本上显式注入二次滞回 $h_{\mathrm{rel}}\in\{0.2\%,0.5\%,1.0\%,2.0\%\}$、对数蠕变 $c_{\mathrm{nm}}\in\{0.2,0.5,1.0,2.0\}\ \mathrm{nm}$ 及闭环级叠加 $\delta\lambda_{\mathrm{sys}}\in\{-2,-1,0,+1,+2\}\ \mathrm{pm}$。
- **`V4-M3` 三维光学与净空**：`20,000` 射线/ROI（`200, 300, 400, 600 nm`, `NA=0.015`）+ `1024×1024` 二维角谱衍射传播 + 支撑映射原对偶三维凸包净空核查（容差 `2e-6 mm`）。
- **验证等级**：**L2 数值与几何前置验证**（尚未进行实际硬件 L3 标定）。
