# 外置五芯高通量 FTS 三维重构复现说明

## 环境与执行顺序

从 STACK_simu 根目录以 PowerShell 执行。追迹使用
`work/06_environment/open_optics_validation_20261001/Scripts/python.exe` 的 Python 3.12.4 和独立的
Optiland 0.6.1 wheel。该环境当前默认安装 Optiland 0.6.2。入口脚本将 0.6.1 解包和加载至
本版结果目录的 `runtime`，并检查加载版本。辐射功率衔接使用 Anaconda Python 3.12.4，
依赖 NumPy、SciPy、pandas 和 Matplotlib。

```powershell
$code = 'work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2'
$out = 'work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2'
$opt = 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
$env:MPLCONFIGDIR = Join-Path (Get-Location) "$out/runtime/matplotlib"

# 若复现目录未携带已校验的 0.6.1 wheel，下载到隔离目录。
if (!(Test-Path "$out/runtime/optiland-0.6.1-py3-none-any.whl")) {
    & $opt -B -m pip download --no-deps --no-cache-dir --dest "$out/runtime" 'optiland==0.6.1'
    if ($LASTEXITCODE -ne 0) { throw 'Optiland wheel download failed' }
}

python -B "$code/audit_v1.py"
if ($LASTEXITCODE -ne 0) { throw 'v1 audit failed' }
foreach ($stage in @('primitives','kohler','return','beam','audit','layout')) {
    & $opt -B "$code/run_optics.py" $stage
    if ($LASTEXITCODE -ne 0) { throw "Optics stage failed: $stage" }
}
python -B "$code/radiometric_noise_bridge.py"
if ($LASTEXITCODE -ne 0) { throw 'Radiometric bridge failed' }
python -B "$code/finalize_verification.py"
if ($LASTEXITCODE -ne 0) { throw 'Verification gate failed' }
python -B "$code/finalize_verification.py" --verify
```

## 输入与参数

- 旧版坐标、比较指标、EQ-99X 辐亮度、C79-80 折射率节点以及第一阶段模型、干涉观测和
  协方差均读取冻结版本。`design_verification_manifest.json` 在 `frozen_inputs` 中列出所用文件。
- 保留五片商用 45° OAP 的名义焦距与口径系列。照明端折镜位于 AS 后 41.6 mm、OAP3 前
  60.0 mm。返回端 OAP4 至 BS2 为 282 mm，BS2 至 OAP5 为 175 mm。固定臂和扫描臂各
  112 mm，补偿板距 BS2 56 mm。
- 生产照明的灯源启动 NA 为 0.095，采用 4σ 高斯截断。扩径至 0.20 用于 FS 通量对照。
  200k 与 600k 收敛检查分别采用 20261204 与 20261205。九个量产照明组合各为 300k 射线。
- 返回扫描三波长 200、400、600 nm、三档 NA 0.0100、0.0125、0.0150 与 OPD −8、0、+8 mm。
  每芯每工况 20,000 条几何射线，固定种子 20261204 加芯号，两臂共用同一入射样本。
  独立光束复核以 NA 0.015、同样的五芯及波长覆盖连续扫描包络内的九个位置。

## 结果与核验

- `v1_read_only_audit.json` 记录独立旧版曲面极值与有限线段交点。
- `mechanical_clearance_audit.json` 记录逐件孔径、镜坯、镜座、扫描包络和逐对净空上下界。
  四组配对表按保守净空下界升序排列，表首十项即最紧十对。解析端点包络覆盖获准通光孔径；
  `beam_envelope_trace_hits.json` 提供独立 Optiland 命中点极值。按直接端点光线检查
  口径，采用完整镜座外包络检查其他光路的遮挡。
- `return_fts_verification.json` 给出逐臂和双臂同时入芯的计数矩阵、冻结版同口径的
  双臂像点中值矩阵以及逐芯可见度。`verification_summary.json` 给出 90 芯共同工况、
  135 芯全部工况和逐工况最差值。
- `radiometric_stage2_workpoint.json` 和 CSV 记录 L2 辐射与线性噪声仿真情景。
  涂层、双端口及缩放倍率为模型假设。第二阶段盲反演蒙特卡洛留用冻结结果。
- `figures/optical_layout_3d_2d.png` 包含 X–Y、Y–Z、3D 和晶圆附近侧视放大。
  同目录含照明分布、返回像质和通量仿真图。清单覆盖本版源码、文档、图表、数值输出
  和固定版本 wheel。解包目录、Matplotlib 字体缓存和清单自身从散列范围中排除，可通过
  运行环境、wheel 或数据重建。
- 几何门禁覆盖文档所列的保守尺寸假设。镜座的实际通光开口、安装支撑、灯头前伸和
  40 mm 探测器包络以外的光纤走线仍需实物图纸。本文的针孔几何、标量辐射和伴随 DFT
  检查属于 L2 范围。
