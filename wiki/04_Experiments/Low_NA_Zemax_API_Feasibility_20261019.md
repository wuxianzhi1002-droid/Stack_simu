---
type: experiment
status: draft
created: 2026-10-19
updated: 2026-10-20
sources:
  - Low_NA_Illumination_Design_20261019.md
  - System_Realism_Stage01_20261017.md
  - ../组会汇报/notes.md
  - ../../work/02_analysis_code/system_realism_stage2_design_20261019_v1/design.json
  - ../../work/04_results_and_datasets/system_realism_stage2_design_20261019_v1/preflight_20261019_v1/design_manifest.json
  - ../../work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py
  - ../../work/02_analysis_code/open_optics_validation_20261002/interfaces.py
  - ../../work/02_analysis_code/multi_roi_gpu_20261010/backend.py
tags: [low-NA, EQ-99X, Zemax, POP, ZOS-API, feasibility, partial-coherence]
---

# 真实源低NA照明要求与Zemax→Python复场接口可行性

2026-10-20已进一步实际建立新商用元件照明链，逐面ZOS-API/POP→RF复场旋转→独立同介质C79腔/原五ROI，保持原CPU文件只读。当前仅三波长中心模式，完整谱/有限源尚未执行，实际镀膜与三维轴仍未资格。见[完整实际记录与复现](Commercial_Optical_Train_20261020.md)。

2026-10-20实际本地接入已完成：外部RF复场文件能够进入原8769腔/TMM和严格仪器核，400–402nm五ROI单模式控制、幅值/相位敏感性及独立文件复算已通过；现有网页未改，完整真实源/全谱/空间/多模式资格仍false。见[输入格式、假设、实际结果及复现](External_Beam_File_To_Web_Spectrum_20261020.md)。

2026-10-19追加实际商用元件验证：按用户不使用已有ZMX的要求，已下载Edmund #25-469/#25-468官方ZMX/ZAR并实际导入；派生反向准直、三波长双偏振理想反射功率及独立圆孔控制通过，独立重跑24个ZBF复数组全等。详见[商用OAP与EQ-99X验证/本地复现](Commercial_OAP_EQ99X_Validation_20261019.md)。未指定镀膜的MIRROR默认Al，不能冒充商品DUV镀膜；真实有效口径/窗/复镀膜及RF端口仍未资格通过，完整光路=false。

## 一句话结论

**可行，但Zemax应作为真实准直/中继系统的逐模式场生成器，不是用一次GaussianWaist POP替代EQ-99X，也不是替换现有倾斜腔、接收和严格仪器模型。** 推荐ZOS-API控制顺序照明系统与POP，按波长、源点/模式、确定偏振导出ZBF，转换为统一物理端口后交给独立Python新版本。

首轮为静态可行性分析；2026-10-19经用户授权，已完成本机许可/API/POP及200/400/600nm双确定偏振的六例ZBF控制，独立重跑18个文件逐字节一致，详见[实际验证与复现](Zemax_POP_Interface_Validation_20261019.md)。确认本轮原始相位须共轭、点功率幅值须显式换算，近束腰空气控制通过不等于EQ-99X/OAP/RF或全系统资格。本页首读的设计manifest只代表当时设计准备状态；其他任务的后续GPU进度以其独立报告为准，本次未提交或更改GPU作业。

## 1. 当前要求：事实、设计假设与未决项

| 项目 | 当前口径 |
|---|---|
| 实际产品源 | 自由空间EQ-99X扩展等离子源；厂家平均FWHM100×180µm、源出射NA0.47、名义170–2500nm。不是单模激光，不用一个高斯束腰代替整个源 |
| 计算波段 | 200–600nm，输出0.02nm，每ROI20001点；照明数据还须覆盖实际ILS内部网格及padding，参考回答的450–580nm/6501点已不适用 |
| 光路 | EQ-99X→输出窗→反射收集/准直→可调光阑→反射中继/转向→指定照明端口。分光器/RF新增效应独立开关，不在两端重复计算 |
| 设计锚点 | f=203.2mm、准直段光阑D=1mm、单位倍率中继；另比较f=101.6/152.4mm或D=0.75/1.5mm，共5单因素方案，不是已经完成实物选型 |
| 场与接收 | 原五ROI各200µm直径，中心为C及x/y各±250µm；几何覆盖约需至少0.7mm束径，1mm只是留余量起点。接收物方NA0.0125固定，不能让接收光轴随源点方向变化 |
| 源统计假设 | 椭圆高斯亮度、互不相干源点、两等权正交偏振；均未测量。Gauss–Hermite每轴3/5/7/9阶，对应9/25/49/81源点、18/50/98/162偏振模式 |
| 数据身份 | 源尺寸等为厂家典型值；光阑/f/中继为设计值；波长相关源分布、相干性、真实OAP处方/镀膜、绝对样品端通量仍缺输入，不假称已复现实机 |

[EQ-99X原厂页](https://www.energetiq.com/eq99x-high-brightness-broadband-light-source)明确尺寸为平均值、辐亮度图仅参考。[原厂FAQ](https://www.energetiq.com/faq)给出OAP组件和窗口选择：整口径OAP收集NA与样品照明NA不同；例如8英寸组件标称收集NA0.094。窗口/镀膜须覆盖200nm及padding，不能选阻断短波的窗却称全波段适用。厂家总宽带功率也不是样品端200–600nm可用光功率。

### “低NA”不是单个填入的数字

- f=203.2mm时，源引起的两轴角分布全宽FWHM≈源FWHM/f≈0.492/0.886mrad，即0.0282°/0.0508°。这是傍轴估计的全宽，不是硬截止半角。
- D=1mm圆孔首暗环半角≈1.22λ/D，在200–600nm约0.244–0.732mrad。这是口径衍射标尺，不是部分相干源的最终总NA。
- 同一简化链只保留1mm准直口径时，源侧等效收集半角标尺D/(2f)≈0.00246rad，与整口径OAP的收集NA不同。

上述量不能直接相加。应逐模式传播后给出每轴角分布、均值/FWHM、约定的包围能量角、样品光斑/质心、波前与波长变化。缩光阑、源面选择或扩束同时影响衍射、通量和光学扩展量，不能无损把扩展源变成强单模。当前没有已最终确定的照明NA/均匀度/SNR硬指标，须用五ROI谱形、通量与恢复失配来定设计。

## 2. API是否足够

| 方法 | 能做什么 | 本项目用途及限制 |
|---|---|---|
| 几何/偏振光线追迹 | 位置、方向、光程/像差、遮挡/通量、偏振光线信息 | 先核查OAP处方、光阑、远心性/渐晕；光线电场并不自动构成采样完备的二维衍射场 |
| 顺序POP | 单相干输入传播，含孔径衍射/幅相，两个横向偏振，可保存ZBF | 作为复场输出主通路；对源点/相干模式逐个运行。不是全矢量三维Maxwell求解，要验证其近似和采样 |
| 非顺序模型 | 扩展源通量、杂散/鬼光路径补充检查 | 探测器强度图不是复场；官方说明POP对含非顺序组件组一般不准确，不建议混合后直接宣称可靠 |

官方 [IAS_PhysicalOpticsPropagation](https://developer.synopsys.com/docs/zos-api-interface-2025-r2-sp04/interface_z_o_s_a_p_i_1_1_analysis_1_1_physical_optics_1_1_i_a_s___physical_optics_propagation.xhtml)有SaveOutputBeam、OutputBeamFile、起止面和采样控制。[ZOSPy](https://zospy.readthedocs.io/en/latest/api/zospy.analyses.physicaloptics.physical_optics_propagation.PhysicalOpticsPropagation.html)是相应API的独立Python封装，不是必须依赖；原生ZOS-API/Python.NET亦可。示例必须匹配实际版本，不能把调用示意称为已运行。

本机安装 `D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00/`，OpticStudio.exe FileVersion23.12.05；后续实际连接返回PremiumEdition/API有效，普通version1 ZBF导出及Python读回已通过六例控制。安装存在、许可证有效、实际计算和科学资格仍分别记录。在线接口资料含新版本，不因新文档出现ZBF2就假定2024安装支持。

## 3. 参考回答须修正的要点

1. GaussianWaist可作单模控制，不代表EQ-99X。厂家FWHM/NA不足以唯一确定互相干函数；源统计未测量时须明确假设，而不是输出一个“真实平均复场”。
2. [官方POP说明](https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v26103/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Physical_Optics_Propagation.html)明确：非偏振平均时，合成输出的复场数据会置零。应分别用确定偏振运行，或核对独立输出的两个偏振ZBF，再按功率合成，不能只设置use_polarization就当成完整可干涉场。
3. [官方教程](https://optics.ansys.com/hc/en-us/articles/42661958168083-Using-Physical-Optics-Propagation-POP-Part-1-Inspecting-the-beams)明确Object Space NA不会自动定义POP初始光束；窗口和采样须逐面检查。512×512与5nm谱步长都不是项目合格证。
4. 参考回答链接的[Zemax员工二进制示例](https://community.zemax.com/code-exchange-10/python-reading-writing-binary-files-zrd-zbf-dat-sdf-3116)，作者2023-09-02说明原示例未实现E场矩阵读取，不能当作现成完整ZBF解析器。可按[官方ZBF格式](https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Zemax_Beam_File_ZBF_Binary_Format.html)补全并验证；[Lumerical zbfread](https://optics.ansys.com/hc/en-us/articles/360034408154-zbfread-Script-command)可作独立读回途径，但普通ZBF的纵向E分量填零不等于真实Ez为零。
5. FFT→TMM→IFFT只是平移不变平面层状样品算子的概括，不直接覆盖当前倾斜腔、多次返回、RF参考与接收。保留现有物理，只替换受控照明端口。

## 4. 推荐接入分工与数据合同

**真实源资料/假设模式 → Zemax实际照明处方 → 每波长/模式/确定偏振ZBF → Python公共端口 → 现有倾斜多层腔/固定接收/仪器模型。**

当前设计合同指定RF下参考平面z=0、全局切向Ex/Ey和exp(-iωt)。Zemax出口若不在该平面/同一介质侧，须显式传播/折射转换后再接入，不能把空气场直接冒充RF内侧场；若以后实体RF放入Zemax，应改变模块边界并去除Python重复界面，不双算Fresnel/相位。BS/RF新增效应与照明方案独立对照。

每个导入包保存：

- 真空波长、文件中介质波长/n、原始单位、x/y网格、数组顺序和complex128 Ex/Ey；保留原始ZBF。
- 输出面位置/右手frame、主光线原点/方向、偏振基、传播时间符号、相位/光程及pilot beam元数据。
- 模式位置/方向、偏振、源/谱/功率权重及归一化口径；说明已含哪些源包络和throughput，不重复加权。
- 光学处方/元件来源、源码与配置hash、API/解析器版本、导出命令及验证记录。

[ZBF规范](https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/File_defining_the_initial_beam.html)涉及主光线局部坐标和介质内波长；[官方互操作说明](https://optics.ansys.com/hc/en-us/articles/23239731653139-ZBF-Import-Export)提示参考球面相位、纵向场/非正交传播和guard band等限制。必须恢复共同坐标和相位基准，不能让不同模式ZBF各自居中而丢失源点造成的偏移/倾角。不能把文件电场值不经功率闭合直接当SI V/m。

代码静态核实：旧 `spatial.py` 构造器只生成hard/supergaussian8的self.incident；GPU `backend.py:node`仍按beam_mm/profile生成，无已验证外部模式场入口。`interfaces.py`已有FieldPort作为起点，阶段2设计JSON已登记合同，但实际导入算子尚未实现/数值验证。`source_bridge.py`校验冻结hash，后续必须独立版本，不改在跑的源；新缓存键须包含照明包、权重和frame等hash。

## 5. 模式合成与数值验收

同一模式内部先相干叠加腔路径，再经固定接收算子得到原始功率；不同不相关模式求功率和。sample/reference分别聚合，之后保持原探测加权、ILS/像素积分与归一化顺序，**不平均各模式已经归一化的反射率**。

旧Gram已经除以该模式自己的ROI参考通量，导入时必须保留/恢复原始S_m、R_m。理想同一波长表达为R_total=Σw_m S_m/Σw_m R_m；完整仪器则对分子/分母分别先完成谱响应再取比。接收pupil/光轴固定，不随每个模式的照明方向移动。源谱若已计入权重，旧EQ-99X包络不能再乘一次；也不另加一次任意“宽带相干衰减”重复计算仪器谱积分效应。

已读design.json登记：closure最大绝对误差1e-9、离散化/模式积分最大绝对谱差2e-5、功率控制相对容差1e-9；全谱5×20001点加17留出，真值不用于初值/选解。均是待执行验收门槛，不是已通过的照明证书。

## 6. 分步验证（第1项已做局部控制，其他尚未完成）

1. 本机API/许可/POP、单高斯控制、两个确定偏振、200/400/600nm已实际通过，含数组/强度文本/相位符号/近轴功率及独立重跑。绝对光程piston、瑞利范围外参考球面和RF介质/平面映射仍未通过；见[验证页](Zemax_POP_Interface_Validation_20261019.md)。
2. 单源点自由传播/圆孔控制，检查源点位置→方向映射、固定接收轴和有限口径衍射；逐面加密网格/窗口，不重复叠加Airy模糊。
3. 原统计分布的9→25→49→81源点积分，两偏振模式分开；实际OAP/窗口/镀膜有资料才升级真实处方，不用plasma FWHM当单个点源束腰。
4. 照明波长可先稀疏试算，但必须独立POP留出检验；先注册坐标/公共光程再插值残余复场，不直接插值wrapped相位/强度。窗口etalon、镀膜结构需自适应加密，TMM/仪器仍保持密网格。
5. 同配置比较旧规定场、有限源理想准直、真实Zemax照明；先验收完整五ROI谱/通量/对比度，再用合格基线做双搜索seed盲反演失配。不将POP成功或无噪声误差称实验精度。

最初纯分析没有新增脚本；授权后的本机控制代码及ZMX/CFG/原始ZBF/NPZ、源码hash、环境、命令和失败均已本地保存，入口为 `work/02_analysis_code/zemax_pop_validation_20261019_v1/reproduce.ps1`，逐文件索引已同步。后续真实源/元件开发仍须独立版本与原始证据，不覆盖运行代码。
