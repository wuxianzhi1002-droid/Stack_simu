---
type: literature
status: reviewed
created: 2026-10-29
updated: 2026-11-01
sources:
  - wiki/CURRENT_SIMULATION_TASK.md
  - wiki/组会汇报/notes_1028.md
  - wiki/04_Experiments/OAP_Corrected_Fullband_Inverse_20261021.md
  - wiki/04_Experiments/B1_Multifiber_Imaging_Spectrometer_Survey_20261029.md
tags: [literature-review, thin-film, spectral-interferometry, ellipsometry, confocal, XRR, uncertainty, industrial-metrology]
---

# 单层膜、纳米多层膜与周期膜测量：方法、工业应用、成本和实时性综述

2026-11-01补充：[逐篇研究对照](Thin_Film_Metrology_Research_Matrix_20261101.md)已扩展16类、66个研究条目，每类3–7项，分别列样品/用途、指标定义、采集/计算时间和原始来源。本页保留为技术与产品概览，不再以少量代表文献代替各类研究比较。另修正共焦边界：常规双峰法与“共焦＋反射率模型化纳米测厚”不同，后者已有研究，不能把纳米膜能力说成本项目独有优势。

检索截止：2026-10-29。比较对象为本项目的“参考平面辅助宽带光谱干涉＋五ROI＋TMM参数反演”。本文是面向项目选题与工程比较的定向调研；采用原始论文、计量机构资料、厂商原始技术文件及公开采购/收费记录，不声称完成数据库穷尽式系统综述。检索式、访问限制和逐项来源见第10、11节。

## 1. 调研结论与项目定位

本项目最值得研究的能力，是在同一测量结构中联合估计**相对参考面的绝对间距、两个方向的倾角和已知材料组成的多层膜厚**。它属于宽带光谱干涉/光谱分辨白光干涉这一技术家族，TMM是其中的薄膜光学计算工具，不宜把“TMM”“宽带”“无接触”单独作为新方法或独有优势。

最直接的已有工作，是同时测表面高度与膜厚的光谱分辨白光干涉：2009年的论文已利用光谱载波进行高度和膜厚分离；2017年的论文进一步演示三层膜的相位/反射率联合分析。因此，项目论证应优先与这些方法比较，再与常规CSI轮廓仪和色散共焦传感器比较。[2009原始论文][r05]、[2017原始论文][r04]。

对**单层超薄膜的厚度/光学常数**，光谱椭偏已有较成熟的计量和工业基础；对**纳米周期层结构与埋藏界面**，XRR、原位逐层椭偏及必要的截面分析是重要参照；对**微米级透明膜、玻璃或空气隙的快速在线测量**，色散共焦和低相干测厚已有成熟产品。当前证据不能支持本项目在所有对象上同时具有最高精度、最低成本和最快速度。[BAM][r03]、[NMIJ证书][r09]、[周期膜论文][r08]、[OptiGauge II][r19]。

“本项目”的本地依据是[notes_1028第1、5节](../组会汇报/notes_1028.md)及[修正OAP全谱/反演报告](../04_Experiments/OAP_Corrected_Fullband_Inverse_20261021.md)。它们记载200–600 nm、五路空间ROI、源模式内相干/模式间加功率、仪器响应和七参数近似M0；M0并未逐候选重跑完整OAP/有限源空间模型。本次不探测网页或云机运行状态，也不把上述历史算例当作当前整机精度证书。

## 2. 统一比较口径

| 指标 | 应记录的内容 | 常见混淆 |
|---|---|---|
| 被测量 | 表面高度、参考面间距、单层几何厚度、总厚度、周期平均值、每一层厚度 | 测出表面位置，不等于测出埋藏层厚度 |
| 可测下限 | 在特定膜/基底/波段/模型下能识别的最薄样品 | “能测1 nm膜”不等于“误差1 nm”，也不等于“误差0.01 nm” |
| 灵敏度/分辨率 | 对输入变化的可辨响应、显示或读出分辨能力 | 亚纳米位移响应不等于逐层膜厚的亚纳米准确度 |
| 重复性 | 同位置同条件重复的标准差，注明次数、积分时间和滤波 | 固定模型重复结果集中，仍可能有系统偏差 |
| 准确度/不确定度 | 与合适参考的偏差、标准不确定度u或扩展不确定度U及覆盖因子k | 拟合置信区间、谱残差和两仪器差值不能互相替代 |
| 横向尺度 | 光斑、成像分辨率、ROI面积、探测穿透深度 | 小像元不必然等于小测量区域；大面积均值不等于局部界面结构 |
| 速度 | 曝光、读出、运动、传输、拟合、质量判定及最终有效更新率 | 探测器采样率、完整参数更新率、整片晶圆吞吐量不同 |
| 成本 | 配置与年份、采购/集成/运行/人工/校准及有效产出 | 一只探头价格不能和一台全自动整机直接排名 |

De Groot对干涉显微镜“垂直分辨率”指标的研究，专门讨论了测量噪声、数据平均和RMS参数重复性之间的区别；这些差别也是本项目比较商用指标时必须保留的。[原始论文][r07]。

另需区分**光学厚度nd、几何厚度d、XRR电子密度模型中的厚度、TEM界面定义下的厚度以及电学等效氧化层厚度EOT**。过渡层、粗糙度、吸附层、材料密度和折射率的定义不同，可能造成合理但不相等的数值；NIST对约2 nm氧化层的椭偏/C–V/HRTEM比较明确讨论了这种模型依赖。[NIST原始研究][r29]。

## 3. 主要方法的原理与适用对象

表中的强弱是基于测量信息和引用资料的工程判断，不是统一样品上的实测排名；涉及数量级的证据另见第4节。

| 方法 | 测量信息与主要特点 | 单层/少层纳米膜 | 多层与周期膜 | 参考面间距/形貌与工业用途 |
|---|---|---|---|---|
| 光谱反射率SR/透反射联合 | 测R(λ)、T(λ)，用Fresnel/TMM拟合；装置可近法向、较紧凑 | 已知n,k时很有用；超薄膜、低折射率反差下厚度与n,k相关 | 可拟合已知层序的层组；自由层数增加后存在相关和多解 | 常规单独R谱不直接给独立外部参考面间距；用于光刻胶、介质、ITO、聚合物和光学镀膜。[R13][r13]、[R14][r14] |
| 光谱椭偏SE/广义椭偏/MM | 测偏振幅比与相位差；可增加角度、波长和Mueller信息 | 超薄膜和n,k表征的主要参照，模型仍重要 | 已知层序、色散约束的多层膜；原位逐层测量可利用生长历史 | 常规SE主要测层结构与光学常数；晶圆制程、ALD/CVD/刻蚀监测成熟。[R03][r03]、[R11][r11] |
| 光谱分辨白光干涉SRWLI/本项目所属家族 | 参考场与样品复反射场形成随波长的干涉，包含高度和膜反射相位 | 可作模型化纳米膜测厚，并非所有纳米界面都在FFT中分峰 | 已有少层实测；仍受吸收、层间相关和校准限制 | 有利于同时分析表面位置与膜厚；项目进一步针对五ROI间距/倾角联合恢复。[R04][r04]、[R05][r05] |
| 白光CSI/VSI、相移PSI及薄膜分析扩展 | CSI轴向扫描获得相干包络/相位；PSI利用相移；薄膜扩展拟合重叠条纹 | 裸露台阶可测薄膜厚度；无台阶透明薄膜通常需薄膜模型 | 常规轮廓功能不能直接逐层还原任意纳米多层；专用模型可扩展 | 面阵形貌、粗糙度、台阶、MEMS、镀层；同一视场空间信息通常多于五ROI。[R15][r15] |
| 色散/光谱共焦CC | 轴向色差将焦点位置编码为波长；标准峰位法与反射率混合法需区分 | 标准双峰下限常在微米量级；已有混合模型作纳米膜测厚，重复性不等于准确度 | 可分界面作位置/厚度测量；重叠峰需模型，不能直接逐峰读出任意纳米层组 | 高速玻璃/涂层及湿药膜；[逐篇扩展CC01–05](Thin_Film_Metrology_Research_Matrix_20261101.md)补充研究证据。[R16][r16]、[R17][r17] |
| 低相干测厚/OCT类 | 从光程延迟分离反射界面；相位型方法可测小位移变化 | 常规轴向分层能力与相位位移灵敏度不同 | 透明/半透明厚层、玻璃、聚合物层组；纳米膜通常需额外模型 | 薄膜总厚度、空气隙、医疗管材/球囊及玻璃；已有50–100 Hz产品。[R19][r19] |
| X射线反射XRR/GIXRR | 掠入射反射曲线拟合厚度、电子密度和界面粗糙度 | 纳米膜重要独立参照；不依赖可见光透明 | 周期峰、Kiessig条纹及密度反差支持层组分析；仍受角度和模型相关影响 | 平整膜/基底的材料表征，通常不承担本项目外部100 μm间距/倾角的同构测量。[R09][r09]、[R10][r10]、[R23][r23] |
| 高分辨XRD、EUV/软X反射 | XRD晶体超晶格卫星峰表征周期/应变；EUV可直接评价工作波段反射 | 适合特定晶体或EUV材料系统 | 典型对象为GaAs/AlAs超晶格、Mo/Si EUV镜；与普通可见光DBR不同 | 晶体外延和EUV光学的专用表征；NIST列出HRXRD超晶格周期测量能力。[R08][r08]、[R23][r23] |
| 光学散射计量OCD/RCWA | 测周期图形散射、偏振/角度响应，用几何模型反演CD与形状 | 均匀平面膜时回到膜光学问题 | 擅长横向周期图形和3D结构；“横向图形周期”不能混同“纵向膜周期” | 半导体关键尺寸、形状和图形化结构在线计量。[R21][r21] |
| 皮秒超声/光声 | 超短脉冲激发应变，利用声学回波/振荡和声速模型 | 特别适合光学不透明金属膜 | 可分析金属层组及材料性质；需声速、界面及热弹性模型 | Onto Echo用于金属膜、先进封装、逻辑/存储制程。[R20][r20] |
| AFM/触针轮廓 | 扫描表面台阶高度，获得直接几何尺度 | 有裸露基底/台阶且无显著变形时，是有价值的厚度参照 | 不能隔着完整顶层直接测所有埋藏膜厚；可配合逐层工艺或截面 | 高度/粗糙度/局部几何校核；速度和面积需按扫描条件计。[R04][r04]、[R30][r30] |
| 截面SEM/TEM/STEM | 直接观察局部截面、界面和层厚；常需切割/FIB制样 | 对界面结构和单层/少层很有价值 | 可检查层序、局部缺陷和逐层结构；局部截面不代表整片平均 | 失效分析及研发参考；制样、投影、标尺和界面定义均进入不确定度。[R29][r29] |
| XRF/XPS及深度剖析 | XRF利用元素荧光，XPS利用光电子/衰减及必要的溅射深度分析 | XRF适合元素反差足够的镀层；XPS擅长表层化学/超薄层 | 元素组成提供额外约束；同元素重复层和轻元素层存在特定限制 | 贵金属/ENIG/ENEPIG等镀层、成分与界面化学；不能笼统替代透明介质光学测厚。[R31][r31]、[R09][r09] |

QCM也是必须考虑的**原位沉积监测**技术：它测晶体上的面密度变化，依赖密度、tooling等设置换算膜厚，测点通常不等同于实际产品的每个ROI。它可监测生长，但不能在制成后从一个完整多层样品中直接还原所有层厚。[INFICON手册][r24]。电容/C–V更接近电学等效厚度；磁感应/涡流适用于特定导电或磁性涂层；太赫兹和常规超声更适合较厚涂层；拉曼/PL可用于特定二维材料层数。后几类在本轮不赋予通用纳米多层膜精度数值。

## 4. 可核验的数值证据：逐条标明样品和指标

| 来源/对象 | 实际报告的数值 | 正确解读 |
|---|---|---|
| BAM椭偏参考程序，2021 | 范围约0.1 nm–10 μm；U(k=2)依样品从绝对0.5 nm（最好情况0.1 nm）到相对10% | 是明确条件下的计量能力范围，不是所有膜的0.1 nm误差保证。[R03][r03] |
| Rastgou等，Metrologia 63, 015006 (2026)，SiO₂/Si、Al₂O₃/Si | 研究覆盖约10–2000 nm；两法在不确定度内一致；薄层SE不确定度较低，最厚样品SR较低 | 方法优劣随厚度和材料变化；摘要没有给本项目四层膜的统一精度。[R01][r01] |
| Filmetrics F40-UV，原厂Rev.05.22 | 厚度准确度标为1 nm或0.2%取较大值；precision 0.02 nm | 后者定义为1 μm SiO₂/Si重复100次的1σ，跨20天统计；不能移植到任意4 nm或多层膜。[R13][r13] |
| F40-UV可测下限与n,k能力 | 10×反射物镜条件列4 nm厚度下限；另列测n,k的最低膜厚50 nm（5×条件） | 同一产品的“可测厚度下限”和“同时测n,k的能力”也不同；勿把条件拼接。[R13][r13] |
| Photonic Lattice SE-101，约100 nm SiO₂/Si | 厚度重复性0.1 nm，100次重复；最短采样间隔0.05 s，636 nm单波长 | 说明简化单点椭偏已有快速方案；单波长指标不代表任意复杂多层参数都能独立解出。[R12a][r12a] |
| Ghim和Kim，Applied Optics (2009)，标准膜样品 | 一组SE为111.7±0.05 nm，所提干涉法为124.0±0.1 nm；另有约28、207、515 nm样品 | 同一表中的两法差达12.3 nm，但各自σ很小。它说明重复性与方法间一致性不同，不能直接指定其中之一为绝对真值。[R05，Table 1][r05] |
| Ghim等，Scientific Reports (2017)，SiN/SiO₂/SiON三层 | 制备厚度约1.6/1.5/1.3 μm；与椭偏逐层结果差小于约18 nm；单点计算约1 s | 这是微米厚三层膜的实测比较，不是每层1–10 nm的精度证明；采集还包含独立反射率及多帧相移。[R04][r04] |
| Bruker AN583 (2024)，SiO₂/Si薄膜分析 | 表2中499 nm名义值测498 nm；394 nm名义值测365 nm | 样品/模型条件显著影响膜厚结果；这些偏差不能推广成所有CSI仪器准确度。[R15，Table 2][r15] |
| NMIJ CRM 5203-a，GaAs/AlAs六层结构 | 第2–6层约9.51–9.65 nm；证书U(k=2)为0.09–0.11 nm；由XRR定值 | 是具名参考材料的层厚与扩展不确定度；表面氧化层及第1层不在相同认证范围。证书均值代表样品面积，不能当任意局部像素真值。[R09，p.1–2][r09] |
| Tsuru等 (2005)，40周期Mo/Si | 原位椭偏平均周期7.07 nm；EUV反射7.078 nm、X射线方法7.081 nm，差约0.01 nm | 是平均周期的跨方法一致性，并利用沉积过程信息；不是制成后独立测80层各自误差0.01 nm。[R08][r08] |
| Micro-Epsilon IFS2405-0.3，所引说明书版本 | 静态分辨率4 nm、动态18 nm；厚度线性度<±0.2 μm；最小透明目标厚度15 μm | 标准色散共焦位移读数的纳米分辨率，与可分双界面的最小膜厚相差数个量级。不同版本参数可变化，不合并成新型号规格。[R16，技术数据表][r16] |
| Lumetrics OptiGauge II，1310 nm低相干测厚 | 页面列光学厚度范围12 μm–16 mm、accuracy ±0.1 μm、50–100 Hz，最多20层 | “最多20层”要满足厚度/折射率/反射可辨条件，不能推广成20层纳米膜；光学厚度范围还要按材料折射率换算。[R19][r19] |
| NIST原子台阶AFM研究 | Si台阶接受值312±12 pm，k=2；特定C-AFM结果304±8 pm，k=2 | 是原子台阶尺度与标定研究，不能写成任意薄膜、软样品或埋藏层厚度均有相同不确定度。[R30][r30] |

其中F40数据为**原厂编写、经销商网站公开提供的2022版PDF**，不是2026年重新报价/重新发布的统一规格；Micro-Epsilon资料只采用本次可核验的说明书条目。除指定样品条件外，本轮不为“单层膜”“多层膜”给出一个跨材料通用的精度常数。

## 5. 周期多层膜需要进一步分类

| 类型 | 主要测量目标 | 更适合的对照技术 | 本项目200–600 nm方法的证据边界 |
|---|---|---|---|
| 可见/近UV介质DBR、带通/截止滤光片 | 公共高低折射率层厚、周期、光谱性能、均匀性和缺陷 | SR/透反射、SE；需要时XRR/截面 | 光学带内有灵敏响应时可拟合少量公共参数；测到反射带不等于每个周期所有独立厚度可辨 |
| Mo/Si等EUV周期膜，单层数nm | 周期、比例、互扩散层、粗糙度、13.5 nm性能 | XRR＋EUV反射＋原位椭偏，必要时TEM | 不能把可见/UV波段的少层介质算例直接推广；吸收和探测深度决定可获得的深层信息。[R08][r08] |
| GaAs/AlAs等晶体超晶格 | 层厚、公共周期、应变、组分及界面 | HRXRD、XRR、SE、TEM | NMIJ证书提供具名约10 nm层的参考；需按材料响应和结构约束重新评估。[R09][r09] |
| 3D NAND大量重复层及图形化高深宽比结构 | 层组厚度、总厚、应力、CD、轮廓和制程一致性 | 扩展波段SE、OCD、X射线及声学组合 | 均匀平面四层TMM不包含复杂横向图形；也没有证据支持本项目独立解算数百层。[R21][r21] |

对周期膜，应分别报告：总厚度D、平均周期Λ、公共层厚dH/dL、周期漂移，以及每一层独立偏差。前四项在有物理约束时可能仅有几个自由参数；N个周期逐层独立则可有2N个厚度变量。光谱采样点多，并不能保证这些变量彼此可辨。这里是反演信息结构的判断，不是新增数值实验。

## 6. 产品与工业应用：已有能力及公开证据等级

| 产品/实际工作 | 技术、应用 | 已核验的公开内容 | 尚不能据此推出 |
|---|---|---|---|
| KLA Filmetrics F20/F40/F50 | SR；光刻胶、介质、ITO、聚合物、医疗器件镀层、均匀性 | F20厂商称典型膜厚/n可在1 s内得到；F40为显微测点；F50页面列最快约2点/s的映射能力。[R14][r14]、[R13a][r13a] | 任意多层未知样品都在1 s内得到同等准确度 |
| J.A. Woollam M-2000、iSE | SE；研发、ALD/CVD/溅射/刻蚀原位监测 | M-2000整谱最短0.05 s、典型2–5 s；iSE最短0.3 s、典型1–2 s。[R11][r11]、[R12][r12] | 最快采集时间等于所有复杂模型的完整更新时间；sub-angstrom sensitivity等于可溯源绝对误差 |
| KLA SpectraFilm F10/F20、Aleris、SpectraShape | BBSE/膜厚与OCD等专用平台；先进逻辑、DRAM、3D NAND | 厂商列F10用于HKMG等并宣称亚埃precision，F20面向数百对3D NAND层，SpectraShape用于图形结构。[R21][r21] | 所有层各自独立获得亚埃accuracy；页面未提供完整同条件不确定度或公开价格 |
| Bruker Contour系列＋Vision64薄膜功能 | CSI/PSI＋薄膜模型；面形/台阶/MEMS/透明膜 | 原厂AN583解释约2 μm上下的包络分离与重叠模型及实测表。[R15][r15] | 常规高度分辨率可直接用作多层膜逐层厚度误差 |
| Micro-Epsilon confocalDT | 色散共焦；位移、厚度、玻璃/显示等在线应用 | 明列位移分辨率、厚度线性度、最小目标厚度；当前产品页还有25 kHz等配置。[R16][r16]、[R17][r17] | 25 kHz及某探头最好分辨率可无条件同时取得，或纳米膜界面峰可分 |
| Precitec CHRocodile 2 IT | **红外干涉测厚**；晶圆/太阳能/塑料质量控制 | 系列按型号最高66或70 kHz，型号TW的空气等效测量范围4–500 μm等。[R18][r18] | 它属于色散共焦；能达到每层数nm透明介质的同等测厚。厂商“非透明”应用需结合红外透明性理解 |
| Lumetrics OptiGauge II | 低相干测厚；医疗管材/球囊、玻璃、层组 | 见第4节，产品页提供已用于研发/生产的应用描述。[R19][r19] | 层数上限可脱离厚度和透明性条件使用 |
| Onto Innovation Echo | 皮秒超声；单层/多层金属、封装、逻辑和存储 | 厂商测厚动态范围50 Å–35 μm，即5 nm–35 μm。[R20][r20] | 5 nm是准确度；所有未知声速/金属层组可直接同精度测量 |
| Rigaku SmartLab/XRR及Fischer XRF | XRR膜密度/粗糙度/层厚，XRF金属镀层成分/厚度 | 有成熟商用设备和应用资料；XRF涉及ENIG/ENEPIG、贵金属等。[R23][r23]、[R31][r31] | XRR无需波长/角度核验；XRF能无条件区分同元素纳米重复层 |
| Samsung研究人员的IMMSE实物系统，2025 | 成像Mueller矩阵SE，DRAM结构/晶圆空间变化 | 20×20 mm视场、约6.5 μm空间分辨；已集成晶圆传送和实测展示。[R22][r22] | 有这篇实测论文即等于所有生产线已普遍部署；空间并行本身是本项目独有优势 |

这一对照包含三类不同证据：厂商产品能力说明、真实装置的研究演示、计量机构定值/不确定度。产品存在与工业适用性可据此讨论，但本次没有供应商实际用户订单、良率收益或所有配置的独立验收资料。

## 7. 实时性应按“有效参数更新”比较

串行实现的单次延迟可写为：

$$
T_{\mathrm{latency}}=T_{\mathrm{exposure}}+T_{\mathrm{readout}}+T_{\mathrm{transfer}}+T_{\mathrm{motion}}+T_{\mathrm{fit}}+T_{\mathrm{quality}}.
$$

各阶段真正流水运行时，稳定吞吐量还受到最慢阶段限制，且首次结果仍有总延迟。应同时报告**单次延迟、稳定输出频率、误差/不确定度、失败率和所需平均次数**。

| 情形 | 有据可查的速度信息 | 比较限制 |
|---|---|---|
| 光谱反射产品 | F20说明低于1 s；F50映射最快约2点/s | 点测、换点、拟合复杂度的条件不同。[R14][r14]、[R13a][r13a] |
| 光谱椭偏产品 | M-2000最短0.05 s、典型2–5 s；iSE典型1–2 s | 是厂商整谱采集指标，不能等同所有模型拟合延迟。[R11][r11]、[R12][r12] |
| 色散共焦/干涉点传感器 | confocalDT有25 kHz配置；CHRocodile IT部分配置70 kHz | 分辨率、反射率、积分/平均、厚度范围有取舍，不是七参数全谱拟合速率。[R17][r17]、[R18][r18] |
| OptiGauge II | 常见50–100 Hz，页面另列可选更高速配置 | 是适用透明厚层范围的测厚能力。[R19][r19] |
| 2017三层SRWLI实测研究 | 单点分析约1 s；采集含反射率和至少五帧相移 | 不能称为单帧/零运动测量。[R04][r04] |
| 2025 IMMSE成像SE研究 | 35波长、9偏振条件，约25 s/视场象限、110 s/shot，整片约3.1–3.7 h | 一次得到大量空间目标，不能按单点耗时与五ROI直接相除。[R22，Data acquisition procedure][r22] |
| 本项目历史工程算例 | 2026-10-21报告反演总94.679 s；全流程含原生场准备/全谱计算约38.6 min | 是该历史仿真和搜索任务耗时。本次未计时实物曝光/数据传输，也未基准当前版本；它不是仪器采集时间。见本地报告 |

例如，若某生产过程希望以100 μm节距跟踪10 mm/s的运动，按运动与节距换算就需要100 Hz有效输出。这只是需求示例；是否还需更高率取决于曝光拖影、空间平均与控制带宽，并非本项目已实现指标。

因此，本项目现阶段可论证**光谱探测结构有免轴向扫描、五位置同步采集的潜力**。要声称实时解算，仍需在实际光子数、光谱仪分辨率/通道数和M0或后续模型下给出完整更新率。新增全空间仿真花费多久，不决定未来快速测量的物理极限；当前全局搜索也不能因为使用GPU就自动视为实时。

## 8. 成本：公开金额、费用口径与项目成本项

### 8.1 可直接核验的采购/使用记录

| 记录 | 原币金额、年份与性质 | 可以支持的判断 |
|---|---|---|
| Glasgow采购一套光谱椭偏仪，供应商SENTECH | 2024合同成交£191,734，不含VAT | 一次特定配置的研究设备成交证据；非全部椭偏仪市场均价。[R26][r26] |
| NPL高端CSI白光干涉仪采购 | 2023公告预计£275,000，不含VAT；含自动化/多尺度测量需求 | 是预算而非成交价，不能据此断言CSI普遍比SE贵。[R27][r27] |
| KTH带自动mapping的光谱椭偏仪 | 2026公告估计€134,000，不含VAT；尚无最终合同金额 | 说明配置/服务条件造成很大价差，不能与上两项无条件排名。[R28][r28] |
| CUNY ASRC仪器使用费，2026-07-01起 | 工业用户：Contour GT-I $100/h、V-VASE $160/h、AFM $175/h、SEM $200/h | 是同一设施的使用费，另有进场/人员费用；不是购机价或统一商业代测报价。[R25][r25] |

本次没有核实可比配置下SR、色散共焦、XRR、皮秒超声和本项目整机的2026实时报价，故不填写看似精确的人民币购机范围，也不以二手平台价格补齐。

### 8.2 本项目应计入的真实成本

| 成本项 | 对本项目的影响 |
|---|---|
| EQ-99X、OAP、UV光学件/分光、光阑 | 200 nm端的光通量、镀膜与材料选择会影响价格和长期校准；不能因为取消偏振扫描就直接宣称低成本 |
| 参考平面与稳定结构 | 面形、安装、热漂移、振动及约100 μm腔隙的维持进入制造和维护成本 |
| 五ROI采集方式 | 五台谱仪会增加硬件与通道标定；一台多轨成像谱仪可作为候选，不能默认多台必需，也不能默认单台必定更便宜 |
| 光谱分辨率和全带覆盖 | 200–600 nm、约0.02 nm FWHM及多轨通光的组合需要核实；输出插值为20001点不能替代真实分辨能力 |
| 标定与参考样品 | 波长、ILS、响应、通道坐标、串扰、折射率、温漂及独立膜厚参照 |
| 软件、算力与维护 | 量产测量的单次拟合成本应与开发全空间仿真成本分开；GPU云租费、能耗、算法维护也应计入 |
| 人员与有效产出 | 建模/换样/失败复测/定期校准影响每个合格结果的成本，低BOM不一定低使用成本 |

多纤共用谱仪的已知条件见本地[多光纤成像谱仪调研](../04_Experiments/B1_Multifiber_Imaging_Spectrometer_Survey_20261029.md)。该页支持技术候选讨论，仍未确认满足五路全带/分辨率/芯径/串扰组合要求的标准配置。

可用下面的统一口径比较，而不是仅比较报价：

$$
C_{\mathrm{valid\ result}}=
\frac{C_{\mathrm{annualized\ equipment}}+C_{\mathrm{service/calibration}}+C_{\mathrm{labor}}+C_{\mathrm{energy/compute}}+C_{\mathrm{consumables}}}{N_{\mathrm{results\ meeting\ accuracy\ and\ latency\ requirements}}}.
$$

成本式是建议的统计口径，本次没有报价单、折旧和实际产能数据，未生成虚构BOM或投资回收结论。

## 9. 本项目优势可以怎样表述，哪些仍需验证

### 9.1 原理上的依据

用一阶示意表达参考场干涉（省略真实系统的偏振、空间积分和多次返回）可写成：

$$
I(\lambda)\sim\left|A_{\mathrm{ref}}(\lambda)+B(\lambda)\,r_{\mathrm{stack}}(\lambda;\mathbf d)\,e^{i4\pi L/\lambda}\right|^2.
$$

交叉项随几何间距L和膜系复反射系数相位变化，因此能把膜反射相位信息编码到强度干涉谱中。它给联合测量提供信息来源，但不保证仅凭一条强度谱就能无歧义分离所有膜参数；参考场/响应标定、吸收和参数相关仍需处理。这一原理与已有光谱干涉研究相连。[R04][r04]、[R05][r05]。

对于近似平面腔隙，五ROI的局部间距可用L(x,y)=L₀+x tanβx+y tanβy描述。不同坐标提供倾角的空间约束；该作用区别于在同一个位置重复五次测量。当前M0四膜厚是空间均匀的公共参数，不能据此宣称已经得到每个ROI四层各自独立的厚度分布。横向膜厚变化、像差和通道串扰还可能被误解释成几何变化。本段依本地模型作原理解释，没有新运行仿真。

### 9.2 与主要竞争方法的比较

| 比较对象 | 本项目可研究的优势 | 当前代价/需要的证据 |
|---|---|---|
| 普通SR | 增加外部参考面间距及相位敏感干涉项，并联合多位置倾角 | 额外参考面、腔隙稳定和校准成本；需证明相同样品/光子数下参数偏差确实改善 |
| SE | 近法向、参考面间距＋倾角＋膜厚同构测量有工程吸引力 | SE在超薄层/n,k方面成熟；现代SE已有高速/成像方案，不能笼统称其慢或只能单点 |
| 常规CSI/PSI | 固定结构的全谱采集可免轴向扫描，目标是少量ROI的联合参数恢复 | CSI本身有面阵空间信息；已有薄膜模型扩展，不能称其完全不能测透明薄膜 |
| 标准双峰色散共焦（不是所有共焦扩展） | 本项目用复反射模型拟合，不依赖薄层界面峰直接分开；但共焦＋反射率混合法已有纳米膜研究 | 不能据此声称独有纳米膜能力；应比较联合几何观测、先验、实际误差和节拍，见逐篇扩展CC03–04 |
| XRR/HRXRD/EUV | 可能更适合空气环境下的间距/倾角实时跟踪和光学工程集成 | 埋藏纳米周期、电子密度/粗糙度与工作波段反射仍需这些独立技术；没有任意层数优势 |
| AFM/截面TEM | 目标是非接触、可重复的多位置在线测量 | 需用合适外部参照验证几何/膜厚，不能把拟合结果当直接界面成像 |

适合目前选题说明的表述是：**面向已知材料层序、需要同时控制参考面间距和倾斜的多层膜场景，研究低NA宽带光谱干涉与多ROI联合反演，在固定光路采集条件下恢复几何与膜厚参数，并评估照明、接收和标定误差。**

现有证据尚不能写成“优于椭偏的纳米膜准确度”“可独立测任意数百层”“比所有竞争技术低成本”或“已实现工业实时计量”。已有无噪声仿真、数值闭合或优化停止记录支持的是各自模型/算例范围，不代替实物不确定度和产线节拍证据。

### 9.3 对本项目最有价值的后续比较设计（建议，未执行）

| 对象 | 应比较的结果 | 建议参照与控制条件 |
|---|---|---|
| 单层约10/30/100/1000 nm | 膜厚偏差、u/U、重复性、响应n,k误差的程度 | 具名SiO₂或Al₂O₃参考样品；SE/SR采用同一测量区域和明确n,k口径 |
| 少层、各层约数nm–数十nm | 每层偏差、层间参数相关、漏层/界面层影响 | SE＋XRR，必要时截面；不能只看合并谱RMSE |
| DBR与EUV周期膜分组 | 总厚、平均周期、公共层厚与独立层误差分别报告 | DBR用SR/SE；EUV膜另用XRR/EUV；公开哪些参数被固定或共享 |
| 参考面间距＋倾角＋膜厚 | 五ROI空间约束带来的几何和膜厚收益 | 相同样品、光子数、有效面积和总时长；加入独立高度/倾角参照及已知膜厚变化 |
| 静态与动态工况 | 同点重复、重装、跨天漂移、有效Hz、延迟、失败比例 | 把平均时间与精度一起报告；统一硬件采集和模型拟合计时边界 |
| 工程成本 | 相同可接受误差/节拍下的合格结果成本 | 具名配置报价、维护/校准/人工和可用率，不用泛化的低中高售价替代 |

## 10. 检索与证据审查记录

实际检索主题包括：`spectrally resolved white-light interferometry multilayer film surface thickness`、`thin film ellipsometry reflectometry uncertainty comparison`、`chromatic confocal minimum thickness resolution`、`Mo/Si multilayer period in situ ellipsometry`、`GaAs AlAs certified reference material XRR`、`thin film metrology product accuracy precision acquisition rate`，以及厂商官网、计量机构和政府采购域名限定检索。

采用方式：先核摘要/产品说明确认技术和样品，再核原始表格、脚注或方法段确认数字含义。本文明确排除了将“位移分辨率＝逐层膜厚准确度”“平均周期＝每一层独立厚度”“采集率＝七参数解算率”“采购预算＝成交价格”的换算。

访问限制与处理：

- R01可核大学作者机构页面摘要及出版PDF的检索片段；完整PDF入口遇403/超时，未声称完成逐表全文精读，不据此填造绝对不确定度表。
- R04方法/实验/比较/讨论正文段落可通过PMC检索返回；Nature直接打开和部分PMC请求遇跳转/验证码。本文只使用可读内容中的三层样品、约18 nm方法差及约1 s计算，不还原未完整取得的Table 2逐行数值。
- R05出版社页面摘要和Table 1实际可读；全文正文需订阅，未把摘要当全文复现。
- R08出版社摘要和部分正文可检索，直接全文请求403；仅引用公开的平均周期比较及原位测量性质。
- R13原厂F40 PDF的表格及脚注可读；其公开托管位置是经销商而非厂商域名，已标年份，不当最新报价。
- R16说明书PDF可识别及核检索表格，后续全文请求多次超时；保留所引用版本条目，不合并不同说明书的2 nm/4 nm等参数。其最小厚度示例用于说明原理限制，不替代最新产品选型。
- R09、R15、R25等数值表已直接核原始文件/页面。R26为采购官方公告；R27是预算；R28尚无成交额。没有联系厂商、下单或购买全文。
- 本次读取本地知识页并联网调研；未运行科学计算、GPU、SSH、实验或网页发布，未更新任何既有仿真结果的验证等级。

## 11. 原始文献和资料索引

### 论文与计量资料

| 编号 | 文献/资料 | 本综述使用位置与阅读范围 |
|---|---|---|
| R01 | Rastgou M. et al. **Comparison of thin-film thickness measurements using ellipsometry and reflectometry with uniform samples**. Metrologia 63, 015006 (2026). DOI [10.1088/1681-7575/ae3964](https://doi.org/10.1088/1681-7575/ae3964)；[作者机构页][r01] | 单层10–2000 nm的SE/SR不确定度比较；摘要/可核全文片段 |
| R02 | Hansen P.-E. et al. **Instrumentation and uncertainty evaluation for absolute characterization of thin films and nanostructured surfaces in advanced optical metrology**. Metrologia 62, 025010 (2025). [作者机构PDF][r02] | 后续精读入口，主题为多技术与不确定度；本轮未据未读正文填写数值 |
| R03 | BAM. **Spectroscopic Ellipsometry reference procedure**, 25 March 2021. [原始文件][r03] | 参考程序、范围、k=2不确定度；一页原始文件可读 |
| R04 | **Simultaneous measurements of top surface and its underlying film surfaces in multilayer film structure**. Scientific Reports (2017). DOI [10.1038/s41598-017-11825-6](https://doi.org/10.1038/s41598-017-11825-6)；[PMC][r04] | 最直接少层对照；方法/实验/讨论可读段落，访问限制见第10节 |
| R05 | Ghim Y.-S., Kim S.-W. **Spectrally resolved white-light interferometry for 3D inspection of a thin-film layer structure**. Applied Optics 48, 799–803 (2009). DOI [10.1364/AO.48.000799](https://doi.org/10.1364/AO.48.000799)；[出版页][r05] | 载波分离的早期工作、重复性与跨方法差；摘要和Table 1 |
| R06 | Ogawa H. et al. **Simultaneous Measurement of Film Thickness and Surface Profile of Film-Covered Objects by Using White-Light Interferometry**. 43(2), 71–77 (2007). DOI [10.9746/ve.sicetr1965.43.71](https://doi.org/10.9746/ve.sicetr1965.43.71)；[原始出版页][r06] | 约70 nm SiO₂/Si的早期联合测量；本轮核摘要，不引用未核精度数字 |
| R07 | de Groot P. **The Meaning and Measure of Vertical Resolution in Optical Surface Topography Measurement**. Applied Sciences 7, 54 (2017). DOI [10.3390/app7010054](https://doi.org/10.3390/app7010054)；[原文][r07] | 干涉显微镜分辨率、重复性和平均时间口径 |
| R08 | Tsuru T., Tsutou T., Hatano T., Yamamoto M. **Accurate measurement of EUV multilayer period thicknesses by in situ automatic ellipsometry**. J. Electron Spectrosc. Relat. Phenom. 144–147, 1083–1085 (2005). DOI [10.1016/j.elspec.2005.01.087](https://doi.org/10.1016/j.elspec.2005.01.087)；[出版页][r08] | 40周期Mo/Si，平均周期跨方法比较；摘要及部分正文 |
| R09 | NMIJ. **CRM 5203-a GaAs/AlAs Super Lattice certificate**, revision 25 November 2021. [原始证书][r09] | 约10 nm埋藏层的认证厚度、k=2不确定度、空间平均定义；原证书可读，非本项目持有证书 |
| R10 | Windover D. et al. **Determining sample alignment in X-ray Reflectometry using thickness and density from GaAs/AlAs multilayer certified reference materials**. Measurement Science and Technology 25, 105007 (2014). DOI [10.1088/0957-0233/25/10/105007](https://doi.org/10.1088/0957-0233/25/10/105007)；[NIST][r10] | XRR角度/参数相关、校准；核机构摘要 |
| R22 | Oh J. et al. **Ultra-wide-field imaging Mueller matrix spectroscopic ellipsometry for semiconductor metrology**. Nature Communications 16, 8512 (2025). DOI [10.1038/s41467-025-63511-1](https://doi.org/10.1038/s41467-025-63511-1)；[原文][r22] | 成像工业研究、实际空间与时间尺度；摘要、方法Data acquisition段可读 |
| R29 | **Thickness Evaluation for 2nm SiO₂ Films, a Comparison of Ellipsometric, Capacitance-Voltage and HRTEM Measurements**. AIP Conference Proceedings 683 (2003). [NIST原始PDF][r29] | 光学/电学/截面厚度的模型依赖；核引言与摘要片段 |
| R30 | Dixson R. G. et al. **Silicon Single Atom Steps as AFM Height Standards** (2001). [NIST原始研究页][r30] | 原子台阶计量数字与范围；核机构摘要 |

### 产品、说明书和经济记录

| 编号 | 来源 | 本综述采用范围 |
|---|---|---|
| R11 | [J.A. Woollam M-2000][r11] | SE应用、波段和整谱采集时间 |
| R12 | [J.A. Woollam iSE][r12] | 原位工艺、采集时间；灵敏度不作准确度 |
| R12a | [Photonic Lattice SE-101][r12a] | 单波长椭偏、100 nm样品重复性与采样间隔 |
| R13 | [KLA Filmetrics F40原厂PDF，Rev.05.22，经销商托管][r13] | 厚度/光学常数下限、accuracy、precision及脚注 |
| R13a | [Filmetrics F40官方页][r13a] | 当前产品定位、F50映射2点/s描述 |
| R14 | [Filmetrics F20官方页][r14] | 工业应用与低于1 s的厂商描述 |
| R15 | [Bruker AN583, Rev.A0 (2024)][r15] | CSI厚膜/薄膜模型及Table 1/2 |
| R16 | [Micro-Epsilon confocalDT Sensors Setup Guide][r16] | 具名探头静态/动态分辨率、最薄目标与线性度；版本限制见第10节 |
| R17 | [Micro-Epsilon共焦产品页][r17] | 当前系列用途及25 kHz等配置，未与所有探头最佳指标拼接 |
| R18 | [Precitec CHRocodile 2 IT][r18] | 红外干涉、不同型号速度/范围；与共焦区分 |
| R19 | [Lumetrics OptiGauge II][r19] | 低相干测厚范围、accuracy、层数和速率；可选速率条件分开 |
| R20 | [Onto Innovation Echo][r20] | 皮秒超声、金属层组、50 Å–35 μm范围 |
| R21 | [KLA半导体计量产品页][r21] | SpectraFilm/Aleris/SpectraShape定位；厂商precision不当独立accuracy |
| R23 | [Rigaku XRR原理/产品资料][r23]及[NIST SmartLab应用][r23a] | XRR/HRXRD信息与适用对象；不采用“无需任何校准”等宣传泛化 |
| R24 | [INFICON SQM-160原始手册][r24] | QCM密度、tooling和Z-ratio转换的条件 |
| R25 | [CUNY ASRC公开费用表][r25] | 2026-07-01生效的工业用户仪器小时费及附加费用 |
| R26 | [Glasgow 2024采购成交公告][r26] | SENTECH、£191,734、不含VAT、成交性质 |
| R27 | [NPL 2023 WLI采购公告][r27] | £275,000预算，不当成交或统一市价 |
| R28 | [KTH 2026采购公告，欧盟官方发布平台][r28] | €134,000预算、无最终金额 |
| R31 | [Fischer XRF测厚原理/应用][r31]及[原厂FAQ][r31a] | 金属单/多层、元素及nm–μm范围的条件限制；未给通用精度数字 |

[r01]: https://research.aalto.fi/en/publications/comparison-of-thin-film-thickness-measurements-using-ellipsometry/
[r02]: https://ris.utwente.nl/ws/portalfiles/portal/523189492/Hansen_2025_Metrologia_62_025010.pdf
[r03]: https://www.bam.de/_SharedDocs/EN/Downloads/Reference%20procedures/11_spectroscopic-ellipsometry-se.pdf?__blob=publicationFile
[r04]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5605665/
[r05]: https://opg.optica.org/ao/abstract.cfm?uri=ao-48-4-799
[r06]: https://www.jstage.jst.go.jp/article/sicetr1965/43/2/43_71/_article/-char/en
[r07]: https://www.mdpi.com/2076-3417/7/1/54
[r08]: https://www.sciencedirect.com/science/article/pii/S036820480500157X
[r09]: https://unit.aist.go.jp/nmij/english/refmate/crm/cert/5203a_en.pdf
[r10]: https://www.nist.gov/publications/determining-sample-alignment-x-ray-reflectometry-using-thickness-and-density-gaasalas
[r11]: https://www.jawoollam.com/products/m-2000-ellipsometer
[r12]: https://www.jawoollam.com/products/ise-ellipsometer
[r12a]: https://www.photonic-lattice.com/en/products/se-101/
[r13]: https://kelian.com.tw/wp-content/uploads/2023/11/Filmetrics-Datasheet-F40-n6v.pdf
[r13a]: https://www.filmetrics.com/products/instruments/thin-film-reflectometers/filmetrics-f40
[r14]: https://www.filmetrics.com/products/instruments/thin-film-reflectometers/filmetrics-f20
[r15]: https://www.bruker.com/en/products-and-solutions/test-and-measurement/3d-optical-profilers/resource-library/an-583-thickness-measurements-of-opaque-and-transparent-films-or-coatings-with-wli/_jcr_content/root/sections/section_copy_copy_co/sectionpar/embedform/after-content/twocolumns_901880076/contentpar-1/calltoaction.download-asset.pdf/primaryButton/AN583%20Rev%20A0_Thickness%20Measurements%20of%20Films%20with%20WLI_2024-BRUKER.pdf
[r16]: https://www.micro-epsilon.fr/fileadmin/download/manuals/set--confocalDT-Sensoren--en.pdf
[r17]: https://www.micro-epsilon.com/distance-sensors/confocal-sensors/
[r18]: https://www.precitec.com/us/optical-3d-metrology/products/point-sensors/chrocodile-2-it-precise-and-fast-thickness-measurements/
[r19]: https://www.lumetrics.com/capabilities-products/non-contact-thickness-measurement-systems/optigauge-ii
[r20]: https://ontoinnovation.com/products/echo/
[r21]: https://www.kla.com/products/chip-manufacturing/metrology
[r22]: https://www.nature.com/articles/s41467-025-63511-1
[r23]: https://drupal9.rigaku.com/techniques/x-ray-reflectometry-xrr
[r23a]: https://www.nist.gov/laboratories/tools-instruments/nanofab-tool-rigaku-smartlab-x-ray-diffraction
[r24]: https://www.inficon.com/media/4271/download/SQM-160-Multi-Film-Rate---Thickness-Monitor-Operating-Manual-%28English%29.pdf?inline=true&language=es&v=1
[r25]: https://asrc.gc.cuny.edu/facilities/nanofabrication/
[r26]: https://www.publiccontractsscotland.gov.uk/search/show/search_view.aspx?ID=AUG511792
[r27]: https://www.find-tender.service.gov.uk/Notice/003927-2023/PDF
[r28]: https://op.europa.eu/en/web/public-procurement/procurement-details/-/procurement/29d5e503-9304-40b3-93e9-c2562a057021
[r29]: https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=31352
[r30]: https://www.nist.gov/publications/silicon-single-atom-steps-afm-height-standards
[r31]: https://www.helmut-fischer.com/applications/technology/coating-thickness-measurement
[r31a]: https://www.helmut-fischer.com/services/faq
