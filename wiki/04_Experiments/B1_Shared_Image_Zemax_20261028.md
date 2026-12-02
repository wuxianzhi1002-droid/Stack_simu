---
type: experiment
status: reviewed
created: 2026-10-28
updated: 2026-11-02
sources:
  - wiki/01_Projects/TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01.md
  - wiki/01_Projects/B1_Shared_Image_Zemax_TASK_STATE.md
  - work/02_analysis_code/b1_shared_image_zemax_20261028_v1/
  - work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1/
tags: [B1, shared-image, Zemax, P0, P1]
---

# B1共用像面五位置取样：P0尺寸与本机API条件

> **2026-11-02 状态补记：**2026-11-01回合只复核P0，未启动P1；本轮用户明确要求继续P1，因此复核了既有P1封存交付并完成Research只读审查。随后只新增v54版本标签更正副本，没有重跑Zemax。详情见文末“2026-11-02 P1续行与审查”。

## 结论

`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01` 的 P0 已完成；用户随后明确批准P1。本文前半保留P0尺寸/API条件结果，末尾新增P1原生反射光路和几何追迹结果。P1已交Research审查；不自动进入P2。

用户批准的G1主方案按**设计假设**计算：400 μm芯径、440 μm裸包层外径、绝对倍率2；50 μm芯径保留为G0备用。G1五端像面最近中心距500 μm，芯边名义净距100 μm、裸包层名义净距60 μm。这个正间隙只适用于所列裸纤圆柱假设，**不能证明涂层、端头、固定座、胶层或扇出后的实物可装配**。

G0按旧设计笔记的50 μm芯径、125 μm裸包层外径名义值和倍率0.25计算：相邻端中心距62.5 μm，裸包层名义重叠62.5 μm；对角端间距88.388 μm，名义重叠36.612 μm；相对端125 μm，恰好相切。该结果只否定“这五个裸纤端按该倍率共面紧排”的假设，不能否定单头顺序测量或其他结构。

## 计算口径与结果

物方五个200 μm直径ROI中心按任务书固定为C=(0,0)、Xm=(-250,0)、Xp=(250,0)、Ym=(0,-250)、Yp=(0,250) μm。对全部10对中心，使用纯倍率映射：

`image center distance = object center distance × |M|`

`signed clearance = image center distance − projected diameter`

正值表示圆周间隔，0表示相切，负值表示名义几何重叠。完整20行结果及每行来源/资格注记见[`geometry_and_clearance.csv`](../../work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1/geometry_and_clearance.csv)。

| 候选 | 图像芯径 | 像面最近中心距 | 最近芯边净距 | 最近裸包层名义净距 | 五ROI完整像面包络 | 近轴像方NA |
|---|---:|---:|---:|---:|---:|---:|
| G1主方案，|M|=2 | 400 μm | 500 μm | 100 μm | 60 μm | 1400 μm | 0.00625 |
| G0备用，|M|=0.25 | 50 μm | 62.5 μm | 12.5 μm | −62.5 μm | 175 μm | 0.05 |

NA仅按`NA_image≈NA_object/|M|`、物方NA=0.0125作近轴换算，不是Zemax计算结果。坐标翻转、轴交换、畸变、实际焦面和真实像点位置均未核查，必须留到获批的P1。

### 尺寸来源与未覆盖的装配条件

- G1的400 μm芯径、440 μm裸包层和倍率2来自用户对本任务方案的明确批准，是设计输入，不是厂商确认的产品规格。
- G0的50 μm芯径来自既有接收端设计记录；125 μm外径只作为未核实的名义假设，不据此指认某个商用品。
- 本地材料目录中没有找到本任务对应的光纤型号或尺寸表。涂层外径/材料、连接头或裸纤夹持结构、槽宽、端面固定、胶层、去涂层长度、端头轴向长度、扇出路线、弯曲半径都没有可引用尺寸。P0不补造这些数值。
- 若只看G1裸包层，最近中心距500 μm给出的零间隙OD上限是500 μm；有正装配间隙时允许外径必须小于该值。涂层或支架可能成为限制项，当前无法判定。

因此，G1的裸包层几何条件在名义数字上有正间隙；完整装配结论为**未确认**。G0五端同面裸包层排布按名义尺寸不通过，但不影响其保留为备用光纤/结构候选。

## 本机OpticStudio与API检查

本机注册产品为Ansys Zemax OpticStudio 2024 R1.00，实际文件路径为`D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00`，其中`OpticStudio.exe`、`ZOSAPI.dll`和`ZOSAPI_Interfaces.dll`存在。license配置指向`1055@localhost`，本地1055端口接受TCP连接；这条端口结果本身不证明API许可。

运行前没有发现既有OpticStudio进程。使用已有`POP_V2` Python 3.11.15和已安装的pythonnet，在确认无既有进程后启动自有standalone应用。ZOS-API初始化成功，`IsValidLicenseForAPI=true`，许可状态`PremiumEdition`；仅读取空白PrimarySystem模式（Sequential），随后关闭该自有实例。没有打开或保存任何用户模型，没有创建分析或执行追迹/PSF/POP。接口没有提供`app.Version`属性；版本身份来自Windows已安装产品登记和实际安装目录。最初用base Python 3.12运行时因缺pythonnet而未启动；没有安装依赖，改用现成环境后探针通过。失败记录保留在结果目录。

## 交付与复现

- 代码与说明：[`work/02_analysis_code/b1_shared_image_zemax_20261028_v1/`](../../work/02_analysis_code/b1_shared_image_zemax_20261028_v1/)
- 计算结果和运行记录：[`work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1/`](../../work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1/)
- 输入、尺寸来源、20行几何、环境/API报告、失败尝试及SHA256均列在该结果目录的`delivery_manifest.json`。
- 复现命令、Python解释器、范围限制见代码目录`REPRODUCTION.md`。
- `p0_validation.json`记录独立的本地结构/算术复核：两候选各10对、20行齐全；间隙公式、G1最小+60 μm及G0负间隙/相切判定通过；API许可和自有实例关闭记录通过。它不验证光学传播或实物装配。

P0交付和API许可探针通过；G1/G0计算只是条件化几何结果。实际商品尺寸、涂层/支架/扇出未确认。P0的Research复核记录见第8节任务交接；后续P1证据与边界见下方附录。

## P1 原生OAP反射与共用像面验证（2026-10-28）

### 执行范围与判定

根据用户对同一`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`的P1授权，本阶段仅在本机OpticStudio 2024 R1.00中建立和追迹名义序列反射光路。无云端/GPU；无PSF/POP、全谱、反演、光纤内部传播或网页改动。面型为名义理想OAP，不冒充厂商处方。

| P1检查项 | 结果 | 依据与边界 |
|---|---|---|
| 原生模型保存/重开 | 通过 | v44 `.zmx`由ZOS-API保存，在新自有实例重新载入并读回；SHA=`e39dbf1aff03fe3cc09974c367bf66bcf7bf0bce1dc16c57da2e3064c937d88`。 |
| OAP实际反射与方向 | 通过几何检查 | 两面类型均为“离轴圆锥自由曲面”，材料字段`MIRROR`，conic=`−1`。矢量反射定律最大闭合误差M1=`7.59e−16`、M2=`1.15e−15`。 |
| 每段传播和光程 | 通过几何检查 | 物面→M1、M1→M2、M2→像面均为正向；最大横向闭合误差`1.55e−12 mm`；几何空气光程跨样本范围`0.0005593 mm`。 |
| 固定像面、五位置映射 | 通过有限射线检查 | 同一像面用于200/400/600 nm；每波长110物方场点、每场9条瞳射线，共990条/波长；80个边界点作仿射映射独立检验，最大残差`0.552 μm`。 |
| 裸包层名义包络 | 裸纤圆形假设下通过 | 五端10对中心距离/440 μm名义裸包层有符号净距见下表，最近净距`+59.766 μm`。不是涂层、座体或实物装配结论。 |
| 衍射/串扰/耦合 | 未验证 | 本阶段没有运行PSF/Huygens/POP或有限芯面通量积分，不从几何光斑推断衍射或多模耦合。 |
| 实物装配 | 未确认 | 光纤型号、涂层、固定槽/座体、胶层、去涂层长度、扇出及弯曲尺寸均无来源。 |

### 名义模型与原生布局

最终候选为`work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx`：

- M1：`R=−406.4 mm, Y0=−406.4 mm, conic=−1, material=MIRROR`，顶点约`(0,0,20) mm`；物面至M1顶点`406.4 mm`。
- M2：`R=−812.8 mm, Y0=−812.8 mm, conic=−1, material=MIRROR`，顶点约`(0,−500,20) mm`。
- 固定像面位于M2顶点后`813.0 mm`，全局原点约`(0,−500,−793) mm`，沿反射后的−Z方向传播。OAP符号和像面焦距来自保存的Zemax原生v42/v43扫参；不是商用品参数复制。
- 原生布局由OpticStudio `Tools.Layouts.Open3DViewerExport`直接导出，绑定上述模型SHA：[`YZ视图`](../../work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v46/v44_native_layout_YZ.png)、[`等轴测视图`](../../work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v46/v44_native_layout_Isometric.png)。布局工具显示81条配置射线；110个场点的完整证据在追迹CSV/JSON中。

正式追迹在200、400、600 nm各对990条场—瞳射线分段执行。每波长的M1入/出、M2入/出和像面端点均990/990有效。有限瞳采样给出的最大像方`sin(angle)`约`0.006277`，近轴`NA_obj/|M|`约`0.006249`；两者都是几何/近轴指标，不是实际纤芯接受率。名义半口径下M1足迹最大半径`7.758 mm`、口径余量`92.242 mm`；M2足迹`7.337 mm`、余量`24.992 mm`，均无渐晕标记。五个ROI中心几何射线的最大半径：C `1.254 μm`、Xm `4.409 μm`、Xp `4.409 μm`、Ym `4.374 μm`、Yp `4.427 μm`。这不是衍射PSF。

| 端点对 | 像面中心距 (μm) | 裸包层名义净距 (μm) |
|---|---:|---:|
| C–Xm | 500.109 | +60.109 |
| C–Xp | 500.109 | +60.109 |
| C–Ym | 499.766 | +59.766 |
| C–Yp | 500.452 | +60.452 |
| Xm–Xp | 1000.218 | +560.218 |
| Xm–Ym | 707.261 | +267.261 |
| Xm–Yp | 707.261 | +267.261 |
| Xp–Ym | 707.261 | +267.261 |
| Xp–Yp | 707.261 | +267.261 |
| Ym–Yp | 1000.219 | +560.219 |

原生映射Jacobian近似为`[[-2.000436,0],[0,-2.000440]]`，表现为两轴反转；200 μm物方ROI映射约`400.088×400.087 μm`。P1原生追迹摘要中一个方便字段曾有×1000单位误差；最终结果由v53后处理直接从Jacobian×200 μm重算，v45原始交点和中心位置未受影响。相应失败和更正版本保存在结果目录，不隐去。

### 本地交付与复现

- v44模型/保存重开报告：`work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/`、`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v44/`。
- v42/v43 OAP符号及焦面扫描：对应编号的`work/02_analysis_code/`与`work/04_results_and_datasets/`目录。
- v45完整原生追迹代码及数组：`work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v45/`、`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v45/native_segmented_ray_data.csv`和`native_segmented_trace_summary.json`。
- v46原生布局代码、PNG与模型签名报告：对应编号目录。
- v53校正后处理代码、逐场NA表、结果说明、失败记录和`delivery_manifest.json`：`work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v53/`、`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/`。manifest SHA256=`cabc014debcb303201f6fea9d0dac674951449437e73040b96cc14b91b16535b`（37个文件，缺项0）。
- Python环境为本机`POP_V2` Python 3.11.15、NumPy 2.4.4及已安装pythonnet；无新增安装。准确运行顺序、命令、依赖、输入/输出和边界见v53 `REPRODUCTION.md`。

### 验证边界和下一步

本次通过支持的是**名义OAP序列几何反射、传播、固定像面与几何包络**。没有确认商用品OAP或实际纤维/夹具可采购、可装配，也没有波动光学、通量串扰、光纤接受或测量精度证据。P1交付后停止，交Research核模型、原始数组、映射、SHA和边界；不自动进入P2。

## 2026-11-01 P0复核（当前交付）

用户本轮再次明确授权 `TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01` 的 P0，G1 主方案为400 μm纤芯、440 μm裸包层设计假设、|M|≈2，50 μm芯径为备用；完成后交Research审查。本次没有启动或排队任何GPU/远程任务，也未进入P1。

### 本轮结果

- 新复核目录：代码 `work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/`；结果 `work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/`。入口为`p0_recheck.py`，复现命令和边界见同目录`REPRODUCTION.md`。
- 2026-11-01 14:50:58–14:51:07（北京时间）本机运行约9.4秒。生成`p0_inputs.json`、`dimension_sources.csv`、`geometry_and_clearance.csv`、`p0_environment.json`、`p0_api_probe.json`、`p0_summary.json`、`execution.log`及`delivery_manifest.json`。
- 两方案各有全部10对中心间距，共20行。独立算术复核无失败：G1最近中心距500 μm、纤芯边缘间隙100 μm、440 μm裸包层假设下最近净隙+60 μm，五ROI全包络1400 μm。G0按50 μm芯、未证实125 μm外径和|M|=0.25计算：邻近净隙−62.5 μm、对角−36.612 μm、相对位置0 μm。G0共面裸纤几何不成立不等于单头顺序采集等方案不可用。
- G1尺寸是用户批准的设计假设，未识别实际产品或厂家数据。涂层、去涂层长度、座体/固定槽、胶层、端头、扇出及弯曲半径均为未知；裸包层+60 μm净隙不能证明实物装配。
- 本机OpticStudio 2024 R1.00及ZOSAPI程序集存在。当前自有standalone无追迹探针返回initializer成功、API许可有效（PremiumEdition）、空系统模式Sequential、自身关闭成功；启动前无OpticStudio样进程。刚关闭时快照曾见PID 11160，随后独立查询已无该进程；没有强制终止。控制台出现`FRU__delta_init(): Attempt to start when running!`提示，未影响有效许可回执，但来源未确定。
- manifest共14项；封存时均存在且哈希匹配。manifest SHA256=`49a468d33227aecbc5c375f49c02307c1599d7ce961c7d3218fe4a392bd3e768`。其状态页输入SHA是复核运行前的快照；本次交付后状态页已更新，因此当前状态页SHA与清单值不同（封存值`3e5c91e343082c2add63361b8c0f54961de9bb7f8f9b7885ecd673c420f4bfd2`；最终状态页SHA=`95bb0a6577942a39db1e65ff4c99d087a075adcaf76dc9ac2a78e8c829e47268`），属于有意的后续状态记录，不是输入结果被重写。其余清单项仍按封存时哈希核验。

### 当前停止点

本节记录的是2026-11-01当时的停止点：P0交付完成，本轮范围止于P0。2026-11-02用户已明确要求继续P1；当前状态见下文新增P1续行记录。

## 2026-11-02 P1续行与Research审查

用户本轮要求在P0通过后继续P1。P1原生几何追迹已于2026-10-28完成；本次先核对当前OpticStudio进程（未发现运行进程），逐项校验v53交付清单，再由Research只读复审。因此没有重复启动模型或追迹。

- Research核查`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/delivery_manifest.json`列出的37项文件：均存在，当前大小和SHA256与manifest匹配。manifest自身SHA256仍为`cabc014debcb303201f6fea9d0dac674951449437e73040b96cc14b91b16535b`。
- 支持通过的P1范围：本机OpticStudio名义双OAP序列几何；两面为MIRROR，光线符合反射定律并沿三段正向传播；200/400/600 nm共用固定像面；5个ROI中心、80个边界点及辅助场点映射；有限射线样本的名义口径检查。完整数值和边界见本报告前文及v45原始追迹CSV/JSON。
- 映射Jacobian约为`[[-2.000436,0],[0,-2.000440]]`；最大仿射边界残差约`0.552 μm`。该残差有测量结果，但任务没有为P1指定相应工程验收阈值，因此不据此宣称精度达标或不达标。
- Research发现v53后处理结果JSON内部`version`字段误写为`v47`。v53原始文件和37项封存件均保留，不覆盖。新增v54只修正元数据标签并附来源说明，全部数值及其他字段逐项相同；此操作没有重新计算光线或启动OpticStudio。
- 更正代码：`work/02_analysis_code/b1_shared_image_zemax_20261102_p1_v54/correct_metadata.py`；复现说明：同目录`REPRODUCTION.md`。本机命令：`python 'work/02_analysis_code/b1_shared_image_zemax_20261102_p1_v54/correct_metadata.py'`，退出码0。输入SHA=`1a95e70420227f5ee7fa3e56055980d27032edb106d8f0a0e0422e0754e0ecad`；更正输出`work/04_results_and_datasets/b1_shared_image_zemax_20261102_p1_v54/p1_derived_metrics.json` SHA=`bbaa406e5b3c4398bb77c44bdf05086fb634d97196f45be25bad93bb43091898`；回执`metadata_correction_receipt.json`记录源/输出哈希和数值内容一致性。
- 未通过/未验证：OAP商用品号、面型公差、真实有效口径/镀膜/支架；光纤涂层、端头、胶层、固定座、去涂层长度、尾纤扇出和弯曲路由。`+59.766 μm`只是440 μm裸包层假设下的名义间隙。未做PSF/POP、有限芯响应、串扰、耦合、光纤内部传播、全谱或反演。

**结论：P1限定的名义几何反射与共同像面验证通过，交付经Research复核；不代表完整装配或衍射/光谱资格通过。当前停在P1，P2仍需另行授权。**
