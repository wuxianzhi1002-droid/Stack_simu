# 均匀输入仿真复现说明

## 任务和结果边界

任务 `TASK_OPTILAND_UNIFORM_SPECTRUM_20261106_01`。本轮新渲染两张均匀输入science CCD：0.005nm粗档和0.0025nm细档；主结果使用0.0025nm。输入是**光谱功率密度**恒定，而非光子数恒定：

- 波段：200–600nm
- `S0 = 1.2018309886183793e-12 W/nm`
- 总输入功率：`4.807323954473517e-10 W`
- 额外谱线：0

两张CCD都是合成、无随机噪声期望值。前向模型复用已保存的原生 Optiland 几何光线核，不重追不变处方。200–600nm各波长仅路由至一个指定FSR；不含波动衍射PSF。它不是相机实测，也不能用均匀源证明分辨率。

细网格science图是实际重新前向积分和像元沉积，与之前单独计算的0.005nm平场相比。平场没有按比例缩放作为science结果。0.005nm science与同采样平场近乎严格成比例只能作代数一致性检查。细science与固定平场的采样不同，恢复曲线的未平滑残差尖峰须保留并解释为采样网格/像元映射相关差异，不能称为全面光学或像元求积收敛。

## 环境和冻结输入

仓库根目录运行。Python：`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`。本轮检查版本：Python 3.12.4，NumPy1.26.4，SciPy1.13.1，Matplotlib3.8.4。

只读复用目录 `work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/` 内的 `native_anchors/`、`wavelength_solution.json`、`extraction_calibration_phys_v2step001_geometryonly.npz`、`pixel_bin_transfer_phys_v2step002g64_geometryonly_finalv12.npz`、`extract_spectrum_v7.py` 和 `flat_ccd_frame_phys_v2step002g64.npz`。这些文件没有复制到新目录；精确路径、字节数和SHA256在 `final_manifest.json` 的 `reused_inputs` 中逐条记载。旧项目manifest基准SHA256：`39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6`。

## 复现命令

从仓库根目录在PowerShell中执行：

```powershell
$py = "work/06_environment/open_optics_validation_20261001/Scripts/python.exe"
$sim = "work/01_simulation_models/optiland_uniform_spectrum_20261106_v1"
& $py "$sim/render_uniform_ccd.py" --max-step-nm 0.005 --tag step005 *> "$sim/render_uniform_step005_stdout.log"
& $py "$sim/render_uniform_ccd.py" --max-step-nm 0.0025 --tag step0025 *> "$sim/render_uniform_step0025_stdout.log"
& $py "$sim/extract_uniform_spectrum.py" *> "$sim/extract_uniform_stdout.log"
& $py "$sim/validate_uniform_results.py" *> "$sim/validate_uniform_stdout.log"
& $py "$sim/make_uniform_figures.py" *> "$sim/make_figures_stdout.log"
& $py "$sim/finalize_uniform_manifest.py"
```

重新运行会写入/替换新目录内的同名派生结果。`render_uniform_ccd.py` 每档会把FSR等分成不超过请求最大宽度的波长单元，使用中点积分、缓存光线坐标/透过率、归一化光线面积权重、合成eta、每波长`hc/lambda`光子能量、QE和曝光，沉积到一张2048²数组。`extract_uniform_spectrum.py`使用独立冻结平场和盲提取接口；S0只用于提取后的验证，未传入提取器。`validate_uniform_results.py`输出全带/分级/全部FSR边界指标及原始残差。最后脚本检查旧manifest哈希并生成文件清单；它不重新运行仿真。

## 本次实际执行结果

- 两张新science CCD已真实独立前向渲染：0.005nm为80,045个波长单元；0.0025nm为160,046个单元。
- 细档有效输出40000/40000个0.01nm箱。总恢复功率`4.807430672602124e-10 W`，相对误差`2.21990716e-5`；39980个内部箱相对平坦度RMS`0.5737043%`，最大绝对偏差`4.9935579%`。本项目既定门槛为RMS<2%、最大值<5%、积分功率误差<1%，本次刚低于5%最大偏差门槛。
- 最差级次66的相对RMS为1.25814%。全部相邻FSR边界±0.1nm中，最差为级次68/67交接处387.803810nm，窗口最大相对偏差3.82766%。
- 细science frame沉积光功率约`120.183098862 pW`，能量预算绝对残差约`4.31e-22 W`，相对残差约`8.96e-13`（无量纲）；光子预算电子数约19,360,503.331808，与独立解析结果一致到浮点精度。细粗CCD像元图相对L1差0.921788%。
- 独立审查另行只读重算blind CSV、0/0.5/2倍线性、电子账、ADU及误差列；实际细帧/平场合成模型审查通过。审查记录：`wiki/01_Projects/Optiland_Uniform_Spectrum_20261106/INDEPENDENT_UNIFORM_REVIEW_v2.md`。

完整的参数在 `final_config.json`；机器可读指标在 `uniform_validation_summary.json`；实际源码、日志、全部输出及冻结上游引用的哈希在 `final_manifest.json`。
