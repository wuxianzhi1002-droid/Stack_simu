# 405–905 nm 多波长相移干涉 Optiland 0.6.1 三维光机与公差层复现说明 (`visnir_405_905_optiland_3d_20261225_v1`)

## 1. 环境与依赖

- **操作系统**：Windows（在仓库根目录 PowerShell 5.1 中执行）
- **Python 解释器**：`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`（Python 3.12.4）
- **核心依赖**：`optiland == 0.6.1`（自只读路径 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2/runtime/site-packages` 加载，并在 `config_and_base.py` 强制断言版本号）、`numpy 1.26.4`、`scipy 1.13.1`、`pandas 2.2.2`、`matplotlib 3.8.4`
- **字节码卫生**：所有脚本顶部均设置 `sys.dont_write_bytecode = True`，命令行一律加 `-B`，交付代码目录下严格保留 `0` 个 `__pycache__` 与 `.pyc` 文件。
- **单线程确定性**：`OMP_NUM_THREADS=1`、`OPENBLAS_NUM_THREADS=1`、`MKL_NUM_THREADS=1`。

## 2. 只读冻结输入基线

本轮脚本仅以只读方式引用以下三个基线目录（全程由 `frozen_input_hashes.json` 执行前后全文件 SHA-256 冻结核验，断言 `unchanged=true`）：
1. `work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5/`
2. `work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/`
3. `work/04_results_and_datasets/visnir_stage_b_screening_20261223_v2/inputs/`

## 3. 代码结构与功能分工

位于 `work/02_analysis_code/visnir_405_905_optiland_3d_20261225_v1/`：
- `config_and_base.py`：405–905 nm 18 个代表波长并集（十通道光栅 + 八线 CW 激光）及 `400 / 905 nm` 边界定义、Corning HPFS 7980 Sellmeier 色散与热光/热膨胀参数（`CTE = 0.55e-6 /K`）、保护银膜/宽带铝膜反射率、分束膜系及只读基线加载器。
- `host_optiland_3d.py`：改折返光胶立方体 C 构型（405–905 nm）展开模型与独立物理坐标三维模型（逐射线 `(s, p)` 矢量偏振传输）、显式 405 nm/OD 5 长通滤光片准直段模型、以及优化净空布局（`opt_v1`）与 v5 原位对照（`v5_ctrl`）。
- `spectrometer_3d.py`：后端 1 五芯光纤束 → 20 µm 狭缝 → 1200 线/mm 原生 Optiland `PlaneGrating` + 环面成像镜三维光谱仪模型，含 10 波长实际 FWHM/LSF、smile/keystone、五芯串扰、二阶衍射重叠及分段 `LP550` 级次滤光片抑制计算。
- `laser_combiner_3d.py`：后端 2 八线激光合束前端三维几何公差模型（7 级自由空间二向色镜 `FS` vs 双支路光纤 + 1 片二向色镜 `F1`）。
- `run_m1_m2_m3.py`：执行 M1（18 波长 20k/60k 收敛、展开 vs 物理坐标交叉校验、405 nm 滤光片真实 AOI 分布）、M2（三维矢量偏振、逐界面账本独立重乘校验、真实效率 vs 前期解析模型假设、光栅光谱仪与激光合束前端）和 M3（全实体三维凸包机械净空与晶圆侧高度门禁）。
- `run_m4_m5_m6.py`：执行 M4（宽/中/紧三档 100 组六自由度公差蒙特卡洛与 `406/659/898/905 nm` 512²/1024² 二维衍射卷积）、M5（显式直接与二程鬼像、405–905 nm 双窗差温红线、压电步进偏摆 6 步/4 步解调）和 M6（标准化第一层传递契约 `.npz/.json` 导出与 CPU/PyTorch-CUDA 轻量测速）。
- `make_figures.py`：生成 5 幅直白中文 300 dpi PNG 图件。
- `seal_and_audit.py`：前后冻结基线 SHA-256 核验、零 `__pycache__` 检查、`audit_summary.json` 汇总与 `manifest_sha256.json` 封存。

## 4. 逐步复现命令

在仓库根目录执行：

```powershell
$py = 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
$d  = 'work/02_analysis_code/visnir_405_905_optiland_3d_20261225_v1'
$env:PYTHONUTF8 = '1'
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = '1'

# 1) 核心模块单元测试（含展开 vs 物理坐标、Optiland PlaneGrating 矢量方程核验）
foreach ($m in 'config_and_base','host_optiland_3d','spectrometer_3d','laser_combiner_3d') {
  & $py -B "$d/$m.py"
  if ($LASTEXITCODE -ne 0) { throw "Unit test failed: $m" }
}

# 2) 运行 M1-M3
& $py -B -u "$d/run_m1_m2_m3.py"
if ($LASTEXITCODE -ne 0) { throw "run_m1_m2_m3 failed" }

# 3) 运行 M4-M6
& $py -B -u "$d/run_m4_m5_m6.py"
if ($LASTEXITCODE -ne 0) { throw "run_m4_m5_m6 failed" }

# 4) 生成 5 幅 300 dpi 中文图件
& $py -B "$d/make_figures.py"
if ($LASTEXITCODE -ne 0) { throw "make_figures failed" }

# 5) 冻结基线前后核验、零 pycache 断言、审计摘要与 SHA-256 清单封存
& $py -B "$d/seal_and_audit.py"
if ($LASTEXITCODE -ne 0) { throw "seal_and_audit failed" }
```

## 5. 输出路径与验真方法

全部结果输出至 `work/04_results_and_datasets/visnir_405_905_optiland_3d_20261225_v1/`：
- 核心传递契约：`optical_transfer_contract_405_905_v1.npz`、`optical_transfer_contract_405_905_v1.json`
- 审计与校验：`frozen_input_hashes.json`、`audit_summary.json`、`manifest_sha256.json`
- 5 幅 300 dpi 图件：`figures/fig1_405_905_layout_and_clearance.png` 至 `figures/fig5_ghost_thermal_and_pzt_tip_tilt.png`
- 验真命令：运行 `& $py -B "$d/seal_and_audit.py"` 核对 `FROZEN_UNCHANGED=True`、`PYCACHE_CLEAN=True` 与各文件 SHA-256。

## 6. 验证等级与适用范围

本交付已完成 **L2 数值验证**（Optiland 0.6.1 本地 CPU 确定性追迹、独立物理坐标与展开模型交叉断言、矢量偏振与事件表重乘断言、512²/1024² 衍射与 20k/60k 抽样收敛、凸包对偶净空界 ≤ 2×10⁻⁶ mm），不含 L3 实测硬件标定数据。
