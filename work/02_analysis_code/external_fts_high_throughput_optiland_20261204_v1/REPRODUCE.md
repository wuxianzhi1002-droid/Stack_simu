# 高通量外置五路 FTS 光路设计验证复现说明

## 1. 运行环境与依赖

本任务包含两个独立的本地 Python 环境（均在 Windows 11 本机 CPU 上运行，无远程作业）：

1. **Optiland 三维物理追迹环境**：`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`
   - 核心包：`optiland==0.6.1`、`numpy==1.26.4`、`scipy==1.13.1`、`matplotlib==3.8.4`
2. **辐射功率与第一阶段伴随 DFT 噪声衔接环境**：默认 Anaconda `python`
   - 核心包：`Python 3.12.4`、`numpy==1.26.4`、`scipy==1.13.1`、`pandas==2.2.2`、`matplotlib==3.8.4`

## 2. 只读冻结输入与固定种子

- EQ-99X 数字化辐亮度表：`wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv`
- C79-80 熔石英节点折射率：`work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/field_{200,400,600}.000000.json`
- 第一阶段物理链与伴随 DFT 协方差模块（只读复用）：
  - `work/02_analysis_code/external_fts_noise_budget_20261203_v1/physics_chain.py`
  - `work/02_analysis_code/external_fts_noise_budget_20261203_v1/stage1_random_covariance.py`
- 冻结干涉观测数据与反演点（由 `physics_chain.py` 只读校验 SHA-256）：
  - `work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/collected_01/output/guard_filon_correction_01/data.npz`
- 固定随机种子：`20261204`（准随机分层采样；200k vs 600k 收敛检验分别使用 `20261204` 与 `20261205`）。

## 3. 执行命令（从仓库根目录按顺序执行）

```powershell
$optPy = "work\06_environment\open_optics_validation_20261001\Scripts\python.exe"
$codeDir = "work\02_analysis_code\external_fts_high_throughput_optiland_20261204_v1"

# 1. Optiland 3D 基元与 L2 单元测试（45° OAP 双向精度、U/Z 对称对比、45° 平行板解析核对）
& $optPy "$codeDir\optiland_primitives.py"

# 2. 全反射柯勒照明（EQ-99X -> OAP1 -> FS -> OAP2 -> M_illum -> AS -> OAP3 -> BS1 -> RF -> 样品腔）
& $optPy "$codeDir\kohler_illuminator_optiland.py"

# 3. 返回路、色散补偿外置迈克尔逊 FTS 与 1:1 五芯成像中继（含 U/Z 对照、串扰矩阵、楔窗消融与净空）
& $optPy "$codeDir\return_fts_relay_optiland.py"

# 4. 端到端辐射功率瀑布、精确伴随 DFT 探测链衔接与 4 幅汇总图
$env:OPENBLAS_NUM_THREADS = "2"; $env:OMP_NUM_THREADS = "2"
python "$codeDir\radiometric_noise_bridge.py"
```

## 4. 输出目录与校验状态

- 结果根目录：`work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1/`
- 数值与图形产物：
  - `kohler_verification.json`、`kohler_sample_rays_400nm.npz`
  - `return_fts_verification.json`、`return_spot_data.npz`
  - `radiometric_stage2_workpoint.json`、`radiometric_stage2_workpoint.csv`
  - `figures/optical_layout_3d_2d.png`、`figures/kohler_sample_irradiance_and_na.png`、`figures/relay_spots_crosstalk_visibility.png`、`figures/power_waterfall_and_stage2_workpoint.png`
  - `design_verification_manifest.json`（含全部源码、结果文件与图表的 SHA-256 哈希）
- 当前实际验证状态：**L2 几何追迹与辐射/线性噪声衔接校验通过**；Optiland `0.6.1` 基元双向方向误差 $9.49\times 10^{-16}$、焦斑误差 $2.04\times 10^{-14}\ \mathrm{mm}$、平行板 Snell 解析差 $1.78\times 10^{-15}\ \mathrm{mm}$；柯勒照明 200k vs 600k 射线收敛最大相对差 $1.91\%$。物理光学波动衍射传播（POP）、镀膜复相位实测及第二阶段非线性盲反演尚未执行。
