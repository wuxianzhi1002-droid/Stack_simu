# v57 原生三维布局与代表性光线图复现说明

## 任务绑定与输入

- TASK_ID：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`；REPORT_ID：`REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。
- 输入ZMX：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx`。SHA-256：`ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`（与任务绑定记录一致）。原文件只读，执行前后哈希相同。
- 输出图：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/v57_native_global_layout_figure.svg`。可选预览PNG同目录。
- 原生几何/光线数据：`native_geometry_and_rays_attempt3.json`；进程退出状态复核：`post_close_process_audit.json`；最终文件索引/哈希：`delivery_manifest.json`。关机警告保存在`native_api_shutdown_warning.txt`。前两次导出日志/检查点保留，没有覆盖。

## 复现命令与依赖

Windows PowerShell，从仓库根目录运行：

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v58_structure_figure/export_native_frames_and_chief_rays.py'
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v58_structure_figure/render_v57_native_layout_svg.py'
& 'D:/Program Files/Inkscape/bin/inkscape.exe' 'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/v57_native_global_layout_figure.svg' --export-type=png --export-filename='work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/v57_native_global_layout_figure_preview.png' --export-width=1800
```

已用Python 3.11.15 / POP_V2现存环境、pythonnet、NumPy和本机Ansys Zemax OpticStudio 2024 R1.00 ZOS-API执行。`native_common.py`依赖SHA-256：`df443a8bc0067b242d7daf7459626d5bf6cdce13957a69ad3b580ad405070af5`。SVG渲染脚本仅读原生数据与ZMX；不连OpticStudio。

导出脚本先检查原始模型哈希和无现存OpticStudio进程，再以ZOS-API只读加载原文件，导出39个surface global frame。它在内存中把波长槽1/光栅阶改为三组绘图用值，生成每组一个中心场真实光线并取12个面的原生落点；不调用Save/SaveAs，不改ZMX，不运行Huygens/PSF。执行时没有现存OpticStudio进程；自己的应用通过`CloseApplication`关闭。立即的tasklist快照与关机存在竞态，稍后的独立检查确认无OpticStudio/Zemax进程。关闭stdout出现`FRU__delta_init(): Attempt to start when running!`，原因未知；API输出正常且应用关闭，作为非致命运行警告保留。

## 图中数据及核验

- 每个光学面位置和局部姿态取ZOS-API `GetGlobalMatrix`；图用XYZ等比例正交等轴投影。处方`CLAP`圆形或`SQAP`矩形孔径轮廓通过局部曲面 sag 与全球矩阵放置；OAP按ZMX的曲率/圆锥常数绘制。红色法线箭头的方向来自本地曲面法线，图示长度固定45 mm以便辨认。虚线彩色光段为三个SUPRASIL入口—出口面之间的体内传播。
- 光线严格沿v57验证器所用中心场field4（x=y=0mm）、物面局部方向余弦(0,0,1)。绘图比较`200nm/order111`、`400nm/order56`、`600nm/order37`。200nm/111与600nm/37是本图的内存级示例阶次，不是已认证的全带级次分配/效率模型。
- 三组光线在12个记录面均返回success=1、error=0、vignette=0并到达探测面。400nm/m56探测器坐标与v57已保存主光线数据差0mm。最大逐面曲面方程残差为约`9.12e-14 mm`。探测面坐标分别为：200nm/m111 `(13.789,31.260)mm`；400nm/m56 `(-10.725,-18.228)mm`；600nm/m37 `(7.203,-25.532)mm`。

## 限制

图示为一条中心场几何光线/条件，不是每根纤芯的有限面积响应；不含PSF、像元积分、光栅效率/涂层、机械安装/棱镜未建模侧壁、容差或线宽验收。孔径轮廓表示Zemax处方的CLAP/SQAP，不等于已证明真实实体外壳。图的200/600nm级次只用于展示实际折叠与色散方向。静态文件/处方绑定与几何一致性检查属L1，不授予L2收敛或L3科学有效性。

## 文件哈希

- 导出源码：`756d61e8d71a43afb6e9cd7582992a1106b2ba3c7176c7673fbf6d94583e7bae`
- SVG绘图源码：`2e608c43fb4ccfa7eb30be711f96f19b3b9def1f2b59db06c04326494b153f7f`
- ZOS-API面矩阵/光线数据：`e10eb17996b08976e9ca1555f46508a630fb35dfb16187960c762da7443b11d4`
- SVG：`38518c4c5d0162c2a386b7bfc147cb14fc2d6c20eb22821f7c07e7b09427dc20`
- PNG预览：`5900d7afb7f03a6271165b4c3570b12217ba79d48a4112aa0732a2df6daec0f1`


完整交付清单：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/delivery_manifest.json`；其中登记源模型/脚本/复现说明、OpticStudio逐面坐标/光线输出、SVG、预览图和运行/失败日志。`native_api_shutdown_warning.txt`保留关机stdout告警。
