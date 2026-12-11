# 外置五路 FTS v3 辐射桥与分端口谱域接口

## 环境与命令

在 `STACK_simu` 根目录使用 Python 3.12.4，光学追迹与辐射桥使用 open_optics_validation_20261001 环境及其中的 VTK 依赖。脚本读取已解包的 Optiland 0.6.1（`_v2/runtime/site-packages`）及 `_v2` 的几何、柯勒照明和射线记录。Python 依赖为 NumPy、SciPy、pandas、Matplotlib 与 Optiland 0.6.1，实际版本记录在工作点 JSON。若在另一个环境运行，应准备相同的 Optiland wheel 和版本，并将其解包到可独立读取的镜像工作区。使用 `-B` 以防止向冻结源码目录写入 Python 字节码。

```powershell
$fts_v3_code = 'work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v3'
$fts_v3_before = Join-Path $env:TEMP ('fts-v3-' + [guid]::NewGuid().ToString() + '.json')
$env:OPENBLAS_NUM_THREADS = '2'
$env:OMP_NUM_THREADS = '2'
$env:MKL_NUM_THREADS = '2'
$env:PYTHONUTF8 = '1'
python -B "$fts_v3_code/verify_v3.py" snapshot "$fts_v3_before"
if ($LASTEXITCODE -ne 0) { throw 'Frozen input snapshot failed' }
& "work/06_environment/open_optics_validation_20261001/Scripts/python.exe" -B "$fts_v3_code/radiometric_noise_bridge_v3.py"
if ($LASTEXITCODE -ne 0) { throw 'V3 generation failed' }
python -B "$fts_v3_code/verify_v3.py" seal "$fts_v3_before"
if ($LASTEXITCODE -ne 0) { throw 'V3 seal failed' }
python -B "$fts_v3_code/verify_v3.py" verify
```

`verify` 可独立检查交付产物及冻结输入。清单排除自身 SHA-256。重新生成时，压缩档案和 PNG 的字节级指纹也受环境影响，应以本次运行生成的清单验证。

## 输入与物理口径

- `_v2/kohler_verification.json` 提供三个 NA、三个波长和五个 ROI 的无损入射锚点。`_v2/return_fts_verification.json` 提供三维光轴、法向、探测器中心和计数矩阵。读取既有 EQ-99X 光谱和 C79-80 的冻结折射率锚点，Stage 1 使用自身固定输入和伴随 DFT。
- 回程重放使用每工况每 ROI 20,000 射线，种子为 `20261204 + roi`。几何锚点覆盖 200、400、600 nm 和 −8、0、+8 mm 名义 OPD。Port 1 使用已校准五芯探测面，Port 2 使用从 BS2 沿互补返回方向 50 mm 处的虚拟平面，通量受现有器件口径限制。Port 2 未设探头或入芯判据。
- `Uncoated_Control` 先按旧版 5 nm 求积、+8 mm 中点截获率和两个样品窗透过因子复核三步对照，再以每臂独立截获率和样品窗往返四个界面生成正式谱。Port 1 两臂含相同总玻璃穿越次数，A 的四个补偿板界面与 B 的玻璃侧反射造成透射系数差异。Port 2 的 A 臂二次从空气侧反射，B 臂透射往返。未合并两个端口为探测工作点。
- 复振幅使用能流归一化。裸石英采用名义光线 Fresnel 系数，涂层使用 v2 的设计值及互易散射近似的相位符号。衬底按无吸收处理，体相位包含在几何 OPD 中。铝镜沿用标量反射率。工作点是参考镜光路预算，样品/参考的复响应由后续反演单独接入。
- `port_modulation_2sqrt_uW_per_nm` 是按总臂功率计算的上界。物理交叉项按同偏振复场先配对，保留互补端口的相位符号，并乘联合截获和几何相干因子。积分幅值是各波长幅值积分，ZPD 带内有符号交流量另列。
- 线性工作点表沿用 Stage 1 的冻结谱和 Jacobi 矩阵，以 Port 1 平均总直流功率重标定。该对照保留了既有伴随 DFT 的口径。逐芯有色谱与相位应从 NPZ 接入后重算 Stage 2。

## 产物与复核

输出目录为 `work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v3/`。

- `spectral_transfer_v3.npz` 包含升序波长网格、Stage 1 顺序索引、各芯入射谱、几何计数及复相干量、分臂分端口复振幅/功率和 ZPD 分量。使用 `np.load(..., allow_pickle=False)`。
- `radiometric_stage2_workpoint_v3.json` 列出 NPZ 的 SHA-256、各字段完整轴序和单位、复场符号约定、积分表、裸石英三步自检及适用范围。Stage 1 的 53,334 个有效频点可直接用 `[..., stage1_valid_wavelength_index]` 取得。几何锚点需要沿 `geom_wave` 插值。扫描轴三个采样点之外的连续模型需在 Stage 2 明确估计并验证。
- `radiometric_stage2_workpoint_v3.csv` 为伴随 DFT 对照。`figures/` 存放分端口功率图与噪声工作点图。
- `v3_verification_manifest.json` 记录所有 v3 源码、说明、NPZ、JSON、CSV、图件等 SHA-256，并逐文件核对冻结目录前后指纹。数值门槛含正交偏振交换、三步功率、27 组计数矩阵、135 项中点可见度、两端口零扫描 OPD 闭合、无源功率和调制上界，以及冻结频点的一一映射。

本批验证覆盖基于三波长几何锚点和名义偏振传递的 L2 数值模型。宽带实测涂层相位、矢量衍射和互补端口接收硬件均需独立核验。
