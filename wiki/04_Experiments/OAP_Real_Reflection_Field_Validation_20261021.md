---
type: experiment
status: reviewed
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/oap_real_reflection_field_20261021_v1/
  - ../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/
tags: [Zemax, OAP, real-reflection, native-POP, sampling]
---

# OAP 真实反射修正与原生光场验证

## 当前结论

独立修正版已消除原模型的镜后虚传播：原生反射方向为全局 −Y，镜面至下一参考面主光线路径由 −50 mm 改为 +50 mm。原模型、错误图和失败版本均保留。**几何修复不等于光场采样已通过，也不恢复原全谱/反演的物理资格。**

**本轮明确结果：真实反射及全部相邻传播段几何门通过；200/400/600 nm双偏振原生场成功生成、数组/功率/哈希核验通过，但完整复场采样门未通过。不是“全部验证通过”。**

2026-10-21 06:15 一次性检查已实际启动；确认前批处理已退出后继续最终固定居中模型的 200/400/600 nm、x/y 偏振原生 POP。只关闭脚本自行创建的 standalone 实例，未关闭用户已打开的 OpticStudio。

## 修改范围与模型身份

旧输入：`commercial_optical_train_fullband_20261020_v2/native_initial_01/400.000000nm_x/nominal.zmx`，SHA256 `474342c7ad8d40765c2a6a9944b04012007ed3107b66b57bd354a8505b7a7034`，未覆盖。

- 第3/6/8/11/13面厚度改为负值，遵守一次反射后顺序系统真实传播的符号约定；第4面坐标断点的 Y 平移同时反号。
- OAP 原曲率、抛物面参数、偏轴量、MIRROR 材料不变；不是另写反射公式生成一幅替代 Zemax 的三维图。
- RF 安装平移随真实分支修正。最终 `model_v3.py` 仅在 400 nm 用原生主光线作一次已知机械居中，再把固定平移用于所有波长：Par1=1.84792086845744 mm、Par2≈−5.0243e−15 mm。没有逐波长调角、波前拟合或未知膜层/腔长反演。
- 400 nm RF 主光线残差约 1.48e−15 mm；中间 `geometry_02` 的 1.24348e−5 mm 未通过 1e−7 mm 居中门槛，失败保留，未放宽。

当前最终实际模型：[real_reflection.zmx](../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx)。`geometry_03` / `native_layout_02` 是修复主反射分支后的中间控制，不再称为逐面资格最终版；它们未覆盖。

## 原生几何证据

`geometry_03/geometry_report.json`：49 条原生光线反射定律最大向量误差 7.35028e−16；3→5 主光线有向距离 +50.00000000000006 mm，49 条范围 49.5238883–50.4738909 mm，原生累计光程增量同为正。

已检查的镜后非重合段有向路径均为正；5→6 为同位置计算接口，允许零路径。400 nm 固定安装参数下输出主方向约 (0,−1,0)，几何方向标准差在浮点舍入量级。该点源控制不代表有限 EQ99X 发光区的全部光线都完全平行。

### 更严格逐面检查发现的问题及最终修正

06:29 `all_segments_01` 将检查加强至每个相邻面后，发现 `model_v3` 的1→2、2→3和10→11空参考面/坐标断点段含负路径。即使净物理元件间路径为正，仍不声称“每段全通过”。该失败和此前光场均保留，作为中间控制。

独立 `model_v4` 将初始空参考面向光源移动20 mm、入镜坐标断点移至镜面前5 mm、出窗口的空坐标断点向前移动5 mm，同时以相反的后续厚度补偿，逐项断言真实光学面3/6/8/10/13/15的旋转和相对位置不变。POP 的 SurfaceToBeam 同步 −203.2→−183.2 mm，光源物理焦点和束腰不变。v4第一次49光线检查出现D1圆孔外缘遮挡：移动第一参考面后几何 EPD 所指平面也改变，该失败 `geometry_04` 保留。

最终 `model_v5` 同时将空参考面的几何 EPD 从1 mm按183.2/203.2缩放至约0.901575 mm，保持原光源角范围和实际光学落点；**真实 D1 mm 圆孔没有缩小或放宽**。没有改变镜面/窗口/接收面的实际形状、材料、位置和光源焦点，也未调整科学门槛。

`all_segments_03/all_segments.json`：200/400/600 nm各49条原生光线，1→15全部14个相邻段检查通过（重合参考面允许零），横向共线闭合最大约1.15e−13 mm；所有真实传播段光程增量为正。最终400 nm RF主光线居中残差约4.11e−15 mm。

`reference_invariance_01/invariance.json`：对原生光线数组独立读回，v3→v5实际光学面相对交点/方向均在1e−9 mm/1e−10门内不变。400 nm x、1024点原生OAP/圆孔/RF复场相对差分别约3.60e−9、8.42e−10、8.49e−10（仅去全局相位），功率相对差约1.1e−11。它验证空参考面调整未改变实际光学定义，不是采样收敛证明。

### 最终模型的原生图

下图来自 `native_layout_03/corrected_scientific_model.zmx` 的原生导出；不是根据Python光线重画。物理D1 mm圆孔不变，新参考面处的几何EPD已同步变换。

![最终v5原生实际入瞳布局](../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/native_layout_03/actual_pupil_Isometric.png)

最终模型的原生POP幅度和相位仅重读保存数组绘制，不能把未收敛的衍射细节当作精确结果：

![最终v5的400nm原生辐照度和相位](../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/field_plot_06/native_field_irradiance_phase.png)

以下为主反射分支修正后的中间v3布局，逐面门后来发现问题，不能当作最终资格图：

![中间v3原生实际入瞳布局](../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/native_layout_02/actual_pupil_Isometric.png)

下图扩大几何入瞳至22.86 mm，仅帮助观察镜面覆盖和反射方向，不替代 D1 mm 物理孔径，不是科学计算输入：

![原生扩大入瞳观察副本](../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/native_layout_02/coverage_view_only_YZ.png)

## 原生光场、功率与采样的不同口径

使用 OpticStudio 2024 R1 原生偏振 POP 的 ZBF 复场，不由几何光线拟合生成场。原高斯子光源输入定义不变：OAP 焦距203.2 mm，准直束名义半径8 mm，每个相干子光源输入1 W；这是归一化的中心相干子光源控制，不是实际灯功率，也不是整个非相干扩展光源。

孔径前保存原生输出；D1 mm 圆孔按旧方法作实部/虚部三次插值、像素面积换算和8×8子像素面积覆盖的平方根幅度掩膜。裁掉的功率直接损失，不重新归一到1 W；下游原生 File beam 的输入总功率使用保存圆孔后场的独立功率和。下游计算重入孔径扩大只避免重复施加同一圆孔；物理 D1 mm 孔径没有放宽。

场保留原生时间/相位约定，轴为原生 beam 坐标，尚未声称已完成向 Python 全局右手坐标/偏振基变换。原生复数幅度不是 V/m；其模平方求和经原生报告闭合后为 W，除像素面积才是辐照度。

采样门槛明确分开：

- 本次探索性完整复场相对 L2（仅去一个全局相位）及总功率变化均 <1e−3；不排除孔径边缘，不作几何配准/波前拟合。
- 历史探测全谱 2e−5 门槛没有被替换、降低或在本次授予通过；本次没有重算全谱/反演。
- `fields_01` 是已修正真实分支但 RF 尚未最终居中的控制，12个原生场文件通过读取/有限性/功率检查，但1024→2048下游完整复场差约2.50–2.52%，未通过。
- `fields_01_stop_sampling_diagnosis.json`：圆孔后输入复场本身的配对差约2.13%，而总功率变化仅7.36e−8–7.94e−5。证据支持孔径离散误差是重要来源，但不能据此断言下游传播没有其他误差。

补充关键口径：`fields_02` 的400 nm x偏振在1024/2048点时，OAP端实际 dx 分别约135.462/135.457 µm，范围却由138.713增加到277.416 mm。**点数加倍不等于该输出平面步长减半**；该配对仅检验固定0.6 mm输入计算窗下的输入采样/输出范围敏感性，不能独立证明 OAP 空间离散收敛。为此另存 `native_fields_v3.py` / `run_fields_v6.py`，只把输入计算窗改为1.2 mm，并保持物理高斯束腰、孔径和功率不变，核对实际输出 dx。

`artifact_audit_02/artifact_audit.json` 已实际逐项验证12个最终模型算例：ZBF/NPZ 的 Ex、Ey、x、y、折射率和真空波长精确一致；原生模型/场文件哈希未变；功率和峰值辐照度与原生文本在1e−4相对容差内闭合。该容差用于原生文本有限有效数字的读回，不是光场收敛容差。保存小型源码/输入冻结副本，不复制环境或大型历史数据。

原生 `*_pop_report.txt` 是辐照度数据文本；代码同时检查 API 返回消息为空，但没有把这个文件冒充 GUI 的完整 Prop Report。当前安装的 API 属性/枚举已只读保存至 `api_metadata_01/pop_types.json`。逐面波光传播诊断和完整采样资格仍须分开对待。

官方使用说明同样要求同时检查实际网格范围、采样和逐面场，不能只看最终光斑或布局：[Ansys POP 检查方法](https://optics.ansys.com/hc/en-us/articles/42661958168083-Using-Physical-Optics-Propagation-POP-Part-1-Inspecting-the-beams)、[计算窗口与采样建议](https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v26102/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Suggestions_for_Use.html)。文档较当前2024 R1安装新，接口能力以本机 DLL 元数据为准。

### 最终基线定量读回：fields_06

12算例在325.844秒完成；`fields_06_readback/readback.json` 和 `artifact_audit_06/artifact_audit.json` 已独立执行。以下RF功率是每个名义中心相干子光源输入1 W时、2048网格的原生结果，不是实际灯功率或实机探测功率。

| 波长 | RF功率 x/y（mW） | RF完整复场1024→2048相对L2，x/y | 功率相对变化约 | 本次完整复场采样门 |
|---|---|---|---|---|
| 200 nm | 6.977458 / 5.475718 | 2.517381% / 2.517382% | 7.36e−8 | 未通过 |
| 400 nm | 7.102387 / 5.777412 | 2.511941% / 2.511942% | 2.97e−5 | 未通过 |
| 600 nm | 7.120507 / 5.823737 | 2.500738% / 2.500739% | 7.94e−5 | 未通过 |

进一步对照也保留了失败：中间物理面不变的v3控制在400 nm x、2048→4096时，圆孔输入复场差1.5630%、RF差1.7853%；将下游窗口3.2→6.4 mm并保持空间步长近似不变时，圆孔输入差仅3.33e−5，而RF公共区域复场差约7.2257%。因此**不能把所有差异直接归咎于圆孔掩膜，也不能把功率稳定或单纯加密点数当作收敛**。它们是明确的窗口/边界敏感性证据，不作为最终v5已经通过的证明。

当前仍需在新冻结版本中处理并核实：圆孔硬边离散、有限计算窗的折叠/边界影响、孔径后继承的pilot参数及逐面原生传播报告。这里列的是待检假设，不声称已确定唯一根因；不得用平滑孔径、截去误差区或降低门槛换取通过。

### 实际OAP空间步长减半：fields_07（最终模型）

400 nm x偏振，最终v5。输入计算窗0.6→1.2 mm，同时输入点数2048→4096，使输入采样步长保持不变，而OAP输出的实际 dx 从135.456914→67.730982 µm，输出范围277.415760→277.426101 mm，确实实现近似相同区域的空间加密，不仅是扩大数组。

`comparison_actual_spacing_07/comparison.json` 已完成：

| 比较位置 | 完整复场相对L2 | 总功率相对变化 | 1e−3门 |
|---|---|---|---|
| 原生OAP输出 | 1.636949% | 1.61e−5 | 未通过 |
| 圆孔后输入 | 1.563081% | 4.24e−5 | 未通过 |
| 原生RF端 | 1.785370% | 4.24e−5 | 未通过 |

这也更正了“只看1024/2048输入点数的小OAP差即可认证其空间采样”的潜在误读。**当前OAP复场本身也尚未取得严格空间采样资格**；既不能只归因于RF，也不能以点源几何完全平行替代波光精度验证。此单点对照不代表200/600 nm空间加密资格已完成。

`artifact_audit_07` 对该算例的完整ZBF/NPZ、模型哈希、功率和峰值原生文本闭合实际通过。新原生计算149.422秒，已退出；当前未留本任务运行中的OpticStudio实例，用户原先GUI窗口未关闭。

## 交付状态与一次性检查结束

`delivery_01/delivery_manifest.json` 已实际生成：逐面几何=true、原生数组/功率/哈希=true、field_sampling_pass=false、controlled_field_qualification_pass=false。保留13个最终版本原生场控制（12个基线+1个真实空间加密）和全部中间结果，保存完整Python代码、小型原始ZMX/reader/连接器/圆孔源和CORNING AGF/BGF副本，记录已安装原生DLL/EXE哈希。无密码/令牌，无大型环境复制。

分析逐文件索引、sources、log同步维护。新增打包检查独立存为 `finalize_delivery_v2.py`；原打包辅助v1按fields_07冻结清单字节保留，数值运行引用的模型/光学/圆孔代码未变。只有项目完整入口与对应本地软件/资料齐全时才可重现；保存代码不等于采样验证成功。

本次06:15检查已实际继续工作并交付上述通过/未通过结论，单次连续检查未超过1小时；不新建周期跟进，不自动进入全谱/反演。下次若继续应从最终v5及上述失败门出发，另建冻结计算版本处理采样，而不是重新运行错误旧模型或放宽门槛。

一次性任务 `06-15-oap` 已通过应用接口确认状态PAUSED，停止后续触发；没有手写调度配置或新增周期任务。任务管理方式参照 [OpenAI 官方说明](https://learn.chatgpt.com/docs/automations)，本次具体状态以实际应用回执及本地任务配置为准。

可直接打开的显示副本：[最终原生显示模型](../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/native_layout_03/corrected_display_model.zmx)，仅隐藏空参考面线框；[最终科学模型](../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx)保留科学计算参数。它们都是实际OpticStudio工程，不是自绘三维网格。

## 执行与复现

工作目录为仓库根目录。保存全部实际使用版本、原生模型、CFG、POP 文本报告、ZBF、NPZ 和逐算例 complete.json；入口均拒绝覆盖已有输出。`continuation.json` 仅表示最新步骤，不代替完整报告。

```powershell
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -u 'work/02_analysis_code/oap_real_reflection_field_20261021_v1/run_geometry_v3.py'
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -u 'work/02_analysis_code/oap_real_reflection_field_20261021_v1/run_fields_v5.py' --run-id fields_02 --budget 1800
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 'work/02_analysis_code/oap_real_reflection_field_20261021_v1/verify_fields.py' --run-id fields_02
```

这些原目录只用于追溯，重现时要指定新的 run-id；固定名称的几何/布局入口也须在独立新副本中指定新输出，不能覆盖本次记录。

本地 Python3.12.4、既有 pythonnet/netfx 和 OpticStudio API；读回/绘图使用既有 Anaconda NumPy1.26.4、Matplotlib3.8.4。原生 Zemax 是本次必需执行引擎，不是将原远端 GPU 数值生产静默替换为 CPU 全谱计算。没有新增远端数值作业，没有删除资料。

最终严格逐面版本入口（此前v3命令仅复现中间控制，不能混同）：

```powershell
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -X utf8 'work/02_analysis_code/oap_real_reflection_field_20261021_v1/run_geometry_v5.py'
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -X utf8 'work/02_analysis_code/oap_real_reflection_field_20261021_v1/audit_all_segments_v3.py' --name all_segments_03
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -X utf8 -u 'work/02_analysis_code/oap_real_reflection_field_20261021_v1/run_fields_v8.py' --run-id fields_06 --budget 900
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -X utf8 -u 'work/02_analysis_code/oap_real_reflection_field_20261021_v1/run_fields_v9.py' --run-id fields_07 --waves 400 --pols x --grids 4096 --budget 600
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 'work/02_analysis_code/oap_real_reflection_field_20261021_v1/verify_fields.py' --run-id fields_06
```

原目录和run-id均已作为证据保留；重现须换新输出名，不原样覆盖。固定输出名的几何/布局入口需独立新副本改输出位置；不改物理参数。全部中间包装器和引用基文件都必须保留，入口不是单个脱离项目目录的文件。源码和小型输入冻结副本的用途是哈希追溯，项目目录中的完整入口/依赖和原生软件环境才是复现入口。

## 适用边界

后续用户已明确要求放宽门槛并重算全谱/反演，另建 [[OAP_Corrected_Fullband_Inverse_20261021]]；该新批次采用3%工程继续门，不覆盖本页原1e−3失败或旧窗口限制，不因授权继续就宣称原严格采样资格通过。

不等待真实源参数，但继续明确采用已批准的名义铝镜/名义材料/中心相干子光源控制。未认证真实 EQ99X 完整发光分布、实际镀膜、接收耦合、整机精度、有限源积分、完整200–600 nm连续全谱或原反演。旧结果的限制见 [[../06_Issues/OAP_Virtual_Propagation_Diagnosis_20261021]]。
