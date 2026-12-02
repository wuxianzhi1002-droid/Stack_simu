---
type: experiment
status: draft
created: 2026-10-19
updated: 2026-10-20
sources:
  - ../../work/02_analysis_code/commercial_oap_validation_20261019_v1/
  - ../../work/05_reference_materials/commercial_oap_20261019_v1/
  - ../../work/04_results_and_datasets/commercial_oap_validation_20261019_v1/
tags: [EQ-99X, OAP, Zemax, POP, reproducibility, partial-coherence]
---

# 商用 OAP 模型下载、EQ-99X 尺寸匹配与局部实际验证

2026-10-20新设计：已实际建立有限口径OAP→1mm孔→3mm取光楔窗→RF厚玻璃的照明链，C79-80三波长复场进入二维腔/五ROI，修复POP缩窗功率和重复截边；三点空间检查通过，未生成完整谱或真实源模式积分。原厂DUV复参数缺失仍未解决；工程近似确认与完整边界见[新光路记录](Commercial_Optical_Train_20261020.md)。

2026-10-20后续接入：已新增本地复场文件接口，实际ZBF→明确假设的RF场转换→原8769腔/TMM/固定接收五ROI/严格ILS，400–402nm单模式5×101输出及只读输入文件复算通过。原网页及核未改，真实口径/中继/窗/镀膜及全谱/多模式资格仍未签发。见[外部光场文件接入结果与复现](External_Beam_File_To_Web_Spectrum_20261020.md)。

## 一句话结论

**可以下载商用 OAP 的原厂 Zemax 光学模型，并已实际导入、追迹与导出复场。** 本次不使用已有 Stack_Final.zmx / Stack_Final_2.zmx。直径25.4mm、有效焦距203.2mm的DUV OAP可作为低角展宽起始候选，101.6mm型号作收集能力/角展宽对照；不是最终采购结论，也不是“完整真实光路已通过”。

已实际通过：原厂模型聚焦、派生反向准直的内部光线几何、显式理想反射下三波长双偏振POP功率、独立圆孔FFT与Airy对照。独立重跑24个ZBF的Ex/Ey/x/y数组完全相同，详见`audit_02/delivery_audit.json`。尚未通过的项独立列为false，不用接口或重跑成功替代物理资格。

## 1. 厂商输入与选型口径

原厂资料下载日期2026-10-19，公开网页、动态下载列表、实际文件、URL、HTTP信息与SHA256均保存在reference目录的三个manifest中。型号命名中的小数点有时省略，不是254mm直径。

| 输入/候选 | 厂商数据 | 本次用途 |
|---|---|---|
| EQ-99X | 平均源FWHM 100×180µm，源出射NA0.47 | 有限源尺寸输入；不是单模高斯束参数或波长相关实测辐亮度 |
| Edmund #25-469 | D25.4mm，EFL203.2mm，母抛物面焦距101.6mm，R203.2mm，90°偏轴，DUV增强铝190–900nm | 起始长焦候选 |
| Edmund #25-468 | D25.4mm，EFL101.6mm，母抛物面焦距50.8mm，R101.6mm，90°偏轴，同DUV波段 | 短焦对照 |
| Edmund #37-269 | D12.7mm，EFL203.2mm，UV增强铝250–700nm | 仅保留下载记录/几何参考；**不作为200–600nm全波段器件** |

两款DUV型号图纸标明90%有效口径，本次按直径22.86mm解释。镜面边界投影到派生曲面坐标的完整裁切尚未实现/验证，不能据内部光线通过声称全口径通过。原厂平均反射率指标不是逐波长、逐入射角的复Jones算子。

来源：[EQ-99X](https://www.energetiq.com/eq99x-high-brightness-broadband-light-source)、[#25-469](https://www.edmundoptics.com/p/254mm-dia-x-2032mm-efl-enhanced-deep-uv-duv-90-off-axis-mirror/51231/)、[#25-468](https://www.edmundoptics.com/p/254mm-dia-x-1016mm-efl-enhanced-deep-uv-duv-90-off-axis-mirror/51230/)。原厂FAQ中的4/6/8英寸OAP组件可提供设计参考，其2/3/4倍放大描述对应含50.8mm收集镜的镜对，不用作单镜倍率证明。UPA2-OAP是安装适配件，机械STEP不等同于OAP光学模型。

### 原始文件保留

- `../../work/05_reference_materials/commercial_oap_20261019_v1/models_01/EO_25469_DUV_203p2/optical_model_06.zmx`：原厂UTF-16 ZMX，SHA256 `276e8adbaa99c68962389192fe563c2bd01f6a9554eeac7e916aedfe758a77a7`；下载URL `https://www.edmundoptics.com/document/download/539130`。
- 同目录`optical_model_05.zar`：原厂归档，SHA256 `e2527f30f128e43f3124dc695abd9f9125de97405821c4b378102cdd3258a761`；下载URL `https://www.edmundoptics.com/document/download/539129`。
- #25-468同名文件位于`models_01/EO_25468_DUV_101p6/`，原始ZMX SHA256 `068a99f304e1de6657b7fbba9fbda0f5c6d55747a51fb40f783e988b405a658f`。
- `support_01/EO_25469_DUV_203p2/drawing.pdf`、`reflectance_curve.pdf`及另一型号对应文件：原厂图纸/曲线；后者明示理论参考曲线，不是实测样品数据，不含完整rs/rp相位。原件只读，审图PNG在results的`pdf_review_01/`，已目视检查。
- 原厂ZMX是平行入射→聚焦的顺序模型，不能直接把文件打开就当有限扩展源→准直模型。原件未修改，导入运行使用另存副本，派生模型独立保存。

## 2. 尺寸匹配：源大小、焦距、镜径不是同一个要求

源位于焦面时，傍轴角FWHM约为源FWHM/f。这里是**全角FWHM**，不是硬截止NA、半角，也不是高斯束1/e²发散角。

| EFL | 100µm轴角FWHM | 180µm轴角FWHM | 25.4mm口径收集NA近似 | 22.86mm有效径近似 |
|---|---:|---:|---:|---:|
| 203.2mm | 0.492126mrad | 0.885827mrad | 0.0625 | 0.05625 |
| 101.6mm | 0.984252mrad | 1.771654mrad | 0.125 | 0.1125 |

这是由同一标称源尺寸算出的设计估计，不是实测光束。长焦减少源尺寸造成的角展宽，但同镜径收光范围更小；上述收集NA远低于源NA0.47，不能声称收集全部源光。最终样品上约1mm束径还需光阑、中继倍率与传播距离共同定义，**25.4mm镜径不等于样品束径**。

有限扩展源不可能经单镜成为所有光线同一方向的严格平行光，各源点对应不同方向。源点高斯亮度和互不相干求和仍是项目建模假设，不是厂商测得的相干矩阵。若要求比0.886mrad更小的角宽，需要进一步约束焦距/倍率/源面选择及通量代价，不能只说“匹配源大小”。

独立理想1mm圆孔首暗环标尺：200/400/600nm分别约0.243934/0.487868/0.731802mrad。源角展宽与此衍射不可直接标量相加；后续应逐模式传播并对探测功率求和，不另叠加Airy模糊。

![焦距、源角宽及独立圆孔控制](../../work/04_results_and_datasets/commercial_oap_validation_20261019_v1/matching_01/oap_matching_and_aperture.png)

## 3. 已实际运行的局部控制

### 3.1 原厂文件导入

`import_01/import_report.json`：本机OpticStudio API版本231205、Premium有效许可；两个DUV型号×200/400/600nm，逐例49条固定内部瞳面光线均有效且未被遮挡。最大几何聚焦半径203.2mm型号约1.04e-13mm，101.6mm型号约4.51e-14mm。该量是名义几何浮点一致性，**不是制造精度、真实光斑或衍射极限实测**。

### 3.2 反向准直几何

原自动ReverseElements/父曲面参考面重建尝试未通过，保留失败。最终`collimator_freeform_v3.py`用OffAxisConicFreeform在切平面顶点表达同一R、conic=-1、偏轴量的名义抛物面；不是从失败数据拟合光学参数，也没有改官方文件。

`freeform_03/`：两个EFL×中心、x=0.05mm、y=0.09mm源点，各49条内部光线，全部有效；通过全局矩阵重建镜面→观察面的位移与反射方向点积，确认确实向下游传播。中心方向RMS约2.4e-16rad，仅签几何控制。

203.2mm时半FWHM源偏移得到约0.245909/0.442635mrad平均角；101.6mm时约0.490891/0.883596mrad。与1/f趋势一致，但有限孔径离轴像差非零，不将这些单源点当完整光源ensemble。计算镜面半径100mm用于排查坐标，实际物理有效边缘未应用，故通量/全口径资格=false。

### 3.3 未指定镀膜的MIRROR并非理想反射：重要更正

旧`freeform_*/freeform_report.json`及`pop_oap_*/pop_report.json`中“ideal MIRROR/ideal coating”的文字对含偏振传播不正确，原历史文件保留不改，以本节和`audit_02`更正为准。

[Ansys Material说明](https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Material.html)指出，未指定镀膜的MIRROR采用厚铝默认复折射率0.7−7i，反射率小于1且依赖偏振。原厂ZMX的Coating为空，不能把它的偏振损耗称为该商品DUV镀膜实测效率。

600nm/x偏振原默认MIRROR输出功率0.9617240970611353W；只关闭偏振的诊断控制输出0.9999999999999947W。新独立`pop_lossless_control_v2.py`显式赋予内置`I.0`（零透射、全反射；已核对本机COATING.DAT及hash），保留偏振计算，以区分几何/导出误差与默认材料损耗。**I.0也是人工控制，不是真实商品镀膜。**

### 3.4 偏振POP→ZBF→Python功率控制

- `pop_lossless_02/`：f203.2mm，200/400/600nm×x/y，512²、初始宽0.6mm，参考高斯点模式在镜面处约8mm束半径；该GaussianWaist不是EQ-99X实测相干模式。
- `pop_lossless_03/`：600nm×x/y，1024²、初始宽1.2mm，保持初始采样间距，输出采样约改善一倍；只检验功率/有限性，不据此签复场或1mm孔边缘收敛。
- 八例ZBF实际读回均有限，最大输出功率偏离1W约1.60e-13W，预设门槛1e-9W通过。输出坐标、网格、pilot参数、原始Ex/Ey和文本/CFG/ZMX都保留。
- 原`pop_oap_02`使用窄输入窗口造成输出像素>3mm，不能解析8mm束或1mm光阑；`pop_oap_03`改为0.6mm输入宽后输出间距约0.2032mm，仍不够直接签发1mm硬孔收敛。
- 此处只签场导出/功率，不把未验证离轴pilot参考相位和绝对piston直接转为RF入射。此前自由空间共轭/SI换算控制仍不能自动推广成此处RF端口资格。

### 3.5 独立理想圆孔控制

`matching_01/matching_and_disk_report.json`：1mm均匀圆孔，固定8mm窗口，512→1024→2048 FFT与同频率网格Airy解析强度比较；这是独立Fraunhofer数值控制，不是OAP后实际传播/部分相干光束。

2048圆孔面积相对误差7.5486e-4<预设1e-3，中心|q|≤3/mm强度最大绝对误差2.8087e-4<预设2e-3，Parseval误差≤4.45e-16<1e-12；三项通过。采样范围有限，不声称整个连续远场全收敛。w=8mm理想高斯经1mm圆孔的0.007782透过比例仅为该控制函数积分，不是EQ-99X绝对通量或实际系统效率。

## 4. 独立复现、哈希与环境

本轮全部26个本地代码/入口保存在`work/02_analysis_code/commercial_oap_validation_20261019_v1/`，逐文件接口/失败状态见[代码索引](../05_CodeNotes/Analysis_Code_Function_Index.md)。只复用此前本地`zemax_pop_validation_20261019_v1/connect_probe.py`与`zbf_reader.py`，所有依赖hash在audit中登记。原始资料/旧实验/运行中GPU核均未修改；本轮没有远端作业号。

实际环境：Windows11，OpticStudio2024 R1.00 / API231205，Python3.12.4，NumPy1.26.4，SciPy1.13.1，Matplotlib3.8.4，pythonnet3.1.0，clr_loader0.3.1，netfx。现用解释器为项目`work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe`，不复制环境、不安装新依赖。

工作目录：项目根`D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu`。所有脚本要求独立新输出目录，现存证据禁止覆盖；无随机抽样/随机种子，光线瞳面点和三源偏移是固定确定点。

```powershell
& 'work/02_analysis_code/commercial_oap_validation_20261019_v1/reproduce.ps1' -OutputRoot 'work/04_results_and_datasets/commercial_oap_validation_20261019_v1/replay_02'
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' 'work/02_analysis_code/commercial_oap_validation_20261019_v1/finalize_audit.py' --output 'work/04_results_and_datasets/commercial_oap_validation_20261019_v1/audit_03' --replay 'work/04_results_and_datasets/commercial_oap_validation_20261019_v1/replay_02'
```

以上给出新目录的后续复现命令；本轮实际执行的是`replay_01`和`audit_02`。reproduce.ps1已实际运行：派生几何→六例理想反射POP→独立圆孔，三个进程stdout/stderr分别保留。`audit_02/delivery_audit.json`实际读回24对ZBF，Ex/Ey/x/y逐数组全等、独立几何/功率控制全部通过；这是**同机同版本这些控制的复现证据**，不保证任意电脑/版本或真实器件完全相同。

下载复现入口依次为`collect_vendor_assets.py --output <new collection>`、`download_models.py --collection <collection> --output <new models>`、`collect_support.py --models <models> --output <new support>`。重新下载时若厂家更新文件，应登记新hash，不覆盖本次原件。原厂导入入口`import_vendor.py --models <models> --output <new import>`；1024功率控制入口`pop_lossless_control_v2.py --output <new> --grid 1024 --width-mm 1.2 --waves-nm 600`。审图入口及参数保存于render_support.ps1。

`audit_01`是未带独立replay的初审；最终`audit_02`含全代码AST、厂家文件hash、完整NPZ光线/全局前向重建、ZBF实际读回和文件清单。controls_audit_pass=true只指这些控制；complete_optical_path=false。

### 失败保留

`reverse_probe_01`、`geometry_01–05`、`native_reverse_01`、`freeform_01/02`、`pop_oap_01`及`pop_lossless_01`均保留。自动反转未形成有效反向光路；grazing参考面/坐标/观察面位置控制失败，不能归为商品缺陷。pop_oap_01使用只读StopSurface接口失败，v2改写IsStop；pop_lossless_01把UTF-16目录按ASCII读而拒绝运行，v2显式UTF-16，原失败不抹去。最后版本关闭自己的独立OpticStudio实例，不关闭用户窗口；原生FRU警告也保留在重跑stdout中，未把警告自动当成科学失败。

## 5. 完整光路尚缺什么

| 项目 | 当前状态 | 下一步所需 |
|---|---|---|
| 官方名义OAP几何 | 导入/聚焦通过 | 已有本地模型，不再等旧ZMX |
| 点源反向准直 | 内部光线通过 | 真实口径/边界、机械遮挡与倾斜容差 |
| 理想偏振POP功率 | 三波长双偏振通过 | 完整复场网格/窗口/相位与坐标验证 |
| EQ-99X窗口 | 型号未给出 | 窗材料/厚度/角度/镀膜；200nm是否透过不能凭空假设 |
| DUV镀膜 | 只有平均指标/理论强度曲线 | 波长/AOI相关rs/rp复幅相或明确标注的代理假设，不能把默认Al当该商品 |
| 源多模式与绝对通量 | 标称FWHM/NA，非实测ensemble | 同一源分布求积/模式收敛，谱辐亮度/窗透过；无资料时仅报告有标签的相对量 |
| 光阑→中继/RF→样品五ROI | 此商用元件链未通过 | 实际元件、距离、固定坐标偏振基、功率/绝对相位登记后独立接入Python |

本轮没有把商用OAP场塞进运行中的其他任务，也没有给另一仿真核套用本轮资格。当前可以继续名义光路/明确假设下的控制；要称真实完整光路，需要上述实物与复场条件，不能降低门槛。已向用户询问EQ-99X输出窗配置，未联系厂商、购买器件或改变硬件。
