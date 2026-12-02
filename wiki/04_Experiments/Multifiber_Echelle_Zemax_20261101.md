---
type: experiment
status: draft
created: 2026-11-01
updated: 2026-11-02
sources:
  - wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md
  - work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20/native_p1_seed_report.json
  - work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v21/physical_audit.json
  - work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v24/conical_grating.json
  - work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v25/finite_format_report.json
  - work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v26/camera_input_reconstruction.json
tags: [multifiber, echelle, Zemax, native, ongoing]
---

## 2026-11-02 21:46 +08 P2状态更新：v71按用户要求暂时挂起

v71当前执行目录为`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71/`。用户要求暂时暂停后，主Executor以进程挂起方式保留Python PID 25332及其OpticStudio子进程PID 1848；两者仍存活，未终止。进程CPU计时在两秒复核间隔内未增加。

最新落盘`continuation.json`为286/905、errors=0（21:44:39 +08）。已完成数组共286个，逐个只读核有限性均通过，形状均为256×256；NPZ=286、TXT=286、CFG=287。进度按芯路分布为纤路1完成181/181、纤路2完成105/181（节点1–105）、其余三路尚未开始。CFG比已完成场点多1，未推断用途。

此批次参数为400 nm/56级，五路、每路181个完整400 μm芯等面积节点、256²瞳、256²像面/0.5 μm、固定9 μm像元及非归一化。模型保存在`work/01_simulation_models/multifiber_echelle_zemax_20261101_v71/fixed_v57_181node_full_core_400nm_order56.zmx`。未到905点的后处理阶段，尚无该版本完整像元积分、色散或LSF结果；无delivery manifest。该进度不构成全带覆盖或最终线宽资格。恢复时先复核进程、检查点和文件数，再仅恢复现有挂起进程。

## 2026-11-02 P2进展：五路完整芯抽样 Huygens 与数值对照

本次用户询问“P0通过后为何未进入P1”后，按既有多光纤Echelle任务身份继续执行。此任务已由P0前置核查进入P1，并进一步到P2；P0通过不是自动物理合格证明。P1几何光路和共同探测面检查已有前序证据，本节记录P2原生衍射响应。

### v60：400 nm、56级的37节点完整圆芯离散积分

对五根直径400 μm圆芯，每根取37个等面积位置，每点调用OpticStudio原生Huygens PSF，共185点。沿用v57固定模型；输入源点位置/面积权重来自v43，但不复用v43几何光线。设定瞳128×128、像面256×256、像面步长0.5 μm、`Normalize=False`、`UseCentroid=False`。v57/v59先前独立核定Huygens数组轴为`image_y,image_x`，且Huygens中心与主光线的偏移差小于0.00005 μm。

185个PSF均完成且数组有限，OpticStudio自有应用已关闭。按面积权重在固定绝对探测器坐标累积，并以9 μm像元做0.5 μm子像元中点积分；不对裁光/窗口外功率重新归一化。400 nm、56级的初步五路投影线宽为0.007820–0.008275 nm。因原生像面网格、计算窗口、源点数和波长差分尚未全部收敛，该结果只作为P2初值，不是最终FWHM资格。

v60原交付清单有564项，唯一哈希不符为`local_run.log`：程序先写manifest，之后PowerShell`Tee-Object`追加末尾状态行造成文件变化。重新核对185个原生Huygens NPZ均匹配manifest。原记录不修改、不掩盖日志差异。审计报告及复现材料见`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/`和`work/02_analysis_code/multifiber_echelle_zemax_20261101_v60/`。

### v61/v62：像元面积积分步长

v61独立只读后处理在读数据前因根目录路径计算少一级失败；未启动光学程序或数据处理，错误保存在`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v61/preflight_failure.json`。v62使用新版本入口修正路径，读取v60原生数组，以0.5和0.25 μm两种中点子像元步长重复固定9 μm像元积分。v60的185个NPZ全部SHA一致；v62交付清单11项缺失0、哈希不符0。五路FWHM绝对差1.20e-6至2.52e-6 nm、相对差0.0047%至0.0316%，积分功率差0%；均满足该项FWHM变化≤0.0005 nm且≤3%、功率变化≤1%的门槛。这仅验证对同一0.5 μm原生Huygens图的像元积分数值步长。

### v63：Huygens瞳采样128→256

基于哈希固定的v60计算引擎，仅将瞳网格从128×128提高到256×256，重复五路×37个源点。新模型及结果另存，185/185完成、errors=0，应用已关闭。相同0.5 μm像面网格及积分口径下，五路FWHM绝对差2.13e-6至4.13e-6 nm、相对差0.0233%–0.0521%；非归一化面积积分功率变化0.4317%–0.4746%。均满足FWHM变化和功率变化数值门槛。PSF窗口边缘采样行/列功率占比最大7.49e-5，但尚未通过窗口扩大对照，不能据此单独宣称窗口收敛。

OpticStudio控制台最后出现`FRU__delta_init(): Attempt to start when running!`提示；本次调用仍以errors=0完成185点并正常关闭自有应用。提示已如实记录，尚不能解释其根因或证明无影响。

### v64/v65/v66：最差边缘场点的像面网格与窗口筛查

为继续区分像面采样和有限窗口影响，v64固定模型、400 nm/56级和256²瞳采样，对v63每根光纤中Huygens边缘行/列功率占比最大的一个源点（共5个点）做两种新增原生Huygens设置：512²像面采样、0.25 μm步长（保持约128 μm窗口）；512²像面采样、0.5 μm步长（将窗口扩大到约256 μm）。十个分析均有原生网格和CFG/TXT/NPZ，10/10完成、errors=0，应用关闭；v64 manifest32项自核缺失0、SHA不符0。

v65按v63/v64报告和原始数组做只读审计，595项来源manifest文件全部匹配。v65将同一场点对应的两种设置各列了一行，故每点重复一次；v66逐项证明五对内容相同后去重成5个唯一场点，未改v65。v66清单缺失0/SHA不符0。**同窗口网格加密**（v63 256²/0.5 μm 对 v64 512²/0.25 μm）时，五点积分强度变化为0.0000052%–0.0000755%，峰值最大差0.152%；共同粗网格点的强度逐点相同。**窗口扩大**（v63 256²/0.5 μm 对 v64 512²/0.5 μm）后，五点新增积分强度为原扩大窗口捕获总量的0.3896%–0.3963%，均小于任务书1%的接受功率变化限。结果说明小窗口边缘样本行/列的功率占比（v63最大约7.5e-5）不能单独代表窗口外未采到的总尾部功率；扩大窗口对照更直接。

这仍是每路一个最差边缘源点的筛查，不能据此宣称完整芯响应的窗口/像面收敛，也没有从这五个单点PSF计算最终提取线宽。v64控制台同样出现一次`FRU__delta_init(): Attempt to start when running!`提示；尽管10项完成且API errors=0，根因与影响均未确认。原生输出均保留。

### v67/v68：91节点完整芯积分启动与环境修复

v67的计算入口在OpticStudio连接前因解释器缺少`pythonnet`而退出；失败JSON及manifest保留，未启动Huygens。复现说明已指定本机`POP_V2`环境。为避免覆盖失败记录，v68使用同一冻结光学引擎和新目录，仅修正版本标识/输出命名，并由`POP_V2`运行。v68最终于2026-11-02 20:10:11 +08完成455/455原生Huygens场点，errors=0、数组有限、自有OpticStudio应用关闭；五路像元积分输出均存在。条件为400 nm/56级、每纤91等面积芯点、瞳256²、像面256²/0.5 μm。

37点基准选v63而不是v60：v63与v68瞳采样均为256²，固定像面、波长、级次和像元设置；v60的瞳采样为128²，若与v68直接对比会混入瞳采样变化。37与91点集由`nc.disk(n)`确定性生成且不嵌套，节点数与节点位置同时改变，因此只能作为有限离散积分设置敏感性比较，不能称为严格的嵌套收敛证明。

### v69/v70：37与91节点完整芯结果的只读对照

v69首次审计已生成结果，但汇总节点标签误写为v60；审计输入哈希和像元数据实际来自v63。保留该版本及输出，不将其作为最终审计引用。v70为独立更正版本，只做Python后处理，不连接OpticStudio、不修改原场数据。v70核对v63/v68来源清单中563/563和1373/1373文件的实际存在、长度及SHA，审计640个Huygens场点的有限性、形状、坐标和面积权重，核对两版共同设置无差异，并检查像元中心位于相同固定8192²、9 μm探测器格点。输入SHA匹配；v70输出清单2项均匹配，五路CSV和JSON完整。

五路v63→v68未归一化积分功率变化为−0.00193%至−0.00285%，质心移动0.376–0.466 μm，像素图相对L1差异7.21%–9.77%。按同一中央色散方向投影的FWHM变化依次为：纤路1 +0.00003983 nm（+0.501%），纤路2 −0.00013234 nm（−1.660%），纤路3 +0.00023423 nm（+2.994%），纤路4 −0.00020033 nm（−2.420%），纤路5 −0.00009279 nm（−1.148%）。FWHM变化量在既定单项差值限内，但纤路3接近3%界限；更重要的是源点集合不嵌套，此结果只说明37点与91点两个有限求积设置在该工况下存在可见的像素分布差异，不能据此宣告源积分收敛。仅400 nm/56级，不能外推全带或最终仪器线宽。

v70固定代码SHA256=`387c7bca9be0ed8d3a15e7651135058a4db2ad1e7bf8cfa7e18765f6fc392c0e`，复现说明SHA256=`2da6468f1cebccb49ccc2810af46e04b34e04cef1bf1dc2b8d24169c7216ca0d`；结果JSON SHA256=`e89b193a967263b687c9acea0d26d6597946456c5ed75558b61b930c9e074828`，交付manifest SHA256=`c8d40accd89ed8d1e8991d44b711880dbc5cb2104c4912df200a1ae5a0827be5`。manifest逐文件登记结果JSON与CSV，源文件哈希也记录在JSON。

### v71：181节点/纤芯原生Huygens（运行中）

v71沿用v57固定处方和既有完整芯源点生成规则，只将每纤源节点数提高到181；五路共905个原生Huygens场点，400 nm/56级、瞳256²、像面256²/0.5 μm，固定9 μm像元，非归一化。运行前进程检查未发现OpticStudio；本次自有计算于2026-11-02 20:20:50 +08启动。2026-11-02 20:23:20 +08检查continuation为6/905、errors=0、NPZ为6；Python PID 25332及OpticStudio PID 1848仍在运行。输出目录、原生模型和逐场配置独立保存；控制台日志在同名版本目录外。此批次尚未完成，因此尚无181点像元积分对照结果，也不能判源积分收敛。

代码SHA256=`2b6a59ef99a3b930a1a03b606bed742af9006d18227d9c198adda46c9e542619`；复现说明SHA256=`28839e9ae689c6c3cd9d60425974f8c444cdfc0f9598ca34e71e0505e7e8d55a`。结束状态须依据续跑记录、905个完整NPZ、有限性/权重、模型与manifest复核。

### 当前P2状态与下一步

**已有局部通过：** 400 nm/56级、37节点离散芯面积采样下，像元积分步长0.5→0.25 μm和Huygens瞳采样128²→256²均达到对应数值变化门槛。

**仍未通过/待验证：** 完整芯Huygens像面采样和窗口扩大收敛（目前仅五个最差边缘场点）；源面面积积分的严格收敛（37/91节点集合不嵌套且像素图差异仍为7%–11%）；同级次λ差分步长；200/400/600 nm及代表谱段/全带；最终多级次全带覆盖、真实提取线宽、五路同时输入串扰、三路备用和真实器件效率。不得把上述单色局部结果称为五路全带FWHM≤0.020 nm通过，也不能据其外推整机实验表现。

代码/复现路径：

- v60：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v60/`；原生输出：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/`。
- v61失败与v62只读收敛复核：相同版本号的02/04目录。
- v63瞳采样加密：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v63/`；原生模型及结果在相同版本号的01/04目录；控制台记录在`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v63_console.log`。
- v64最差边缘场点的像面采样/窗口原生Huygens小试：同版本02/01/04目录；v65对照和v66去重审计只读引用它与v63原生数组，未覆盖前版。
- v67/v68 91节点/纤芯原生Huygens及完整PSF/像元积分：相同版本号的02/01/04目录；v67解释器失败保留，v68 455/455完成。
- v69初次对照与v70更正审计：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v69/`、`..._v70/`及相同版本号04结果目录；v70以v63（37点、瞳256²）对v68（91点、瞳256²），限于单色求积设置敏感性比较。
- v71 181节点/纤芯原生Huygens：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v71/`、`work/01_simulation_models/multifiber_echelle_zemax_20261101_v71/`、`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71/`；当前尚在运行，控制台日志为`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71_console.log`。
- 每个版本的`REPRODUCTION.md`列出命令、环境、输入、范围与资格边界；逐文件SHA见各自delivery manifest。

# 五光纤Echelle＋交叉色散棱镜原生验证：阶段报告

- TASK_ID：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。
- REPORT_ID：`REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。
- 本次执行归属：2026-11-01隔离Executor `/root/echelle_executor_isolated`；仅接续本任务，不使用旧B1聊天结论作为当前结果。
- 本稿证据截止：2026-11-01 15:49 +08，实际版本v8–v28。P0部分原生小验证、P1固定几何/有限源诊断已执行；P2–P4尚未完成。本报告不是最终资格报告。

## 当前结论

已建立可保存重开的真实反射中继、原生反射79 lines/mm光栅、真实有限三棱镜和共同固定8k面阵。conical固定布局的工作级代表主光线可正传播并避开已建实体，但**当前单OAP成像候选不满足全场像质目标，尚未取得任何一路200–600nm全带FWHM≤0.020nm资格**。所有失败版本保留，正在允许的最多三面真实反射成像镜组内继续联合优化。

v25的几何接受1.0不表示线宽通过。200nm有限芯/瞳几何像斑约8×6mm，而400nm约0.05×0.04mm；此量是几何包络，不能当FWHM、PSF或真实仪器线宽。v26分离诊断支持大视场离轴成像是主要瓶颈：固定近芯中心点的Camera入射方向RMS约1.36–1.69×10⁻⁸rad，光瞳约53–66mm，未见数量级的UV光瞳放大。

## 固定输入和结论边界

五路完整直径0.400mm圆芯、非相干均匀辐亮度，中心y=-1.6/-0.8/0/+0.8/+1.6mm，实际出纤NA0.00625且各纤轴平行源本地z。v10及之后直接对完整源面/圆锥作正交坐标旋转，源芯面垂直自身主轴，未用点源或零NA替代。名义低NA是用户批准的概念输入，不是对真实光纤的测量结论。

真实两抛物面中继约0.1倍；f_col=500mm，79 lines/mm输入原生密度0.079 lines/µm；名义单8192²、9µm像元、有效73.728²mm面阵保持固定。v20光栅局部槽向入射10°是分光几何变量，不是源NA/纤轴倾斜或样品腔β。实际出射与回溯入射方向(-k_in)夹角20.0273°，与传播入射k_in的夹角约159.9727°；具体向量在v19 layout_candidate.json保存。

材料调整：本机MISC F_SILICA目录下限210nm、CAF2下限230nm，因此不外推到200nm。独立候选改为HERAEUS SUPRASIL_1_2A三棱镜，目录有效区间184.95–2325.9nm，目录区块及SHA保存。此为相对任务种子CaF2的明确材料调整，不能称原CaF2组合已验证。镜面暂用理想反射，真实镀膜/闪耀/体吸收/相机QE和总UV效率均未获资格。

## 已执行阶段及主要证据

| 阶段/版本 | 实际证据 | 可支持范围 |
|---|---|---|
| v6历史断点审计，v8保存审计 | v6源码/config/model SHA与历史JSON匹配，6组光栅方向小测试存在 | 完整性与该方向小测试，不能代替全系统 |
| v8→v9棱镜坐标修复 | v9 p0_native_report.json，200/400/600nm单有限棱镜Snell角差约1.25e-16/5.55e-17/1.67e-16rad | 原生接口/方向与独立方程一致 |
| v10完整圆芯中继 | 37/91面积节点×61角节点、显式72边界点/NA边界；名义五路样本接受1.0、边界native成功 | 抽样几何接受；边界像宽x40.2007–40.2108µm/y40.0002–40.0301µm，不能升为PSF |
| v13/v16单OAP初布局 | 原生模型存在、配置hash固定；v17指出真实实体碰撞/已失光后虚路径 | 失败候选，不能因terminal error=0放行 |
| v19→v20 conical物理布局 | v20原生.zmx、27配置hash全同；v21首阻挡审计45/45工作chief到达固定面阵 | 代表几何可达；1445段首失光前最大定律角差2.12e-12rad，最小正向43.19mm |
| v21→v24专项fixture修复 | v21负初段fixture方向失败保留；v23写numpy.bool_失败保留模型；v24正初段端点定义din，六组m0/±1/-55/-56/-57全部通过 | conical原生方向/符号与单位门，不是谱仪像质 |
| v25有限源与1nm格式 | 200–600nm/1nm，4692配置、23460通道记录，544排除级次原生粗网格核；实体hash全部一致，errors=[] | 一固定单OAP候选的原生几何数组；源37→91×角61代表批仍显示大场像差，无最终碰撞/覆盖/LSF通过 |
| v26原生Camera输入重建 | 由实际原生输出反射逆推输入，另用v20 P3/Camera端点复核 | 命中点误差约2e-10mm、方向约2.34e-12；允许快速几何镜组搜索，不能作为PSF |
| v27/v28三镜搜索 | 真实conic求交/反射，本地原生输入；v28来源为原厂本地三Standard球面镜样例 | 仅候选搜索，尚未原生重放/通光/PSF资格，不以optimizer.success通过 |

v25实际运行约15:41:32–15:47:34 +08；全配置共同实体SHA：`eaa699207ae476492a0631cd149afa4588ae66345f03785ff0ecca0da1e03a37`。输入原生v20模型SHA：`54c098a8ed95af2c63d1ab8c0c5e8e57ea423a6d1e4b04293407d54372682e8e`。所有级次仅改变m/λ，不逐级次重摆镜面、棱镜或CCD。

## 当前失效与保留的缺口

单OAP候选为像质失败，几何像斑包络不能替代P2原生Huygens。v25的37/91面积加密不是Huygens芯面积分收敛测试。尚未完成：全有限芯/瞳逐段实体首阻挡核、级次边界自适应加密、不同j/m/λ轨迹最短法向距离及实际碰撞、原生PSF及实际系统瞳边界核、9µm二维像元面积积分、冻结提取、双线、通道串扰、能量守恒A/B非工作级压力图、独立三路和代表高NA资格。

v10高NA固定61角样本为欠采样诊断，尤其NA0.22出现0样本，**不能称真实零接受**。最终需原全NA归一的重要性积分/分层加密并保存功率收敛；未归一成100%隐去损失。

## 下一步和验证等级

先完成原生Huygens小探针的实际ObjectSpaceNA/Stop/Field/物面/像面设置导出，并用原生归一瞳边界对应DirectUnpol物理角验证源NA0.00625。单OAP只做代表点诊断，不在已知全场失败上耗费全带PSF。继续最多3个真实球/圆锥/环曲反射面共同优化，约束实际倍率/采样/共同探测器、正传播和实体通光，然后新版本完整原生重放。

目前L1/L2：本地代码保存、原生小测试与几何实际执行支持；限定小方向基准和模型重开hash可记局部L3数值一致性。完整谱仪尚无L3线宽/提取资格，更无L4科学/真实装置认证。

## 可复现入口和索引

- 各版本代码：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v*/`，每版REPRODUCTION.md含执行命令、输入、依赖、版本边界和逐文件用途。现有POP_V2 Python3.11.15，OpticStudio2024R1，本地运行，无安装/SSH/云/GPU。
- 正向固定候选原生模型：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v20/native_conical_echelle_fixed_finite_prisms.zmx`。
- 固定格式/完整芯代表原始数组：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v25/`。
- 快速镜组搜索输入：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v26/native_camera_input_rays.npz`。
- 阶段manifest由v29 freeze_stage_manifest.py生成，定位已落盘阶段证据与代码SHA；此manifest是阶段封存，**不代表整个任务完成或线宽通过**。

全局sources/log/分析代码索引及协调状态由主Agent统一同步，避免与隔离Executor并发改同一文件。


## 2026-11-03 v75 独立后处理恢复（400 nm / m=56）

- 当前绑定任务仍为 `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。v75只恢复并审计已落盘v71/v72数据，没有重跑Huygens。输入审计确认905/905场点、每路181节点、errors=0；552个v71来源文件的1656个哈希与恢复账本一致，v72新增353组三件套及5个像元响应存在。
- 独立终验逐项重算交付manifest中的3800条输入/输出记录SHA256和文件大小：不匹配0；逐个解码905个唯一PSF NPZ，均为有限、正积分的256×256数组。v71/v72目录均未被写入或覆盖，也没有旧版最终manifest；v73/v74失败回执保留。
- v75重建五路9 μm固定像元局部LSF，FWHM为0.007861–0.008082 nm，均低于任务锚点0.020 nm；对比91节点v68，原始功率最大相对变化0.00207%，FWHM最大绝对变化0.0000860 nm、最大相对变化1.067%。400 nm附近色散±0.005/±0.0025 nm的最大幅值变化为1.80e-8；和v68同模型锚点数值一致。
- 适用范围只限400 nm、56级、五路各181源节点的局部数值对照。37/91/181源点集合非嵌套，严格全芯面积积分收敛仍未证明；不是独立Python全带验收，也不是最终全带结论。
- 运行日志保留 `FRU__delta_init(): Attempt to start when running!` 提示；报告errors=0、API实例正常关闭。该提示的内部原因未查明。
- v75代码/复现：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v75/`；结果/manifest：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v75/`。
